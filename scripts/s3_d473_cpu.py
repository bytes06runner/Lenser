"""One consumed reservation. Controller is the sole wall and resource watchdog."""
import time
clock = time.monotonic_ns
START, UTC = clock(), time.time_ns()

import ctypes
import json
import os
from pathlib import Path
import platform
import resource
import signal
import subprocess
import sys
import warnings

# One absolute reservation. Even a blocked import or lost coordinator cannot
# leave workers running after the same deadline. Never catch the hard alarm.
if __name__ == "__main__":
    limit_ns = START+300_000_000_000
    if sys.argv[1:2] == ["--worker"]:
        limit_ns = min(limit_ns, int(os.environ.pop("D473_END_NS")))
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.setitimer(signal.ITIMER_REAL, max(.000001,(limit_ns-clock())/1e9))

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lenser import provenance, results_io
from scripts import s3_d473_account as a
from scripts.s3_d473_account import d, PRIVATE, OUT, TAG, NS, require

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


def preflight(cfg, prev):
    def git(*args):
        return subprocess.check_output(["git",*args],cwd=ROOT).decode().strip()
    tag = git("rev-parse","refs/tags/"+TAG+"^{commit}")
    require(ROOT==Path.cwd() and tag==git("rev-parse","HEAD") and
            not (os.path.lexists(PRIVATE) or os.path.lexists(OUT)), "closed or wrong tag")
    git("merge-base","--is-ancestor",cfg["parent"],tag)
    # No edits to the comparison, learning, screen, or historical evidence.
    changed = git("diff","--name-only",cfg["parent"],tag,"--","src","scripts","configs","results")
    require(all("d473" in path for path in changed.splitlines()),"unrelated changes")
    rt = prev["runtime"]
    require(sys.flags.isolated and sys.dont_write_bytecode and sys.byteorder=="little"
            and platform.python_version()==rt["python"] and platform.system()==rt["os"]
            and platform.machine()==rt["machine"] and platform.release()==rt["release"]
            and subprocess.check_output(["sysctl","-n","machdep.cpu.brand_string"]).decode().strip()==rt["cpu"]
            and all(os.environ.get(k)=="1" for k in THREADS), "environment")
    stamp = provenance.collect(seed=cfg["seed"], config=cfg, dataset_version=cfg["namespace"],
                               entry_point=__file__,packages=tuple(rt["packages"]),repo_root=ROOT)
    require(not stamp["git_dirty"] and stamp["git_commit"]==tag and stamp["packages"]==rt["packages"],
            "provenance")
    return stamp


def imports():
    for key,mod in tuple(sys.modules.items()):
        if key=="lenser" or key.startswith("lenser."):
            require(Path(mod.__file__).resolve().parent == ROOT/"src/lenser","foreign import")


def worker(slot):
    """Private interpreter, private scratch and cache. No sibling arrays."""
    from threadpoolctl import threadpool_info
    import numpy as np
    import numba
    root = PRIVATE/slot
    require(slot in ("S","L","R") and root==Path.cwd() and
            os.getppid()==int(os.environ.pop("D473_PARENT")) and
            d.digest(os.environ.pop("D473_KEY").encode())==(root/"token").read_text()
            and sys.flags.isolated and sys.dont_write_bytecode, "supervised only")
    (root/"started").touch(exist_ok=False)
    require(numba.config.CACHE_DIR==str(root/"jit") and os.environ["TMPDIR"]==str(root)
            and os.environ["CUDA_VISIBLE_DEVICES"]=="" and os.environ["NUMBA_DISABLE_CUDA"]=="1",
            "private runtime")
    import yaml
    spec = yaml.safe_load(a.SPEC.read_bytes())
    prev = yaml.safe_load(a.PREV.read_bytes())
    blas = ctypes.CDLL("/System/Library/Frameworks/Accelerate.framework/Accelerate")
    require(blas.BLASSetThreading(1)==0,"BLAS mode")
    def single():
        require(blas.BLASGetThreading()==1 and numba.config.NUMBA_NUM_THREADS==1
                and all(os.environ.get(k)=="1" for k in THREADS)
                and np.__config__.CONFIG["Build Dependencies"]["blas"]["name"]==prev["runtime"]["backend"]
                and all(lib["num_threads"]==1 for lib in threadpool_info()), "thread or backend")
        imports()
        return True
    single()
    put(root/"ready",b"ready")
    for t in range(4):
        require(sys.stdin.buffer.read(1)==bytes([t]),"missing dispatch")
        received = clock()
        image = (root/f"{t}.in").read_bytes()
        start = clock()
        trace = {}
        try:
            d.measure(image,spec,prev["checks"],trace)
            end = clock()
            single()
            record = dict(start=start, end=end, received=received, pid=os.getpid(), slot=slot,
                          trace=trace,digest=d.digest(d.canonical(trace)))
            put(root/f"{t}.out", d.canonical(record))
        except Exception as e:
            put(root/"rejected",d.canonical(dict(stage=t,trace=trace,error=type(e).__name__,
                                                 reason=str(e)[:180])))
            raise
    put(root/"done", d.canonical(dict(single=single(),tasks=4,peak=usage().ru_maxrss)))


def usage():
    return resource.getrusage(resource.RUSAGE_SELF)


def disk():
    total = OUT.stat().st_size if OUT.is_file() else 0
    for p in PRIVATE.rglob("*"):
        try:
            if p.is_file():
                total += p.stat().st_size
        except FileNotFoundError:
            pass
    return total


def reap(p, slot, row, flags):
    pid, status, u = os.wait4(p.pid, flags)
    if not pid:
        return False
    p.returncode = os.waitstatus_to_exitcode(status)
    row.update(exit=p.returncode, peak=max(row["peak"],u.ru_maxrss),
               cpu=u.ru_utime+u.ru_stime, stdout=(PRIVATE/slot/"stdout").stat().st_size,
               stderr=(PRIVATE/slot/"stderr").stat().st_size)
    p.stdin.close()
    return True


def terminate(p, slot, row):
    if p.returncode is None:
        try:
            os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError:
            pass
        reap(p,slot,row,0)


class Watch:
    def __init__(self, cfg, ledger, run):
        import psutil
        self.psutil = psutil
        self.rt, self.ledger, self.run = cfg["runtime"], ledger, run
        self.deadline = (self.rt["wall_seconds"]-self.rt["receipt_reserve_seconds"])*NS
        self.live = {}
        self.roster = run["processes"]
        self.peak = self.space = self.samples = 0
        self.pre = resource.getrusage(resource.RUSAGE_CHILDREN)

    def charge(self):
        u = usage()
        p = self.roster
        serial = p.get("S",{}).get("peak",0)
        parallel = sum(p.get(k,{}).get("peak",0) for k in "LR")
        parent = u.ru_utime+u.ru_stime
        pre_cpu = self.pre.ru_utime+self.pre.ru_stime
        self.space = max(self.space,disk())
        return dict(cpu=parent+pre_cpu+sum(row["cpu"] for row in p.values()),
                    parent_cpu=parent, pre_cpu=pre_cpu, parent_peak=u.ru_maxrss,
                    pre_peak=self.pre.ru_maxrss, serial_peak=serial, parallel_peak=parallel,
                    peak_sum=u.ru_maxrss+max(self.pre.ru_maxrss,serial,parallel),
                    rss_sample=self.peak,disk=self.space,samples=self.samples)

    def sample(self):
        total = self.psutil.Process().memory_info().rss
        self.samples += 1
        for slot, (p,proc) in list(self.live.items()):
            row = self.roster[slot]
            if reap(p,slot,row,os.WNOHANG):
                del self.live[slot]
                require(row["exit"]==row["stdout"]==row["stderr"]==0, "worker exit or diagnostic")
                done = json.loads((PRIVATE/slot/"done").read_bytes())
                require(done["single"] is True and done["tasks"]==4,"worker incomplete")
                row.update(single=True,tasks=4,peak=max(row["peak"],done["peak"]))
            else:
                try:
                    rss = proc.memory_info().rss
                    total += rss
                    row["peak"] = max(row["peak"],rss)
                    cpu = proc.cpu_times()
                    row["cpu"] = max(row["cpu"],cpu.user+cpu.system)
                except self.psutil.NoSuchProcess:
                    pass  # wait4 supplies terminal usage at the next poll
        self.peak = max(self.peak,total)
        a.resources(self.charge(),{"runtime":self.rt},self.ledger)
        require(max(clock()-START,time.time_ns()-UTC)<self.deadline,"receipt reserve")

    def until(self, slots, path=None):
        while True:
            self.sample()
            if path is None:
                if not self.live:
                    return
            elif all((PRIVATE/s/path).is_file() for s in slots):
                return
            else:
                require(all(s in self.live or (PRIVATE/s/path).is_file() for s in slots),"missing output")
            time.sleep(self.rt["sample_interval_seconds"])

    def start(self, slot):
        root = PRIVATE/slot
        root.mkdir(mode=0o700)
        secret = os.urandom(32).hex()
        put(root/"token",d.digest(secret.encode()).encode())
        env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root), LC_ALL="C",
                   XDG_CACHE_HOME=str(root/"xdg"), NUMBA_CACHE_DIR=str(root/"jit"),
                   NUMBA_DISABLE_CUDA="1", CUDA_VISIBLE_DEVICES="", D473_PARENT=str(os.getpid()),
                   D473_KEY=secret, D473_END_NS=str(limit_ns), **{k:"1" for k in THREADS})
        with (root/"stderr").open("xb") as err,(root/"stdout").open("xb") as out:
            p = subprocess.Popen([sys.executable,"-I","-B","-W","error",__file__,"--worker",slot],
                                 cwd=root,env=env,stdin=subprocess.PIPE,stdout=out,stderr=err,
                                 start_new_session=True)
        self.roster[slot] = dict(pid=p.pid,cpu=0,peak=0)
        try:
            self.live[slot] = p,self.psutil.Process(p.pid)
        except BaseException:
            terminate(p,slot,self.roster[slot])
            raise

    def phase(self, slots, schedule, images, refs, spec, lim):
        started = clock()
        for slot in slots:
            self.start(slot)
        self.until(slots,"ready")
        self.run["startup_ns"][slots] = clock()-started
        for t,indices in enumerate(schedule):
            pairs = list(zip(slots,indices,strict=True))
            record = dict(jobs=[],pids={s:self.live[s][0].pid for s in slots},staging=clock())
            self.run["batches"].append(record)
            for s,k in pairs:
                put(PRIVATE/s/f"{t}.in",images[k])
            record["dispatch"] = clock()
            for slot in slots:
                pipe = self.live[slot][0].stdin
                pipe.write(bytes([t]))
                pipe.flush()
            self.until(slots,f"{t}.out")
            for s,k in pairs:
                blob = (PRIVATE/s/f"{t}.out").read_bytes()
                job = json.loads(blob)
                require(d.canonical(job)==blob and job["slot"]==s,"transfer drift")
                job.update(index=k)
                record["jobs"].append(job)
            record["received"] = clock()
            a.check_batch(record,pairs,refs,self.run["manifest"],spec,lim,self.run["grid"])
            put(PRIVATE/f"{slots}{t}.checkpoint",d.canonical(record))
            record["committed"] = clock()
            if slots=="LR":
                span = (record["committed"] - self.run["batches"][-2]["committed"] if t else
                        record["committed"] - self.run["serial_end"] + self.run["serial_start"] - START)
                record["provisional_ns"] = span
                require(a.within(self.ledger,span), "concurrent batch cost")
        self.until(slots)

    def close(self):
        for slot,(p,_) in self.live.items():
            try:
                terminate(p,slot,self.roster[slot])
            except Exception as exc:
                self.run.update(complete=False,failure="cleanup",reason=type(exc).__name__)


def supervise():
    cfg, prev, spec = a.read()
    stamp = preflight(cfg, prev)
    rt = cfg["runtime"]
    ledger = a.allowance(cfg,prev)
    imports()
    PRIVATE.mkdir(mode=0o700,parents=True,exist_ok=False)
    put(PRIVATE/"consumed",stamp["git_commit"].encode())
    run = dict(start=START, start_utc_ns=UTC, complete=False, ledger=ledger, batches=[],
               processes={}, startup_ns={}, tag=TAG)
    w = Watch(cfg,ledger,run)
    try:
        raw, typed, grid = a.sources()
        n = spec["physics"]["observation"]["crop"]
        images = d.panel(cfg,n,raw)
        run.update(manifest=a.manifest(images,n,raw,typed),grid=grid)
        refs = {}
        w.sample()
        run["serial_start"] = clock()
        w.phase("S",cfg["schedule"]["serial"],images,refs,spec,prev["checks"])
        run["serial_end"] = clock()
        w.phase("LR",cfg["schedule"]["concurrent"],images,refs,spec,prev["checks"])
        run["complete"] = True
        a.verify(run,cfg,prev,spec)
    except Exception as exc:
        run.update(complete=False,failure=type(exc).__name__, reason=str(exc)[:200])
    finally:
        w.close()
    for slot in run["processes"]:
        path = PRIVATE/slot/"rejected"
        if path.is_file():
            run.setdefault("rejects",{})[slot] = json.loads(path.read_bytes())
    run["usage_before_write"] = w.charge()
    run["writing"] = clock()
    require(not os.path.lexists(OUT),"already written")
    results_io.write_results(OUT,results=run,provenance=stamp)
    ack = dict(sha256=a.hashing.file_sha256(OUT), usage=w.charge(), start=START)
    print(d.canonical(ack).decode(),flush=True)
    post = dict(utc_elapsed_ns=time.time_ns()-UTC, finish=clock(), timing=None)
    if run["complete"]:
        edges = [b["committed"] for b in run["batches"][4:]]
        post["timing"] = a.timing(ledger,edges,START,run["serial_start"],run["serial_end"],post["finish"])
    print(d.canonical(post).decode(),flush=True)
    a.resources(ack["usage"],cfg,ledger)
    require(clock()-START < rt["wall_seconds"]*NS and 0 < time.time_ns()-UTC < rt["wall_seconds"]*NS,
            "wall cap")
    if not run["complete"] or not post["timing"]["fits_budget"]:
        raise SystemExit(1)


def interrupt(signum, frame):
    raise InterruptedError(signum)


if __name__ == "__main__":
    warnings.simplefilter("error")
    if sys.argv[1:] == ["--once"]:
        for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):
            signal.signal(sig,interrupt)
        supervise()
    elif len(sys.argv)==3 and sys.argv[1]=="--worker":
        worker(sys.argv[2])
    else:
        raise SystemExit("single CPU registration only")
