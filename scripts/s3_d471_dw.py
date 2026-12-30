"""One data-free dW cost screen, executable only inside the registered private capsule."""
import ctypes as C
from hashlib import sha256
import os
from pathlib import Path
import platform
import re
import resource
import subprocess as sp
import sys
import time

import numpy as np
import yaml

from lenser import d471_dw as dw, provenance, results_io
from lenser.d471_dw import require

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "configs/p6_s3_d471_dw_v1.yaml"
SOURCES = ROOT / "src/lenser"
PTR = C.c_void_p


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def call(lib, name, *args):
    status = getattr(lib, name)(*args)
    require(status == 0, f"{name} failed {status}")


def tool(base, pattern):
    files = sorted({p.resolve() for p in base.rglob(pattern) if p.is_file()})
    require(len(files) == 1 and base.resolve() in files[0].parents, f"ambiguous tool {pattern}")
    return files[0]


def compile_cuda(work, cfg, data):
    # Only compile and inspect the standalone Lenser translation unit, before loading Torch.
    base = work / "pinned"
    library = tool(base, "libnvrtc.so.13")
    disasm = tool(base, "nvdisasm")
    builtins = tool(base, "libnvrtc-builtins.so.13.0")
    require(builtins.parent == library.parent and
            os.environ["LD_LIBRARY_PATH"].split(os.pathsep)[0] == str(library.parent), "compiler path")
    data["builtins_sha"] = sha(builtins)
    rtc = C.CDLL(str(library))
    program = PTR()
    major, minor = C.c_int(), C.c_int()
    call(rtc, "nvrtcVersion", C.byref(major), C.byref(minor))
    require((major.value, minor.value) == (13, 0), "compiler ABI")
    src = SOURCES / "d471_tree.cu"
    call(rtc, "nvrtcCreateProgram", C.byref(program), src.read_bytes(), src.name.encode(), 0, None, None)
    flags = [s.encode() for s in cfg["nvrtc_flags"]]
    options = (C.c_char_p*len(flags))(*flags)

    def blob(label):
        size = C.c_size_t()
        call(rtc, "nvrtcGet"+label+"Size", program, C.byref(size))
        require(0 < size.value <= 16_000_000, "compiler output size")
        buf = C.create_string_buffer(size.value)
        call(rtc, "nvrtcGet"+label, program, buf)
        return buf.raw

    status = rtc.nvrtcCompileProgram(program, len(flags), options)
    if status:
        raise ValueError(blob("ProgramLog").decode(errors="replace")[:300])
    ptx, binary = blob("PTX").rstrip(b"\0").decode(), blob("CUBIN")
    call(rtc, "nvrtcDestroyProgram", C.byref(program))
    require(binary.startswith(b"\x7fELF"), "cubin header")
    path = work / "tree.cubin"
    with path.open("xb") as fp:
        fp.write(binary)
    assembly = sp.check_output([disasm, "-c", path], timeout=25, text=True)
    data.update(compiler_sha=sha(library), disassembler_sha=sha(disasm),
                disassembler=sp.check_output([disasm,"--version"], text=True).strip(),
                cubin_sha=sha(path), ptx_sha=sha256(ptx.encode()).hexdigest(),
                sass_sha=sha256(assembly.encode()).hexdigest())
    require(sha256(binary).hexdigest() == data["cubin_sha"], "executable hash")
    # Only the project's own kernel listings are retained, for private verification.
    for name, text in [("tree.ptx",ptx),("tree.sass",assembly)]:
        with (Path("/kaggle/working/d471")/name).open("x") as fp:
            fp.write(text)
    data["instructions"] = dw.instructions(ptx, assembly)
    return binary


def host(work, cfg, data):
    compiler, objdump = Path("/usr/bin/g++"), Path("/usr/bin/objdump")
    data["objdump_sha"] = sha(objdump)
    data["objdump"] = sp.check_output([objdump, "--version"], text=True).splitlines()[0]
    version = sp.check_output([compiler,"--version"], text=True).splitlines()[0]
    target = sp.check_output([compiler,"-dumpmachine"], text=True).strip()
    require("x86_64" in target and "linux" in target and "g++" in version, "host compiler")
    path = work / "reference.so"
    sp.run([compiler,*cfg["cpu_flags"],SOURCES/"d471_tree_cpu.cpp","-o",path],
           check=True, timeout=50)
    asm = sp.check_output([objdump,"-C","-d",path], text=True)
    chunks = re.split(r"(?m)^[0-9a-f]+ <(.+)>:$",asm)
    native = "\n".join(body for sym,body in zip(chunks[1::2],chunks[2::2],strict=True)
                       if "native_tree(" in sym)
    require(re.search(r"\bmulss\b",native) and re.search(r"\baddss\b",native)
            and not re.search(r"\bv?fn?m(?:add|sub)",asm), "host arithmetic")
    data.update(host_compiler=version, host_compiler_sha=sha(compiler), host_target=target,
                reference_sha=sha(path), host_asm_sha=sha256(asm.encode()).hexdigest())
    lib = C.CDLL(str(path))
    lib.oracle.argtypes = [C.c_int]*5 + [PTR]*7
    call(lib,"oracle_fp_status")
    data["rounding"] = "nearest-even and gradual underflow verified"
    return lib


def reference(lib, shape, x, g, cfg, row, dense):
    _, i, o, _, _ = shape
    outputs = [np.full((o,i,3,3), np.nan, dtype=t) for t in
               (np.float32,np.float32,np.float64,np.float32,np.float64)]
    call(lib,"oracle",*shape,*(a.ctypes.data for a in [x,g,*outputs]))
    cpu, emulator, fp64, nearest, exact = outputs
    dw.identical(cpu,emulator)
    require(all(np.isfinite(a).all() for a in outputs), "CPU reference finiteness")
    comparisons = {k:dw.compare(cpu,r,cfg) for k,r in
                   (("exact",exact),("fp64",fp64),("rounded_exact",nearest))}
    row.update(cpu=dw.digest(cpu), emulator=dw.digest(emulator), exact=dw.digest(exact),
               fp64=dw.digest(fp64), comparisons=comparisons, destinations=cpu.size)
    require(not any(r["outside"] for r in comparisons.values()), "reference tolerance")
    if dense:
        require(not any(r["unequal"] for r in comparisons.values()), "integer-exact dense result")
    return cpu


def load_driver(binary, data):
    driver = C.CDLL("libcuda.so.1")
    version, module = C.c_int(), PTR()
    call(driver,"cuDriverGetVersion",C.byref(version))
    call(driver,"cuModuleLoadData",C.byref(module),C.c_char_p(binary))
    data.update(driver=version.value, loaded_sha=sha256(binary).hexdigest())
    funcs = []
    for name in (b"leaves",b"roots"):
        fn = PTR()
        call(driver,"cuModuleGetFunction",C.byref(fn),module,name)
        funcs.append(fn)
    return driver, module, funcs


def one(torch, kernel, lib, name, x, g, cfg, row):
    shape = dw.validate_inputs(cfg,name,x,g)
    n,i,o,h,w = shape
    cpu = reference(lib,shape,x,g,cfg,row,name=="dense")
    dw.validate_inputs(cfg,name,x,g)
    repeat = reference(lib,shape,x,g,cfg,{},name=="dense")
    dw.identical(cpu,repeat)
    dw.validate_inputs(cfg,name,x,g)
    row["cpu_replay"] = dw.digest(repeat)
    length = n*h*w
    padded = 1 << (length-1).bit_length()
    tile = min(padded,1024)
    tiles = padded//tile
    require(tiles <= 128 and tile%4 == 0 and cpu.size <= 65535, "kernel geometry")
    calls = cfg["calls"] if name=="dense" else 0
    device_x = torch.from_numpy(x).to("cuda")
    device_g = torch.from_numpy(g).to("cuda")
    scratch = torch.full((cpu.size,tiles),float("nan"),dtype=torch.float32,device="cuda")
    out = torch.full((calls+2,*cpu.shape),float("nan"),dtype=torch.float32,device="cuda")
    driver, _, (first,last) = kernel
    stream = PTR(torch.cuda.current_stream().cuda_stream)
    args = [PTR(t.data_ptr()) for t in (device_x,device_g,scratch)]
    args += [C.c_int(value) for value in (i,o,h,w,length,tile)]
    destinations = [PTR(t.data_ptr()) for t in out.unbind()]

    def ptrs(values):
        return (PTR*len(values))(*(C.addressof(v) for v in values))

    leaves = ptrs(args)
    roots = [ptrs((args[2],dest)) for dest in destinations]

    def run(slot):
        call(driver,"cuLaunchKernel",first,tiles,cpu.size,1,tile//4,1,1,0,stream,leaves,None)
        call(driver,"cuLaunchKernel",last,cpu.size,1,1,tiles,1,1,0,stream,roots[slot],None)

    def verify(slot):
        a = out[slot].cpu().numpy()
        row["gpu"].append(dw.digest(a))
        if slot == 0:
            row["pair"] = dw.compare(a,cpu,cfg)
        dw.identical(a,cpu)  # CPU already agrees with the exact and FP64 references within bounds.

    def unchanged():
        dw.identical(device_x.cpu().numpy(),x)
        dw.identical(device_g.cpu().numpy(),g)

    row.update(gpu=[],warmup_ns=[])
    torch.cuda.synchronize()
    for slot in range(2):
        begin = time.perf_counter_ns()
        run(slot)
        torch.cuda.synchronize()
        row["warmup_ns"].append(time.perf_counter_ns()-begin)
        verify(slot)
        unchanged()
        require(np.isfinite(scratch.cpu().numpy()).all(), "nonfinite partial")
    if calls:
        start,end = (torch.cuda.Event(enable_timing=True) for _ in range(2))
        # Allocate event handles outside the measured block. No extra kernel launches.
        start.record()
        end.record()
        torch.cuda.synchronize()
        t0 = time.perf_counter_ns()
        start.record()
        for slot in range(2,calls+2):
            run(slot)
        end.record()
        torch.cuda.synchronize()
        row["wall_ns"] = time.perf_counter_ns()-t0
        row["event_ms"] = start.elapsed_time(end)
        require(np.isfinite(row["event_ms"]) and row["event_ms"] > 0, "event clock")
        for slot in range(2,calls+2):
            verify(slot)
        unchanged()
        require(np.isfinite(scratch.cpu().numpy()).all(), "timed partial")


def main():
    t0 = time.monotonic()
    cfg = yaml.safe_load((ROOT/CONFIG).read_text())
    output = Path("/kaggle/working/d471/dw.json")
    require(len(sys.argv)==1 and os.environ.get("D471_JOB")==cfg["registration"]
            and not cfg["science"] and not cfg["training"] and cfg["holdout"]=="sealed"
            and not output.exists(), "private deployment only")
    info = dict(policy=cfg, registration=os.environ["D471_MAIN"],
                projection=os.environ["D471_SOURCE"],payload=os.environ["D471_PAYLOAD"])
    prov = provenance.collect(seed=cfg["seed"],config=info,repo_root=ROOT,
             dataset_version=cfg["domain"],entry_point=__file__,packages=[*cfg["pins"],"torch"])
    result = dict(measured=False,stage="setup",rows={},cards=int(os.environ["D471_CARDS"]))
    try:
        require(not prov["git_dirty"] and prov["git_commit"]==info["projection"]
                and prov["python_version"]==cfg["python"]
                and prov["packages"]==cfg["pins"] | {"torch":cfg["torch"]}
                and sys.platform=="linux" and platform.machine()=="x86_64", "build pins")
        work = Path(os.environ["TMPDIR"])
        lib = host(work,cfg,result)
        binary = compile_cuda(work,cfg,result)
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        result.update(cpu_threads=torch.get_num_threads(),interop=torch.get_num_interop_threads(),
                      device=torch.cuda.get_device_name(0),torch=str(torch.__version__),
                      torch_git=torch.version.git_version,cuda=torch.version.cuda,
                      cudnn=torch.backends.cudnn.version())
        require(torch.cuda.device_count()==cfg["active_t4"] and torch.cuda.get_device_capability()==(7,5)
                and "T4" in result["device"] and 0 < result["cards"] <= cfg["allocated_t4_max"]
                and all(result[k]==cfg[k] for k in ("torch","torch_git","cuda","cudnn")), "device pins")
        torch.cuda.init()
        torch.cuda.set_device(0)
        torch.cuda.current_stream()
        kernel = load_driver(binary,result)
        result["setup_seconds"] = time.monotonic()-float(os.environ["D471_START"])
        require(result["setup_seconds"] < cfg["setup_seconds"], "setup time")
        for name,x,g in dw.inputs(cfg):
            result["stage"] = name
            row = result["rows"][name] = {}
            one(torch,kernel,lib,name,x,g,cfg,row)
        call(kernel[0],"cuModuleUnload",kernel[1])
        result.update(peak_cuda_bytes=torch.cuda.max_memory_allocated(),
                      decision=dw.screen(cfg,result["rows"]["dense"]["wall_ns"]),
                      stage="complete",measured=True)
    except Exception as exc:
        result["error"] = f"{type(exc).__name__} {exc}"[:400]
    result.update(process_seconds=time.monotonic()-t0,cpu_seconds=time.process_time(),
                  rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
    results_io.write_results(output,results=result,provenance=prov)
    print(result["stage"],result.get("error",result.get("decision")),flush=True)


if __name__=="__main__":
    main()
