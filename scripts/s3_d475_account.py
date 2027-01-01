"""D-475. Charge both preliminary reservations and retain all inherited gates."""
from pathlib import Path
import json

import yaml
from scripts import s3_d474_account as fixed, s3_d475_lineage as lineage
from scripts.s3_d474_account import (
    ROOT, NS, d, hashing, results_io, require, old, check_pair, check_thresholds,
    anonymous, timing, resources, within, check_batch, independent, N, SERIAL, PARALLEL,
)

TAG="d475-physical-v1"
PRIVATE=ROOT/"logs/private/d475_physical_v1"
OUT=ROOT/"results/p6/s3_d475_cpu_v1.json"
POLICY=ROOT/"configs/p6_s3_d475_v1.yaml"
START=ROOT/"results/p6/s3_d475_start_v1.json"
COLD=ROOT/"configs/p6_s3_d475_start_v1.yaml"


def read():
    cfg=yaml.safe_load(POLICY.read_bytes())
    prior,prev,spec,legacy=fixed.read()
    require(cfg["registration"]==TAG and cfg["parent"]==lineage.BASE,"registration")
    for key in prior.keys()-{"registration","parent","schedule","pins"}:
        require(cfg[key]==prior[key],"modified "+key)
    for key in prior["schedule"].keys()-{"per_exposure_s","max_joint_ns"}:
        require(cfg["schedule"][key]==prior["schedule"][key],"schedule drift")
    require(prior["pins"].items()<=cfg["pins"].items(),"missing pin")
    for f,h in cfg["pins"].items():
        require(hashing.file_sha256(ROOT/f)==h,"pin drift "+f)
    info=json.loads(lineage.FILE.read_bytes())
    require(info["dependencies"]==legacy["dependencies"] and info["edges"]==legacy["edges"]
            and info["entry"]["role"]=="sanity" and info["master"]!=legacy["master"]
            and info["namespace"]!=legacy["namespace"],"lineage")
    return cfg,prev,spec,info


def smoke():
    doc=results_io.read_results(START)
    r,p=doc["results"],doc["provenance"]
    cfg=yaml.safe_load(COLD.read_bytes())
    require(p["config"]==cfg and not p["git_dirty"] and r["complete"] and
            r["limits"]==cfg["limits"] and r["directories"]==36 and
            r["negative"]["exit"]==1 and "AstropyUserWarning: XDG_CONFIG_HOME" in
            r["negative"]["expected_error"] and r["controller"]["verified"] and
            set(r["slots"])==set("SLR") and all(v["exit"]==0 and
                v["env"]==dict(r["controller"],slot=k) for k,v in r["slots"].items()),
            "startup regression")
    return r


def validate_preliminary(r,ack,offline):
    limits=r["limits"]
    require(ack["receipt"]==hashing.file_sha256(START) and
            0<r["elapsed_ns"]<=ack["elapsed_ns"]<limits["startup_wall"]*NS
            and max(r["disk"]+START.stat().st_size,r["peak"])<limits["bytes"],"smoke budget")
    require({"layout","inventory","manifest","pretest","recheck"}<=offline.keys()
            and all(v["name"]==k and v["elapsed_ns"]>0 for k,v in offline.items())
            and sum(v["elapsed_ns"] for v in offline.values())<limits["earlier_offline_checks"]*NS,
            "pre-registration time")
    # The first metadata pass required a private path in Git. The committed
    # review contains its redacted receipt. Bind this failed pass by digest.
    require({k for k,v in offline.items() if v["exit"]!=0}=={"inventory"}
            and d.digest(d.canonical(offline["inventory"]))==INVENTORY_FAILURE,
            "unexpected offline failure")
    return dict(startup=ack,offline=offline)


def preliminary():
    prefix=PRIVATE.parent
    r=smoke()
    require(int((prefix/"d475_start_exit.txt").read_text())==0 and
            (prefix/"d475_start_stderr.txt").stat().st_size==0 and
            hashing.file_sha256(prefix/"d475_start_v1/negative.log")==r["negative"]["trace_sha256"],
            "startup exit")
    offline={p.stem:json.loads(p.read_bytes()) for p in (prefix/"d475_offline").glob("*.json")}
    return validate_preliminary(r,json.loads((prefix/"d475_start_stdout.txt").read_bytes()),offline)


def allowance(cfg):
    base=results_io.read_results(ROOT/"results/p6/s3_d474_review_v1.json")["results"]["ledger"]
    limits=smoke()["limits"]
    debit=cfg["runtime"]["wall_seconds"]
    prelim=limits["earlier_offline_checks"]+limits["startup_wall"]
    left=base["left"]-prelim-debit
    room=left-base["learning"]-base["reserve"]
    rule=cfg["schedule"]
    units=rule["protected_count"]*rule["stress"]*rule["replay"]
    ceiling=2*room*NS//units
    require(base==fixed.allowance(yaml.safe_load(fixed.POLICY.read_bytes())) and
            debit==limits["physical_conditional_wall"]==900 and
            base["learning"]==rule["learning_seconds"] and base["reserve"]==rule["reserve_seconds"]
            and units==base["units"] and ceiling==rule["max_joint_ns"]>=base["previous_ns"]
            and room/units==rule["per_exposure_s"],"ledger")
    return dict(base,debit=debit,earlier=limits["earlier_offline_checks"],startup=limits["startup_wall"],
                left=left,room=room,max_joint_ns=ceiling,limit_s=room/units)


def exclusions(info,prev):
    scope,keys=lineage.plan()
    require(all(info[k]==v for k,v in scope.items())
            and lineage.notices(prev["runtime"])==info["dependencies"],"lineage drift")
    records=lineage.EXCLUDED.read_bytes()
    prior=set(records.decode().splitlines())
    raw,typed,grid=old.sources()
    require(d.digest(records)==info["history_sha256"] and len(prior)==info["history_count"]
            and prior.isdisjoint(keys|{g["id"] for g in scope["groups"]}) and
            (raw|typed)<=prior,"exclusions")
    return prior|keys,grid


def verify_environment(run):
    r=smoke()
    require(run["environment"]=={s:dict(r["controller"],slot=s) for s in "CSLR"}
            and run["projection"]==r["projection"] and run["directories"]==r["directories"],
            "environment drift")
    validate_preliminary(r,**dict(ack=run["preliminary"]["startup"],offline=run["preliminary"]["offline"]))


INVENTORY_FAILURE="e45e15ace7925e016bf549b15c574b78acc0ce5f121fd1a5924a70f0e1c92038"


def verify(run,cfg,prev,spec):
    verify_environment(run)
    require(run["complete"] and not run.get("failure") and len(run["physical"])==N//2
            and run["ledger"]==allowance(cfg),"incomplete")
    for row in run["physical"]:
        check_thresholds(row,cfg["controls"])
    meta,grid,roster=run["manifest"],run["grid"],run["processes"]
    require(meta["images"]==sorted(meta["images"]) and len(meta["images"])==len(meta["shaped"])==N
            and len(set(meta["images"]+meta["shaped"]))==2*N and grid==run["fields"]["grid"],
            "manifest")
    require(set(roster)==set("SLR") and len(set(p["pid"] for p in roster.values()))==3,"workers")
    for p in roster.values():
        require(p["exit"]==p["stderr"]==p["stdout"]==0 and p["peak"]>0 and
                p["cpu"]>0 and p["single"] is True and p["tasks"]==N,"process")
    refs={}
    batches=run["batches"]
    require(len(batches)==2*N,"batch count")
    for i,(b,schedule) in enumerate(zip(batches,SERIAL+PARALLEL,strict=True)):
        slots="S" if i<N else "LR"
        require(b["pids"]=={s:roster[s]["pid"] for s in slots} and
                b["committed"]>=b["received"]>=b["dispatch"]>=b["staging"]>=
                (batches[i-1]["committed"] if i else run["serial_start"]),"batch order")
        check_batch(b,list(zip(slots,schedule,strict=True)),refs,meta,spec,prev["checks"],grid)
    require(len(refs)==N and batches[N-1]["committed"]<run["serial_end"]<=batches[N]["staging"],
            "serial interval")
