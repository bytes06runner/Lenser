"""Isolated parity worker. No truth, fixtures or renderer in this projection."""
import time
clock = time.monotonic_ns
START, UTC = clock(), time.time_ns()

import ctypes
import json
import os
from pathlib import Path
import resource
import signal
import sys
import warnings

# One absolute reservation. Even a blocked import or lost coordinator cannot
# leave workers running after the same deadline. Never catch the hard alarm.
if __name__ == "__main__":
    limit_ns = START+900_000_000_000
    if sys.argv[1:2] == ["--worker"]:
        limit_ns = min(limit_ns, int(os.environ.pop("D474_END_NS")))
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.setitimer(signal.ITIMER_REAL, max(.000001,(limit_ns-clock())/1e9))

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"src"))
from lenser import d473 as d
from lenser.d473 import require, digest, wire, unpack
import numpy as np

THREADS = ("OMP_NUM_THREADS","NUMBA_NUM_THREADS","OPENBLAS_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS")


def put(path, data):
    """Publish only complete bytes. Every path belongs to one writer."""
    tmp = path.with_suffix(".partial")
    require(not os.path.lexists(path), "would overwrite")
    with tmp.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    tmp.rename(path)



def observe(g,trace):
    """Read the same materialized terms. No second optimizer or detector."""
    from lenser import d471_guard as reference
    original=g.measure
    def measure(model, crop, *, fields):
        trace["fields"]=digest(fields)
        result=original(model,crop,fields=fields)
        moments=np.asarray([result["terms"][key] for key in ("center","energy","bias","variance","robust")])
        require(moments.shape==(5,2*g.sites) and np.isfinite(moments).all() and result["rms"]>=1
                and (moments[1]>0).all() and (moments[3]>0).all()
                and (moments[4]>=moments[3]*(1-1e-10)).all()
                and result["digest"]==g.attempts[-2]["vector_sha256"]
                and result["continued"]==g.attempts[-1]["vector_sha256"],"protected terms")
        trace["terms"]=reference._digest(result)
        trace["materialized"]=result
        return result
    maps=g.maps
    def compare(record):
        raw,banks=maps(record)
        ref,reduced=reference._replay_maps(record["terms"],g.sites,g.count)
        verdict=reference._compare(reference._maps(raw,banks,g.sites,g.count),
                                   reference._maps(ref,reduced,g.sites,g.count))
        require(verdict["within_tolerance"] and verdict["identical_winners"],"scalar replay")
        trace["replay"]=verdict
        return raw,banks
    g.measure=measure
    g.maps=compare


def measure(blob, spec, lim, trace):
    """Only a single anonymous, immutable crop reaches the original Guarded path."""
    from lenser.d471_safety import NumericalGuard

    n = spec["physics"]["observation"]["crop"]
    image = np.frombuffer(blob, "<f8").reshape(n,n)
    require(wire(image,(n,n)) == blob and not image.flags.writeable, "transfer")
    monitor = NumericalGuard(spec)
    g = monitor.trace
    observe(g,trace)
    trace.update(image=digest(blob), grid=digest(wire(monitor._sites,(g.sites,2))))
    with warnings.catch_warnings(record=True) as events:
        warnings.simplefilter("error")
        warnings.filterwarnings("always", message=r".* encountered in matmul$", category=RuntimeWarning)
        try:
            raw, maps = monitor.run(image)
        finally:
            del g.measure,g.maps
            trace.update(attempts=g.attempts, operators=g.operators,
                         warnings=[str(e.message) for e in events])
        require(all(issubclass(e.category, RuntimeWarning) for e in events),"unexpected warning")
    trace["scores"] = unpack(raw,spec,lim)
    for name in (*spec["baseline"]["banks"], "reference_coarse"):
        size = g.count if name=="reference_coarse" else g.sites
        require(wire(maps[name],(size,)).hex() == trace["scores"]["fp64le"][name],
                "bank drift")
    require(wire(image,(n,n)) == blob, "modified input")
    trace["null"] = digest(g.null_fit[2].tobytes())
    trace["retained"] = {key:digest(np.asarray(g.joint_fit[key+"_fit"]["params"],"<f8").tobytes())
                         for key in ("source","detector")}
    return trace


def imports():
    for key,mod in tuple(sys.modules.items()):
        if key=="lenser" or key.startswith("lenser."):
            require(Path(mod.__file__).resolve().parent == ROOT/"src/lenser","foreign import")


def worker(slot):
    """Private interpreter, private scratch and cache. No sibling arrays."""
    from threadpoolctl import threadpool_info
    import numpy as np
    import numba
    root = ROOT.parent/slot
    require(slot in ("S","L","R") and root==Path.cwd() and
            os.getppid()==int(os.environ.pop("D474_PARENT")) and
            d.digest(os.environ.pop("D474_KEY").encode())==(root/"token").read_text()
            and sys.flags.isolated and sys.dont_write_bytecode, "supervised only")
    (root/"started").touch(exist_ok=False)
    require(numba.config.CACHE_DIR==str(root/"jit") and os.environ["TMPDIR"]==str(root)
            and os.environ["CUDA_VISIBLE_DEVICES"]=="" and os.environ["NUMBA_DISABLE_CUDA"]=="1",
            "private runtime")
    import yaml
    spec = yaml.safe_load((ROOT/"spec.yaml").read_bytes())
    prev = json.loads((ROOT/"limits.json").read_bytes())
    blas = ctypes.CDLL("/System/Library/Frameworks/Accelerate.framework/Accelerate")
    require(blas.BLASSetThreading(1)==0,"BLAS mode")
    def single():
        require(blas.BLASGetThreading()==1 and numba.config.NUMBA_NUM_THREADS==1
                and all(os.environ.get(k)=="1" for k in THREADS)
                and np.__config__.CONFIG["Build Dependencies"]["blas"]["name"]==prev["runtime"]["backend"]
                and all(lib["num_threads"]==1 for lib in threadpool_info()), "thread or backend")
        imports()
        return True
    from lenstronomy.Conf import config_loader
    require(config_loader.conf_file==config_loader.default_config_file,"external config")
    single()
    put(root/"ready",b"ready")
    for t in range(16):
        require(sys.stdin.buffer.read(1)==bytes([t]),"missing dispatch")
        received = clock()
        image = (root/f"{t}.in").read_bytes()
        (root/f"{t}.in").unlink()
        start = clock()
        trace = {}
        try:
            measure(image,spec,prev["checks"],trace)
            end = clock()
            single()
            record = dict(start=start, end=end, received=received, pid=os.getpid(), slot=slot,
                          trace=trace,digest=d.digest(d.canonical(trace)))
            put(root/f"{t}.out", d.canonical(record))
        except Exception as e:
            put(root/"rejected",d.canonical(dict(stage=t,trace=trace,error=type(e).__name__,
                                                 reason=str(e)[:180])))
            raise
    put(root/"done", d.canonical(dict(single=single(),tasks=16,peak=usage().ru_maxrss)))


def usage():
    return resource.getrusage(resource.RUSAGE_SELF)


if __name__=="__main__":
    warnings.simplefilter("error")
    require(len(sys.argv)==3 and sys.argv[1]=="--worker","supervised only")
    worker(sys.argv[2])
