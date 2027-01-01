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
    limit_ns = START+900_000_000_000
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.setitimer(signal.ITIMER_REAL, max(.000001,(limit_ns-clock())/1e9))

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"src"))
from lenser import provenance, results_io
from scripts import s3_d474_account as a
from scripts.s3_d474_account import d, PRIVATE, OUT, TAG, NS, require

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


def preflight(cfg, prev, info):
    def git(*args):
        return subprocess.check_output(["git",*args],cwd=ROOT).decode().strip()
    tag = git("rev-parse","refs/tags/"+TAG+"^{commit}")
    require(ROOT==Path.cwd() and tag==git("rev-parse","HEAD") and
            not (os.path.lexists(PRIVATE) or os.path.lexists(OUT)), "closed or wrong tag")
    git("merge-base","--is-ancestor",cfg["parent"],tag)
    # No edits to the comparison, learning, screen, or historical evidence.
    changed = git("diff","--name-only",cfg["parent"],tag,"--","src","scripts","configs","results")
    require(all("d474" in path or path==a.lineage.REG for path in changed.splitlines()),"unrelated changes")
    rt = prev["runtime"]
    require(sys.flags.isolated and sys.dont_write_bytecode and sys.byteorder=="little"
            and platform.python_version()==rt["python"] and platform.system()==rt["os"]
            and platform.machine()==rt["machine"] and platform.release()==rt["release"]
            and subprocess.check_output(["sysctl","-n","machdep.cpu.brand_string"]).decode().strip()==rt["cpu"]
            and all(os.environ.get(k)=="1" for k in THREADS), "environment")
    stamp = provenance.collect(seed=info["master"], config=cfg, dataset_version=info["namespace"],
                               entry_point=__file__,packages=tuple(rt["packages"]),repo_root=ROOT)
    require(not stamp["git_dirty"] and stamp["git_commit"]==tag and stamp["packages"]==rt["packages"],
            "provenance")
    return stamp


def imports():
    for key,mod in tuple(sys.modules.items()):
        if key=="lenser" or key.startswith("lenser."):
            require(Path(mod.__file__).resolve().parent == ROOT/"src/lenser","foreign import")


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
        self.batch_origin = None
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
        if self.batch_origin is not None:
            span=clock()-self.batch_origin
            if not a.within(self.ledger,span):
                self.run["timeout_ns"]=span
                raise TimeoutError("running protected batch cost")
        total = self.psutil.Process().memory_info().rss
        self.samples += 1
        for slot, (p,proc) in list(self.live.items()):
            row = self.roster[slot]
            if reap(p,slot,row,os.WNOHANG):
                del self.live[slot]
                require(row["exit"]==row["stdout"]==row["stderr"]==0, "worker exit or diagnostic")
                done = json.loads((PRIVATE/slot/"done").read_bytes())
                require(done["single"] is True and done["tasks"]==a.N,"worker incomplete")
                row.update(single=True,tasks=a.N,peak=max(row["peak"],done["peak"]))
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
                   NUMBA_DISABLE_CUDA="1", CUDA_VISIBLE_DEVICES="", D474_PARENT=str(os.getpid()),
                   D474_KEY=secret, D474_END_NS=str(limit_ns), **{k:"1" for k in THREADS})
        with (root/"stderr").open("xb") as err,(root/"stdout").open("xb") as out:
            p = subprocess.Popen([sys.executable,"-I","-B","-W","error",str(PRIVATE/"projection/scripts/s3_d474_worker.py"),"--worker",slot],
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
        if slots=="LR":
            self.batch_origin=self.run["serial_end"]-(self.run["render_start"]-START)
            self.sample()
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
            for job in record["jobs"]:
                require(job["trace"]["fields"]==self.run["fields"]["fields"],"bank mismatch")
                a.independent(job["trace"],spec,lim)
            put(PRIVATE/f"{slots}{t}.checkpoint",d.canonical(record))
            record["committed"] = clock()
            if slots=="LR":
                span = (record["committed"] - self.run["batches"][-2]["committed"] if t else
                        record["committed"] - self.run["serial_end"] + self.run["render_start"] - START)
                record["provisional_ns"] = span
                require(a.within(self.ledger,span), "concurrent batch cost")
                if t+1<len(schedule):
                    self.batch_origin=record["committed"]
        self.until(slots)

    def close(self):
        for slot,(p,_) in self.live.items():
            try:
                terminate(p,slot,self.roster[slot])
            except Exception as exc:
                self.run.update(complete=False,failure="cleanup",reason=type(exc).__name__)


def project(prev):
    from scripts.s3_d471_package import KERNELS
    tree=PRIVATE/"projection"
    modules=(*KERNELS,"__init__","hashing","provenance","results_io","d471_guard","d471_safety","d473")
    files=["src/lenser/"+m+".py" for m in modules]+["scripts/s3_d474_worker.py","LICENSE"]
    manifest={}
    for path in files:
        (tree/path).parent.mkdir(exist_ok=True,parents=True)
        blob=(ROOT/path).read_bytes()
        put(tree/path,blob)
        manifest[path]=d.digest(blob)
        require(a.hashing.file_sha256(tree/path)==manifest[path],"projection")
    put(tree/"spec.yaml",a.old.SPEC.read_bytes())
    put(tree/"limits.json",d.canonical(dict(runtime=dict(backend=prev["runtime"]["backend"]),
                                          checks=prev["checks"])))
    for settings in ("spec.yaml","limits.json"):
        manifest[settings]=a.hashing.file_sha256(tree/settings)
    return manifest


def render(cfg,prev,spec,info,w):
    from copy import deepcopy
    from lenser import d474_physics as physics
    from threadpoolctl import threadpool_info
    from lenstronomy.Conf import config_loader
    import numba
    require(config_loader.conf_file==config_loader.default_config_file and
            numba.config.CACHE_DIR==str(PRIVATE/"jit") and numba.config.NUMBA_NUM_THREADS==1,
            "renderer configuration")
    blas=ctypes.CDLL("/System/Library/Frameworks/Accelerate.framework/Accelerate")
    require(blas.BLASSetThreading(1)==0,"thread control")
    run=w.run
    used,run["grid"]=a.exclusions(info,prev)
    active=deepcopy(spec)
    active["sources"].update(master=info["master"],namespace=info["namespace"])
    obs=active["physics"]["observation"]
    c=cfg["controls"]
    tol=c["algebra_tolerance"]
    truth=PRIVATE/"truth"
    truth.mkdir(mode=0o700)
    run["controls"]=physics.controls(obs,tol)
    run["fields"]=physics.check_fields(spec)
    require(run["grid"]==run["fields"]["grid"],"grid identity")
    w.sample()
    run["optics_end"]=clock()
    blobs=[]
    for i in range(c["pair_count"]):
        started=clock()
        pair,audit,times=physics.one(active,i,tol)
        generated=clock()
        payload=d.canonical(audit)
        put(truth/f"{i}.json",payload)
        row={k:audit[k] for k in ("checks","violations","passed","deflection_relative",
                                  "unit_flux","clean_relative","change_relative","background_variance_e2")}
        row.update(render_ns=times,generate_ns=generated-started,commitment=d.digest(payload))
        run["physical"].append(row)
        a.check_pair(pair,audit,i,info,obs["crop"],used,c)
        require(blas.BLASGetThreading()==1 and all(lib["num_threads"]==1 for lib in threadpool_info()),
                "renderer threading")
        blobs.extend(pair)
        imports()
        w.sample()
        row["total_ns"]=clock()-started
    images,run["manifest"]=a.anonymous(blobs,obs["crop"])
    put(truth/"sealed",d.canonical([row["commitment"] for row in run["physical"]]))
    return images


def redacted(run):
    """Hide all score bytes and coordinates. Bind the private evidence by exact digests."""
    def hide(trace):
        trace.pop("materialized",None)
        scores=trace.get("scores")
        if scores:
            trace["scores"]=dict(fp=scores["fp"],peak_digest=d.digest(d.canonical(scores["peaks"])))
    for b in run["batches"]:
        for j in b["jobs"]:
            hide(j["trace"])
    for item in run.get("rejects",{}).values():
        hide(item["trace"])
    return run


def soft_stop():
    # Interruptible evidence deadline. SIGALRM remains independent even if
    # an uninterruptible native call delays the soft exception.
    import threading
    stop=threading.Event()
    def alarm():
        if not stop.wait(max(0,(limit_ns-15*NS-clock())/NS)):
            os.kill(os.getpid(),signal.SIGUSR1)
    signal.signal(signal.SIGUSR1,interrupt)
    threading.Thread(target=alarm,daemon=True).start()
    return stop


def supervise():
    cfg,prev,spec,info=a.read()
    stamp=preflight(cfg,prev,info)
    ledger=a.allowance(cfg)
    rt=cfg["runtime"]
    imports()
    PRIVATE.mkdir(mode=0o700,parents=True,exist_ok=False)
    put(PRIVATE/"consumed",stamp["git_commit"].encode())
    os.environ.update(HOME=str(PRIVATE),TMPDIR=str(PRIVATE),XDG_CONFIG_HOME=str(PRIVATE/"config"),
                      XDG_CACHE_HOME=str(PRIVATE/"xdg"),NUMBA_CACHE_DIR=str(PRIVATE/"jit"),
                      NUMBA_DISABLE_CUDA="1",CUDA_VISIBLE_DEVICES="")
    run=dict(start=START,start_utc_ns=UTC,complete=False,ledger=ledger,batches=[],physical=[],
             processes={},startup_ns={},tag=TAG)
    w=Watch(cfg,ledger,run)
    stop=soft_stop()
    try:
        run["projection"]=project(prev)
        run["render_start"]=clock()
        images=render(cfg,prev,spec,info,w)
        w.sample()
        refs={}
        run["serial_start"]=clock()
        w.phase("S",a.SERIAL,images,refs,spec,prev["checks"])
        run["serial_end"]=clock()
        w.phase("LR",a.PARALLEL,images,refs,spec,prev["checks"])
        run["complete"]=True
        a.verify(run,cfg,prev,spec)
        w.sample()
    except Exception as exc:
        import traceback
        run.update(complete=False,failure=type(exc).__name__,reason=str(exc)[:200])
        put(PRIVATE/"failure.txt",traceback.format_exc().encode())
    finally:
        stop.set()
        w.close()
    for slot in run["processes"]:
        path=PRIVATE/slot/"rejected"
        if path.is_file():
            run.setdefault("rejects",{})[slot]=json.loads(path.read_bytes())
    run["usage_before_write"]=w.charge()
    run["writing"]=clock()
    require(not os.path.lexists(OUT),"already written")
    results_io.write_results(OUT,results=redacted(run),provenance=stamp)
    ack=dict(sha256=a.hashing.file_sha256(OUT),usage=w.charge(),start=START)
    print(d.canonical(ack).decode(),flush=True)
    post=dict(utc_elapsed_ns=time.time_ns()-UTC,finish=clock(),timing=None)
    if run["complete"]:
        post["timing"]=a.timing(ledger,run,post["finish"])
    print(d.canonical(post).decode(),flush=True)
    a.resources(ack["usage"],cfg,ledger)
    require(clock()-START < rt["wall_seconds"]*NS and 0 < time.time_ns()-UTC < rt["wall_seconds"]*NS,
            "wall cap")
    if not run["complete"] or not post["timing"]["fits_budget"]:
        raise SystemExit(1)


def interrupt(signum,frame):
    raise InterruptedError(signum)


if __name__=="__main__":
    warnings.simplefilter("error")
    require(sys.argv[1:]==["--once"],"one CPU registration only")
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):
        signal.signal(sig,interrupt)
    supervise()
