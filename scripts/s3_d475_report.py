"""Read the D-475 records only. No rendering, detector invocation or truth path."""
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lenser import provenance, results_io
from scripts import s3_d475_account as a, s3_d475_projection as projection
from scripts.s3_d475_account import require,d,NS

REG="9001a571105b23545e762c34a7a8de39faebe882"
RECEIPT="1f97985a4e657aa8cc30b86a464c347b2afff170"
OUT=ROOT/"results/p6/s3_d475_review_v1.json"


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def archive():
    cfg,prev,spec,info=a.read()
    require(git("rev-parse","refs/tags/"+a.TAG+"^{commit}").decode().strip()==REG and
            git("rev-parse",REG+"^").decode().strip()==cfg["parent"] and
            git("rev-parse",RECEIPT+"^").decode().strip()==REG,"ancestry")
    for p in [a.OUT,a.START,a.POLICY,a.lineage.FILE,a.lineage.SPLIT,a.COLD]:
        require(p.read_bytes()==git("show",RECEIPT+":"+str(p.relative_to(ROOT))),"archive drift")
    code=["scripts/s3_d475_"+m+".py" for m in ("lineage","cpu","account","env","worker","start","projection")]
    code+=["src/lenser/d474_physics.py","src/lenser/d471_render.py","scripts/s3_d474_account.py",
           "scripts/s3_d473_account.py","docs/research/P6_D475_cpu.md"]
    require(not git("diff","--name-only",REG,"--",*code),"registration changed")
    doc=results_io.read_results(a.OUT)
    r,p=doc["results"],doc["provenance"]
    cold=results_io.read_results(a.START)["provenance"]
    require(git("rev-parse","refs/tags/d475-startup-v1^{commit}").decode().strip()==
            cold["git_commit"]==git("rev-parse",cfg["parent"]+"^").decode().strip() and
            cold["packages"]=={k:v["version"] for k,v in info["dependencies"].items()},
            "cold environment")
    require(p["git_commit"]==REG and not p["git_dirty"] and p["config"]==cfg
            and p["config_sha256"]==provenance.config_sha256(cfg) and p["seed"]==info["master"]
            and p["dataset_version"]==info["namespace"] and p["packages"]==prev["runtime"]["packages"]
            and p["python_version"]==prev["runtime"]["python"] and r["tag"]==a.TAG
            and p["entry_point"]["sha256"]==d.digest((ROOT/"scripts/s3_d475_cpu.py").read_bytes()),
            "runtime provenance")
    require(r["projection"]=={k:d.digest(v) for k,v in
            projection.contents(prev,info["dependencies"]).items()},"projection")
    a.verify_environment(r)
    return r,cfg,prev,spec,info


def local():
    """Validate original serial records against the public digests. Never open a crop."""
    r,cfg,prev,spec,info=archive()
    root=a.PRIVATE
    require((root/"consumed").read_text()==REG and a.preliminary()==r["preliminary"],"receipt")
    require(all(d.digest((root/"projection"/f).read_bytes())==h for f,h in r["projection"].items()),
            "worker tree")
    for slot in "SLR":
        folder=root/slot
        require(json.loads((folder/"environment.json").read_bytes())==r["environment"][slot]
                and (folder/"ready").read_bytes()==b"ready" and
                all((folder/k).stat().st_size==0 for k in ("stderr","stdout")) and
                not (folder/"rejected").exists(),"worker diagnostics")
    require(not list(root.glob("LR*.checkpoint")) and
            all(not list((root/k).glob("*.out")) for k in "LR"),"unexpected parallel output")
    refs={}
    hashes=[]
    for i in range(a.N):
        blob=(root/f"S{i}.checkpoint").read_bytes()
        b=json.loads(blob)
        j=b["jobs"][0]
        require(blob==d.canonical(b) and d.canonical({k:v for k,v in j.items() if k!="index"})==
                (root/"S"/f"{i}.out").read_bytes(),"wire")
        a.check_batch(b,[("S",i)],refs,r["manifest"],spec,prev["checks"],r["grid"])
        t=j["trace"]
        a.independent(t,spec,prev["checks"])
        t.pop("materialized")
        t["scores"]=dict(fp=t["scores"]["fp"],peak_digest=d.digest(d.canonical(t["scores"]["peaks"])))
        pub=r["batches"][i]
        require(d.canonical(dict(b,committed=pub["committed"]))==d.canonical(pub),"redaction mismatch")
        hashes.append(d.digest(blob))
    trace=(root/"failure.txt").read_bytes()
    require(trace.decode().rstrip().endswith(r["failure"]+": "+r["reason"]),"termination")
    raw=(root.parent/"d475_stdout.txt").read_bytes()
    ack,post=map(json.loads,raw.splitlines())
    return dict(ack=ack,post=post,exit=int((root.parent/"d475_exit.txt").read_text()),
                stderr=(root.parent/"d475_stderr.txt").stat().st_size,stdout_sha256=d.digest(raw),
                traceback_sha256=d.digest(trace),serial_commitments=hashes)


def check(h):
    r,cfg,prev,spec,info=archive()
    ack,post=h["ack"],h["post"]
    require(ack["sha256"]==a.hashing.file_sha256(a.OUT) and ack["start"]==r["start"] and
            d.digest(d.canonical(ack)+b"\n"+d.canonical(post)+b"\n")==h["stdout_sha256"]
            and h["exit"]==1 and h["stderr"]==0 and not r["complete"] and post["timing"] is None
            and r["failure"]=="TimeoutError" and r["reason"]=="running protected batch cost"
            and not r.get("rejects"),"exit")
    b=r["ledger"]
    cap=b["max_joint_ns"]
    require(b==a.allowance(cfg) and a.within(b,cap) and not a.within(b,cap+1) and
            r["timeout_ns"]>cap,"ceiling")
    ctrl=r["controls"]
    require(set(ctrl)=={"noise","ray","count","intensity","optics"} and len(ctrl["optics"])==2
            and all(set(row)=={"axis","corner","outside"} for row in ctrl["optics"]),"algebra")
    errors=[v for k,v in ctrl.items() if k!="optics"]+[v for q in ctrl["optics"] for v in q.values()]
    require(all(0<=v<=cfg["controls"]["algebra_tolerance"] for v in errors),"controls")
    rows=r["physical"]
    require(len({row["commitment"] for row in rows})==len(rows)==cfg["controls"]["pair_count"],
            "pair commitments")
    for row in rows:
        a.check_thresholds(row,cfg["controls"])
        require(0<sum(row["render_ns"].values())<=row["generate_ns"]<=row["total_ns"]
                and row["background_variance_e2"]>0,"render time or noise")
    ids=r["manifest"]
    require(ids["images"]==sorted(ids["images"]) and len(ids["images"])==len(ids["shaped"])==a.N
            and len(set(ids["images"]+ids["shaped"]))==2*a.N and
            r["grid"]==r["fields"]["grid"]==a.old.sources()[2],"identity")
    procs=r["processes"]
    require(set(procs)==set("SLR") and len(set(p["pid"] for p in procs.values()))==3 and
            all(p["exit"]==(0 if k=="S" else -9) and p["stdout"]==p["stderr"]==0 and
                min(p["peak"],p["cpu"])>0 for k,p in procs.items()) and procs["S"]["single"]
            and procs["S"]["tasks"]==a.N,"worker exit")
    serial=r["batches"][:-1]
    require(len(serial)==len(set(h["serial_commitments"]))==a.N,"serial records")
    cursor=r["serial_start"]
    calls=[]
    attempts=0
    replay=[]
    warnings=0
    for i,item in enumerate(serial):
        j,=item["jobs"]
        t=j["trace"]
        require(item["pids"]=={"S":procs["S"]["pid"]} and j["slot"]=="S" and
                j["pid"]==procs["S"]["pid"] and j["index"]==i and
                t["image"]==ids["images"][i] and t["grid"]==r["grid"] and
                t["fields"]==r["fields"]["fields"] and t["operators"]==1 and
                t["retained"]==d.history(t["attempts"],spec["baseline"]["solver"]["components"])
                and set(t["scores"])=={"fp","peak_digest"} and
                set(t["scores"]["fp"])=={"raw","small_fine","reference_coarse","both_fine"}
                and "materialized" not in t and all(w.endswith(" encountered in matmul") for w in t["warnings"]),
                "serial identity")
        require(cursor<=item["staging"]<=item["dispatch"]<=j["received"]<=j["start"]<j["end"]
                <=item["received"]<=item["committed"]<r["serial_end"],"time order")
        cursor=item["committed"]
        calls.append(j["end"]-j["start"])
        require(t["replay"]["within_tolerance"] and t["replay"]["identical_winners"]
                and 0<=t["replay"]["max_abs_error"]<math.inf,"serial replay")
        replay.append(t["replay"]["max_abs_error"])
        attempts+=len(t["attempts"])
        warnings+=len(t["warnings"])
    first=r["batches"][-1]
    require(first["pids"]=={k:procs[k]["pid"] for k in "LR"} and first["jobs"]==[]
            and "committed" not in first and "received" not in first,"partial batch")
    setup=r["render_start"]-r["start"]
    init=r["optics_end"]-r["render_start"]
    staging=r["serial_start"]-r["optics_end"]
    validation=r["serial_end"]-r["serial_start"]
    launch=first["dispatch"]-r["serial_end"]
    wait=r["timeout_ns"]-setup-launch
    stop=post["finish"]-r["serial_end"]-launch-wait
    wall=post["finish"]-r["start"]
    require(0<r["startup_ns"]["LR"]<=first["staging"]-r["serial_end"]<=launch and
            r["serial_end"]+launch+wait<=r["writing"]<post["finish"] and
            0<sum(v["total_ns"] for v in rows)<=staging and
            min(setup,init,staging,validation,launch,wait,stop)>0 and
            setup+init+staging+validation+launch+wait+stop==wall and
            0<post["utc_elapsed_ns"]<cfg["runtime"]["wall_seconds"]*NS and
            wall<cfg["runtime"]["wall_seconds"]*NS,"clock")
    for usage in (ack["usage"],r["usage_before_write"]):
        a.resources(usage,cfg,b)
        require(usage["samples"]>0 and usage["serial_peak"]==procs["S"]["peak"] and
                usage["parallel_peak"]==sum(procs[k]["peak"] for k in "LR") and
                usage["peak_sum"]==usage["parent_peak"]+max(usage[k] for k in
                    ("serial_peak","parallel_peak","pre_peak")) and
                math.isclose(usage["cpu"],usage["pre_cpu"]+usage["parent_cpu"]+
                             sum(p["cpu"] for p in procs.values()),rel_tol=1e-14),"charge")
    return dict(shell=h,ledger=b,wall_ns=wall,setup_ns=setup,init_ns=init,stage_ns=staging,
                serial_ns=validation,launch_ns=launch,wait_ns=wait,stop_ns=stop,
                observed_ns=r["timeout_ns"],over_ns=r["timeout_ns"]-cap,
                offline_ns=sum(x["elapsed_ns"] for x in r["preliminary"]["offline"].values()),
                algebra_max=max(errors),completed_pairs=len(rows),serial_jobs=len(calls),
                serial_call_ns=calls,attempts=attempts,warnings=warnings,replay_max=max(replay),
                parallel_complete=sum("committed" in x for x in r["batches"][a.N:]),
                max_deflection=max(max(q["deflection_relative"]) for q in rows),
                max_flux=max(abs(q["unit_flux"]-1) for q in rows),
                max_clean=max(max(q["clean_relative"]) for q in rows),
                max_change=max(q["change_relative"] for q in rows),
                effective_s=None,projection_s=None,recovery=None,screen="NO-GO",physical_gate="NO-GO")


def save():
    require(not OUT.exists(),"closed")
    result=check(local())
    cfg,_,_,info=a.read()
    stamp=provenance.collect(seed=info["master"],config=cfg,dataset_version=hashing_receipt(),
                             entry_point=__file__,packages=("numpy","pyyaml"),repo_root=ROOT)
    results_io.write_results(OUT,results=result,provenance=stamp)


def hashing_receipt():
    return "D475 receipts "+a.hashing.file_sha256(a.OUT)


def verified():
    rec=results_io.read_results(OUT)
    v,p=rec["results"],rec["provenance"]
    require(not p["git_dirty"] and p["config"]==a.read()[0] and
            p["dataset_version"]==hashing_receipt() and
            p["entry_point"]["sha256"]==d.digest(Path(__file__).read_bytes()) and
            git("show",p["git_commit"]+":scripts/s3_d475_report.py")==Path(__file__).read_bytes()
            and d.canonical(v)==d.canonical(check(v["shell"])),"review mismatch")
    return v


if __name__=="__main__":
    if sys.argv[1:]==["--record"]:
        save()
    elif sys.argv[1:]==["--private"]:
        require(local()==verified()["shell"],"private mismatch")
        print("Serial checkpoints, moment reductions and diagnostic receipts agree.")
    elif sys.argv[1:]==[]:
        print(verified()["physical_gate"])
    else:
        raise SystemExit("receipt verification only")
