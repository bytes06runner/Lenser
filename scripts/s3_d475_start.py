"""One registered cold-start smoke. The only task byte requests immediate exit."""
import time
T=time.monotonic_ns
START=T()
import signal
if __name__=="__main__":
    signal.alarm(60)

from pathlib import Path
import json
import os
import platform
import resource
import subprocess
import sys
import warnings

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"src"),str(ROOT)]
from scripts import s3_d475_env as env
from scripts.s3_d475_env import require

TAG="d475-startup-v1"
BASE=ROOT/"logs/private/d475_start_v1"
OUT=ROOT/"results/p6/s3_d475_start_v1.json"
CONFIG=ROOT/"configs/p6_s3_d475_start_v1.yaml"
NS=10**9


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT).decode().strip()


def machine(prev):
    rt=prev["runtime"]
    require(platform.system()==rt["os"] and platform.release()==rt["release"] and
            platform.machine()==rt["machine"] and platform.python_version()==rt["python"]
            and subprocess.check_output(["/usr/sbin/sysctl","-n","machdep.cpu.brand_string"]
            ).decode().strip()==rt["cpu"],"host")


def negative():
    """Necessarily fails in a fresh, deliberately incorrect child only."""
    bad=BASE/"missing"
    child=env.environment(BASE/"C")
    child["XDG_CONFIG_HOME"]=str(bad)
    require(not bad.exists(),"negative setup")
    p=subprocess.run([sys.executable,"-I","-B","-W","error","-c",
                      "from astropy.cosmology import FlatLambdaCDM"],env=child,cwd=BASE/"C",
                     capture_output=True,timeout=10,check=False)
    reason=p.stderr.decode().strip().splitlines()[-1]
    expected=("astropy.utils.exceptions.AstropyUserWarning: XDG_CONFIG_HOME is set to "+str(bad)+
              ", but no such file or directory was found. This environment variable will be ignored.")
    require(p.returncode==1 and not p.stdout and reason==expected and not bad.exists(),"negative regression")
    (BASE/"negative.log").write_bytes(p.stderr)
    return dict(exit=p.returncode,expected_error=reason.replace(str(bad),"<absent>"),
                trace_sha256=env.sha256(p.stderr).hexdigest())


def positive(slot,deadline):
    """The production worker has the same executable, flags, files, cwd and environment."""
    root=BASE/slot
    secret=os.urandom(32).hex()
    (root/"token").write_text(env.sha256(secret.encode()).hexdigest())
    start=T()
    p=subprocess.run(env.command(BASE,slot),env=env.child(BASE,slot,secret,deadline),cwd=root,
                     input=b"!",capture_output=True,start_new_session=True,timeout=min(12,(deadline-T())/NS))
    (root/"stderr").write_bytes(p.stderr)
    require(p.returncode==0 and not p.stdout and not p.stderr and
            (root/"ready").read_bytes()==b"ready" and (root/"startup-only").read_bytes()==b"no tasks"
            and not list(root.glob("*.out")) and not list(root.glob("*.in")),"child startup "+slot)
    return dict(elapsed_ns=T()-start,exit=p.returncode,env=json.loads((root/"environment.json").read_bytes()))


def smoke():
    require(Path.cwd()==ROOT and not os.path.lexists(OUT) and not os.path.lexists(BASE) and
            git("rev-parse","refs/tags/"+TAG+"^{commit}")==git("rev-parse","HEAD"),"closed or wrong commit")
    dirs=env.bootstrap(BASE)
    from lenser import provenance, results_io
    from scripts import s3_d474_account as prior, s3_d475_projection as projection
    import yaml
    cfg=yaml.safe_load(CONFIG.read_bytes())
    _,prev,_,manifest=prior.read()
    pins=manifest["dependencies"]
    machine(prev)
    stamp=provenance.collect(seed=0,config=cfg,dataset_version="D475 imports only",entry_point=__file__,
                             packages=tuple(pins),repo_root=ROOT)
    require(not stamp["git_dirty"] and git("rev-parse","HEAD^")==cfg["parent"] and
            cfg["registration"]==TAG and stamp["packages"]=={k:v["version"] for k,v in pins.items()},
            "provenance")
    (BASE/"consumed").write_text(stamp["git_commit"])
    limits=cfg["limits"]
    deadline=START+limits["startup_wall"]*NS
    r=dict(start=START,complete=False,slots={},directories=dirs,limits=limits)
    try:
        require(limits["startup_wall"]==60 and cfg["slots"]==list(env.SLOTS),"settings")
        r["negative"]=negative()
        r["projection"]=projection.project(BASE,prev,pins)
        r["controller"]=env.validate(BASE/"C",ROOT,pins)
        for slot in env.SLOTS[1:]:
            item=positive(slot,deadline)
            require(item["env"]==dict(r["controller"],slot=slot),"slot mismatch")
            r["slots"][slot]=item
        r["complete"]=True
    except Exception as exc:
        import traceback
        (BASE/"error.log").write_text(traceback.format_exc())
        r.update(failure=type(exc).__name__,reason=str(exc).replace(str(ROOT),"<checkout>")[:160])
    parent=resource.getrusage(resource.RUSAGE_SELF)
    children=resource.getrusage(resource.RUSAGE_CHILDREN)
    r.update(peak=parent.ru_maxrss+children.ru_maxrss,
             cpu=sum(v.ru_utime+v.ru_stime for v in (parent,children)),
             disk=sum(p.stat().st_size for p in BASE.rglob("*") if p.is_file()),elapsed_ns=T()-START)
    results_io.write_results(OUT,results=r,provenance=stamp)
    ack=dict(receipt=prior.hashing.file_sha256(OUT),elapsed_ns=T()-START)
    print(json.dumps(ack,sort_keys=True),flush=True)
    require(r["complete"] and r["peak"]<limits["bytes"] and r["disk"]+OUT.stat().st_size<limits["bytes"]
            and T()<deadline,"smoke incomplete")


if __name__=="__main__":
    require(sys.argv[1:]==["--startup-only"],"startup only")
    warnings.simplefilter("error")
    smoke()
