"""One supervised artificial CPU check. No scientific inputs or execution modes."""
import time
START = time.monotonic()

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import warnings

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lenser import provenance, results_io


def provenance_check():
    src = (ROOT/"src/lenser").resolve()
    for key,mod in tuple(sys.modules.items()):
        if key=="lenser" or key.startswith("lenser."):
            require(Path(mod.__file__).resolve().parent == src,"foreign import")


def disk_use():
    total = OUT.stat().st_size if OUT.is_file() else 0
    for path in PRIVATE.rglob("*"):
        try:
            if path.is_file():
                total += path.stat().st_size
        except FileNotFoundError:
            continue
    return total

POLICY = ROOT/"configs/p6_s3_d472_cpu_v1.yaml"
PLAN = ROOT/"configs/p6_s3_d471_proposal_v1.yaml"
COST = ROOT/"configs/p6_s3_d471_close_v1.yaml"
OUT = ROOT/"results/p6/s3_d472_cpu_v1.json"
PRIVATE = ROOT/"logs/private/d472_cpu_v1"
TAG = "d472-fixed-cpu-v1"
THREADS = ("NUMBA_NUM_THREADS","OMP_NUM_THREADS","OPENBLAS_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def policy():
    cfg = yaml.safe_load(POLICY.read_bytes())
    require(cfg["registration"]==TAG and cfg["scope"]=="one_artificial_cpu_check"
            and cfg["holdout"]=="sealed" and cfg["inputs"]==[]
            and cfg["training"] is cfg["science"] is False and cfg["runtime"]["gpu"]==0
            and cfg["runtime"]["hard_seconds"]==900 and cfg["runtime"]["workers"]==1
            and not cfg["future"]["registered"] and not cfg["cost"]["full_data_authorized"],
            "scope")
    for path,h in cfg["inherit"].items():
        require(fingerprint(ROOT/path)==h,"changed input")
    return cfg


def prereqs(cfg,entry=__file__):
    tag = git("rev-parse","refs/tags/"+TAG+"^{commit}").decode().strip()
    require(not os.path.lexists(OUT) and not os.path.lexists(PRIVATE), "already consumed")
    require(provenance.git_commit(ROOT)==tag and not provenance.git_is_dirty(ROOT), "clean tag")
    git("merge-base","--is-ancestor",cfg["parent"],tag)
    git("diff","--exit-code",cfg["parent"],tag,"--",
        *["src/lenser/"+k+".py" for k in (
            "d471_guard","d471_safety","arc_scale","arc_null","arc_prediction","refinement",
            "positive_refit","joint_light","inference_gate","local_sensitivity","source_grid","halo_scan")])
    rt = cfg["runtime"]
    require(time.monotonic()-START < rt["reserve_receipt_s"], "preflight time")
    require(sys.flags.isolated and sys.dont_write_bytecode and platform.system()==rt["os"]
            and platform.release()==rt["release"] and platform.machine()==rt["machine"]
            and platform.python_version()==rt["python"]
            and subprocess.check_output(["sysctl","-n","machdep.cpu.brand_string"]).decode().strip()==rt["cpu"]
            and all(os.getenv(k)=="1" for k in THREADS), "runtime")
    stamp = provenance.collect(seed=cfg["panel"]["seed"], config=cfg,
                               dataset_version="D472 algebra only "+tag, entry_point=entry,
                               packages=tuple(rt["packages"]),repo_root=ROOT)
    require(stamp["git_commit"]==tag and not stamp["git_dirty"]
            and stamp["packages"]==rt["packages"], "provenance")
    return stamp


def guard(image, spec, lim, row):
    import numpy as np
    from lenser.d471_safety import NumericalGuard
    from lenser.d472_checks import digest
    from lenser.d472 import valid
    monitor = NumericalGuard(spec)
    try:
        raw, maps = monitor.run(image)
        require(monitor.trace.operators==1 and monitor.trace.attempts
                and all(x["accepted"] for x in monitor.trace.attempts), "fit history")
        require(np.array_equal(maps["both_fine"],np.maximum(*raw))
                and np.array_equal(maps["small_fine"],raw[1]), "bank reduction")
        row["raw"] = digest(raw)
        for name in spec["baseline"]["banks"]:
            values = valid(maps[name])
            row[name] = digest(values)
            leader, second = np.sort(values)[-2:][::-1]
            # An exact tie is a defined loss. An unresolved nonzero separation blocks.
            tol = lim["separation"]*(lim["atol"]+lim["rtol"]*abs(leader))
            require((leader==second or leader-second>tol+lim["separation"]*(lim["atol"]+lim["rtol"]*abs(second)))
                    and (leader==0 or abs(leader)>tol), "ambiguous Guarded score")
    finally:
        row["attempts"] = monitor.trace.attempts
        row["operators"] = monitor.trace.operators


def numerics(out,cfg,report):
    import numpy as np
    from lenser import d472 as m, d472_reference as ref, d472_checks as c, d471_guard
    spec = yaml.safe_load(PLAN.read_bytes())
    alt = yaml.safe_load(COST.read_bytes())["alternative"]
    lim = cfg["checks"]
    out["backend"] = np.__config__.CONFIG["Build Dependencies"]["blas"]["name"]
    require(out["backend"]=="accelerate","numerical backend")
    sites = d471_guard.grid(spec)
    # Cache only the small artificial panel. Scoring receives an isolated array.
    provenance_check()
    out["stage"] = "fixed panels"
    blocks, blind, protected, hashes = c.fixtures(spec,cfg)
    out["inputs"] = hashes
    out["sites"] = c.digest(sites)
    out["startup_s"] = time.monotonic()-START
    out["stage"] = "identities"
    report()
    with np.errstate(over="raise",divide="raise",invalid="raise"):
        out["identities"] = c.controls(spec,alt,cfg,sites,blocks,blind)
        cycles = out["cycles"] = []
        for cycle in range(cfg["panel"]["passes"]):
            run = {}
            cycles.append(run)
            out["stage"] = "moments"
            tick = time.monotonic()
            a = m.solve(blocks,sites,spec,alt,lim)
            run["moments_s"] = time.monotonic()-tick
            out["stage"] = "independent QR"
            tick = time.monotonic()
            b = ref.solve(blocks,sites,spec,alt)
            run["qr_s"] = time.monotonic()-tick
            out["stage"] = "comparison"
            tick = time.monotonic()
            run["fit"] = c.compare_fits(a,b,lim)
            run["checks_s"] = time.monotonic()-tick
            out["stage"] = "blind replay"
            tick = time.monotonic()
            panel = blind[::-1] if cycle else blind
            require(all(c.digest(z)==hashes[f"blind/{i}"] for i,z in enumerate(blind)), "blind drift")
            run["predictions"] = c.predictions(a,b,panel,sites,spec,alt,lim)
            run["predict_s"] = time.monotonic()-tick
            run["qr_digests"] = {key:c.digest(v["theta"]) for key,v in b["arms"].items()}
            if cycle:
                require(all(cycles[0][k]==run[k] for k in ("fit","predictions","qr_digests")),
                        "replay drift")
            report()
    warnings.filterwarnings("always",message=r".* encountered in matmul$",category=RuntimeWarning)
    out["stage"] = "protected"
    rows = out["protected"] = []
    for cycle in range(cfg["panel"]["passes"]):
        for index in (reversed(range(len(protected))) if cycle else range(len(protected))):
            image = protected[index]
            require(c.digest(image)==hashes[f"operator/{index}"],"operator drift")
            row = dict(panel=index, cycle=cycle)
            rows.append(row)
            report()
            tick = time.monotonic()
            try:
                guard(image,spec,lim,row)
                if cycle:
                    require(all(rows[index].get(k)==row[k] for k in row
                                if k not in ("cycle","seconds")), "guard replay")
                row["complete"] = True
            finally:
                row["seconds"] = time.monotonic()-tick
                report()
    provenance_check()
    out["stage"] = "done"


def worker(cfg):
    import numpy as np
    out = dict(stage="startup",passed=False)
    def encode(o):
        if isinstance(o,np.generic):
            return o.item()
        raise TypeError(type(o).__name__)
    def checkpoint():
        out["rss"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        out["elapsed_s"] = time.monotonic()-START
        print(json.dumps(out,allow_nan=False,default=encode),flush=True)
    with warnings.catch_warnings(record=True) as events:
        warnings.simplefilter("error")
        try:
            numerics(out,cfg,checkpoint)
            out["passed"] = True
        except Exception as exc:
            import traceback
            last = traceback.extract_tb(exc.__traceback__)[-1]
            out.update(error=type(exc).__name__,reason=str(exc)[:220],file=Path(last.filename).name,line=last.lineno)
        messages = Counter(str(ev.message)[:175] for ev in events)
        out["warnings"] = dict(messages)
        if any(not (issubclass(ev.category,RuntimeWarning)
                    and str(ev.message).endswith(" encountered in matmul")) for ev in events):
            out["passed"] = False
            out["warning_veto"] = True
        checkpoint()


def supervise():
    import psutil
    require(os.getppid()==int(os.environ.pop("D472_WATCH_PID")), "need outer watchdog")
    cfg = policy()
    stamp = prereqs(cfg)
    rt = cfg["runtime"]
    deadline = START + rt["hard_seconds"] - rt["reserve_receipt_s"]
    PRIVATE.mkdir(mode=0o700,parents=True,exist_ok=False)
    lock = PRIVATE/"consumed"
    token = os.urandom(32).hex()
    lock.write_text(sha256(token.encode()).hexdigest())
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="",NUMBA_CACHE_DIR=str(PRIVATE/"cache"),
               TMPDIR=str(PRIVATE), D472_ONCE=token)
    out = dict(passed=False, tag=TAG,peak_bytes=0,scratch_bytes=0)
    log = PRIVATE/"progress.jsonl"
    with log.open("xb") as stdout, (PRIVATE/"stderr").open("xb") as err:
        p = subprocess.Popen([sys.executable,"-I","-B",__file__,"worker"],cwd=ROOT,
                             env=env,stdout=stdout,stderr=err)
        proc = psutil.Process(p.pid)
        try:
            while p.poll() is None:
                if time.monotonic() >= deadline:
                    out["stop"] = "wall"
                    break
                try:
                    rss = proc.memory_info().rss + psutil.Process().memory_info().rss
                except psutil.NoSuchProcess:
                    p.wait(timeout=1)
                    break
                disk = disk_use()
                out["peak_bytes"] = max(out["peak_bytes"],rss)
                out["scratch_bytes"] = max(out["scratch_bytes"],disk)
                if rss>=rt["peak_bytes"] or disk>=rt["disk_bytes"]:
                    out["stop"] = "resource"
                    break
                time.sleep(.1)
        finally:
            if p.poll() is None:
                p.kill()
            out["returncode"] = p.wait()
    for line in log.read_bytes().splitlines():
        try:
            out["worker"] = json.loads(line)
        except ValueError:
            out["stop"] = "incomplete checkpoint"
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    parent = resource.getrusage(resource.RUSAGE_SELF)
    out.update(worker_peak_bytes=child.ru_maxrss,supervisor_peak_bytes=parent.ru_maxrss,
               worker_cpu_s=child.ru_utime+child.ru_stime,supervisor_cpu_s=parent.ru_utime+parent.ru_stime,
               stderr_bytes=(PRIVATE/"stderr").stat().st_size)
    out["peak_bytes"] = max(out["peak_bytes"],child.ru_maxrss+parent.ru_maxrss)
    out["scratch_bytes"] = max(out["scratch_bytes"],
                               disk_use())
    out["wall_s"] = time.monotonic()-START
    out["passed"] = (out.get("worker",{}).get("passed") is True and out["returncode"]==0
                     and out["stderr_bytes"]==0 and "stop" not in out and time.monotonic()<deadline
                     and out["peak_bytes"]<rt["peak_bytes"] and out["scratch_bytes"]<rt["disk_bytes"])
    results_io.write_results(OUT,results=out,provenance=stamp)
    print(OUT, out["passed"],out["wall_s"],out.get("worker",{}).get("stage"))
    if not out["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    if sys.argv[1:]==["worker"]:
        f = PRIVATE/"consumed"
        require(f.is_file() and sha256(os.environ.pop("D472_ONCE").encode()).hexdigest()==f.read_text(),
                "missing supervisor")
        (PRIVATE/"started").touch(exist_ok=False)
        worker(policy())
    elif sys.argv[1:]==["--once"]:
        supervise()
    else:
        raise SystemExit("one registered check only")
