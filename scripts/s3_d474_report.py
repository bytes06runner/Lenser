"""Receipt-only review. Never invoke the registered worker, draw or score an image."""
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lenser import provenance, results_io
from scripts import s3_d474_account as a
from scripts.s3_d474_account import require,d,NS

REG="e69b85d5f33484909c1213ade123239a9415e1d3"
OUT=ROOT/"results/p6/s3_d474_review_v1.json"
MARKER="<checkout>"
ORIGINAL="0466561cd562bcd03d16023400f1de857837b701c1b6d1dba7142cfea7ac048e"


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def local():
    """Keep original bytes, replace just the private path prefix in the public copy."""
    root=a.PRIVATE
    require((root/"consumed").read_text()==REG,"consumption")
    blob=a.OUT.read_bytes()
    require(d.digest(blob)==ORIGINAL and blob.count(str(ROOT).encode())==1,"original identity")
    run=results_io.read_results(a.OUT)
    failure=(root/"failure.txt").read_bytes()
    stdout=(root.parent/"d474_stdout.txt").read_bytes()
    ack,post=map(json.loads,stdout.splitlines())
    require(run["results"]["reason"] in failure.decode() and ack["sha256"]==ORIGINAL,
            "original exception")
    require(all(d.digest((root/"projection"/p).read_bytes())==h
                for p,h in run["results"]["projection"].items()),"projection bytes")
    require(not any((root/s).exists() for s in ("S","L","R")) and
            not any((root/"truth").iterdir()),"unexpected worker or fixture artifact")
    return dict(archive=json.loads(blob.replace(str(ROOT).encode(),MARKER.encode())),
                traceback=failure.decode().replace(str(ROOT),MARKER),
                trace_sha256=d.digest(failure),stdout_sha256=d.digest(stdout),ack=ack,post=post,
                exit=int((root.parent/"d474_exit.txt").read_text()),
                stderr=(root.parent/"d474_stderr.txt").stat().st_size)


def check(shell):
    cfg,prev,spec,info=a.read()
    require(git("rev-parse","refs/tags/"+a.TAG+"^{commit}").decode().strip()==REG and
            git("rev-parse",REG+"^").decode().strip()==cfg["parent"],"registration")
    for path in ("scripts/s3_d474_cpu.py","scripts/s3_d474_account.py","scripts/s3_d474_lineage.py",
                 "scripts/s3_d474_worker.py","src/lenser/d474_physics.py","configs/p6_s3_d474_v1.yaml",
                 "docs/research/P6_D474_cpu.md"):
        require(git("show",REG+":"+path)==(ROOT/path).read_bytes(),"changed registration")
    doc=shell["archive"]
    r,p=doc["results"],doc["provenance"]
    require(p["git_commit"]==REG and not p["git_dirty"] and p["config"]==cfg and
            p["dataset_version"]==info["namespace"] and p["seed"]==info["master"] and
            p["config_sha256"]==provenance.config_sha256(cfg) and
            p["python_version"]==prev["runtime"]["python"] and p["packages"]==prev["runtime"]["packages"]
            and p["entry_point"]==provenance.entry_point_info(ROOT/"scripts/s3_d474_cpu.py",ROOT),
            "provenance")
    require(r["tag"]==a.TAG and r["ledger"]==a.allowance(cfg) and
            r["grid"]==a.old.sources()[2],"ledger or grid")
    projected=r["projection"]
    settings={"spec.yaml":d.digest(a.old.SPEC.read_bytes()),
              "limits.json":d.digest(d.canonical(dict(runtime=dict(backend=prev["runtime"]["backend"]),
                                                      checks=prev["checks"])))}
    from scripts.s3_d471_package import KERNELS
    modules=(*KERNELS,"__init__","hashing","provenance","results_io","d471_guard","d471_safety","d473")
    names=["src/lenser/"+name+".py" for name in modules]+["scripts/s3_d474_worker.py","LICENSE"]
    require(projected=={**settings,**{f:d.digest(git("show",REG+":"+f)) for f in names}},"projection")
    ack,post=shell["ack"],shell["post"]
    require(ack["sha256"]==ORIGINAL and ack["start"]==r["start"] and
            d.digest(d.canonical(ack)+b"\n"+d.canonical(post)+b"\n")==shell["stdout_sha256"],
            "acknowledgement")
    trace=shell["traceback"]
    require(r["complete"] is False and shell["exit"]==1 and shell["stderr"]==0 and
            r["failure"]=="AstropyUserWarning" and r["reason"].startswith(
                "XDG_CONFIG_HOME is set to "+MARKER+"/logs/private/d474_physical_v1/config,") and
            "no such file or directory" in r["reason"] and trace.endswith(r["failure"]+": "+r["reason"]+"\n")
            and "physics.check_fields(spec)" in trace and "from astropy.cosmology" in trace and
            "warn(err, AstropyUserWarning" in trace and "physics.one(" not in trace,
            "uncorroborated startup diagnosis")
    require(r["physical"]==r["batches"]==[] and r["processes"]==r["startup_ns"]=={}
            and not {"fields","serial_start","manifest","optics_end","serial_end"}.intersection(r)
            and post["timing"] is None,"later stage or time inferred")
    ctl=r["controls"]
    require(set(ctl)=={"noise","count","intensity","ray","optics"} and len(ctl["optics"])==2 and
            all(set(q)=={"axis","corner","outside"} for q in ctl["optics"]),"control coverage")
    err=[x for k,x in ctl.items() if k!="optics"]+[v for q in ctl["optics"] for v in q.values()]
    require(all(math.isfinite(x) and 0<=x<=cfg["controls"]["algebra_tolerance"] for x in err),
            "partial algebra")
    wall=post["finish"]-r["start"]
    require(r["start"]<r["render_start"]<r["writing"]<post["finish"] and
            0<post["utc_elapsed_ns"]<cfg["runtime"]["wall_seconds"]*NS and
            wall<cfg["runtime"]["wall_seconds"]*NS,"clock")
    u=ack["usage"]
    for charge in (u,r["usage_before_write"]):
        a.resources(charge,cfg,r["ledger"])
        require(charge["samples"]==charge["rss_sample"]==charge["parallel_peak"]==charge["serial_peak"]==0
                and charge["parent_peak"]+charge["pre_peak"]==charge["peak_sum"]
                and charge["cpu"]==charge["parent_cpu"]+charge["pre_cpu"],"partial resources")
    b=r["ledger"]
    plan=results_io.read_results(ROOT/"results/p6/s3_d472_review_v1.json")["results"]["plan"]
    design=plan["design"]
    # All calibration negatives costed as full pair-equivalents for planning only.
    roster=design["train"]+design["n"]+design["c"]
    stress=cfg["schedule"]["stress"]*cfg["schedule"]["replay"]
    require(b["units"]==design["fits"]*stress and b["storage"]==plan["images_bytes"]+
            plan["scores_bytes"]+plan["transfer_scratch_allowance"],"roster")
    require(b["max_joint_ns"]*b["units"]<=2*b["room"]*NS<(b["max_joint_ns"]+1)*b["units"],
            "integer threshold")
    return dict(receipts=shell,wall_ns=wall,setup_ns=r["render_start"]-r["start"],
                partial_check_ns=r["writing"]-r["render_start"],receipt_ns=post["finish"]-r["writing"],
                max_algebra_error=max(err),completed_pairs=len(r["physical"]),planned=cfg["controls"]["pair_count"],
                ledger=b,groups=roster,stress=stress,reserve_per_unit_s=b["reserve"]/(roster*stress),
                screen_storage=b["storage"],peak_partial=u["peak_sum"],
                effective_s=None,guard_s=None,projection_s=None,worker_peak=None,
                physical="NO-GO",screen="NO-GO",training=False,approved=False)


def save():
    require(not OUT.exists(),"closed")
    result=check(local())
    cfg,_,_,info=a.read()
    p=provenance.collect(seed=info["master"],config=cfg,dataset_version="D474 private receipt "+ORIGINAL,
                         entry_point=__file__,packages=("numpy","pyyaml"),repo_root=ROOT)
    results_io.write_results(OUT,results=result,provenance=p)


def verified():
    doc=results_io.read_results(OUT)
    v,p=doc["results"],doc["provenance"]
    require(not p["git_dirty"] and p["entry_point"]["clean"] and
            p["config"]==a.read()[0] and p["dataset_version"]=="D474 private receipt "+ORIGINAL,
            "review provenance")
    code=git("show",p["git_commit"]+":scripts/s3_d474_report.py")
    require(p["entry_point"]["sha256"]==d.digest(code) and code==Path(__file__).read_bytes(),
            "review code drift")
    require(d.canonical(v)==d.canonical(check(v["receipts"])),"review mismatch")
    return v


if __name__=="__main__":
    if sys.argv[1:]==["--record"]:
        save()
    elif sys.argv[1:]==["--private"]:
        require(local()==verified()["receipts"],"private mismatch")
        print("Private exception, runtime projection, exit and receipt matched.")
    elif sys.argv[1:]==[]:
        print(verified()["physical"])
    else:
        raise SystemExit("receipt verification only")
