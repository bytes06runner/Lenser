"""Frozen D-474 policy. Only the trusted supervisor and offline verifier use this module."""
import json
from pathlib import Path

import yaml
import numpy as np

from scripts import s3_d473_account as old, s3_d474_lineage as lineage
from scripts.s3_d473_account import d, hashing, results_io, ROOT, NS, require, within, resources, check_batch

TAG = "d474-physical-cpu-v1"
PRIVATE = ROOT/"logs/private/d474_physical_v1"
OUT = ROOT/"results/p6/s3_d474_cpu_v1.json"
POLICY = ROOT/"configs/p6_s3_d474_v1.yaml"
N = 16
SERIAL = [(i,) for i in range(N)]
FORWARD = [(i,i+1) for i in range(0,N,2)]
PARALLEL = FORWARD + [(b,a) for a,b in FORWARD]


def read():
    cfg = yaml.safe_load(POLICY.read_bytes())
    inherited,prev,spec = old.read()
    rt = cfg["runtime"]
    require(cfg["registration"]==TAG and cfg["parent"]==lineage.BASE and
            cfg["scope"]=="excluded_physical_pairs_only" and cfg["inputs"]==[] and
            cfg["training"] is cfg["science"] is cfg["schedule"]["full_screen_authorized"] is False
            and cfg["holdout"]=="sealed" and cfg["gpu"]==0, "authorization")
    for k in ("workers","threads","receipt_reserve_seconds","peak_bytes","disk_bytes",
              "sample_interval_seconds","retries"):
        require(rt[k]==inherited["runtime"][k],"resource drift")
    require(rt["wall_seconds"]==900 and rt["cpu_seconds"]==2*rt["wall_seconds"],"duration")
    for f,h in cfg["pins"].items():
        require(hashing.file_sha256(ROOT/f)==h,"pin drift "+f)
    info=json.loads(lineage.FILE.read_bytes())
    require(info["master"]==prev["future"]["master"] and
            info["namespace"]==prev["future"]["namespace"] and
            N==2*cfg["controls"]["pair_count"]==2*spec["sources"]["fixture_groups"] and
            cfg["controls"]["authorized_role"]=="fixture" and
            cfg["controls"]["release_recovery"] is False,"roles")
    return cfg,prev,spec,info


def exclusions(info,prev):
    scope,keys=lineage.plan()
    require(all(info[key]==value for key,value in json.loads(d.canonical(scope)).items())
            and lineage.notices(prev["runtime"])==info["dependencies"],"lineage drift")
    records=lineage.EXCLUDED.read_bytes()
    prior=set(records.decode().splitlines())
    require(d.digest(records)==info["history_sha256"] and len(prior)==info["history_count"]
            and prior.isdisjoint(keys),"prior use")
    raw,typed,grid=old.sources()
    require((raw|typed)<=prior,"exclusion set")
    return prior|keys,grid


def allowance(cfg):
    prior=results_io.read_results(ROOT/"results/p6/s3_d473_review_v1.json")["results"]
    base,plan,rule=prior["ledger"],prior["request"],cfg["schedule"]
    debit=cfg["runtime"]["wall_seconds"]
    left=base["left"]-debit
    room=left-base["reserve"]-base["learning"]
    units=rule["protected_count"]*rule["stress"]*rule["replay"]
    ceiling=room*2*NS//units
    require(debit==plan["reserve"] and left==plan["remaining"] and
            room==plan["room"] and units==base["units"] and
            rule["replay"]==rule["stress"]==2 and
            base["reserve"]==rule["reserve_seconds"] and base["learning"]==rule["learning_seconds"]
            and ceiling==plan["max_joint_ns"]==rule["max_joint_ns"] and
            room/units==plan["limit_s"]==rule["per_exposure_s"] and
            prior["timing"]["fits_budget"] and prior["screen"]=="NO-GO","budget")
    return dict(debit=debit,left=left,room=room,units=units,limit_s=room/units,
                previous_ns=prior["timing"]["worst_ns"],max_joint_ns=ceiling,
                **{k:base[k] for k in ("storage","reserve","learning","gpu")})


def check_pair(blobs,audit,index,info,n,used,c):
    require(audit["role"]=="fixture" and audit["block"]==index and
            audit["streams"]==info["fixture_keys"][index] and audit["passed"] is True
            and not audit["violations"] and all(audit["checks"].values()),"physical controls")
    check_thresholds(audit,c)
    group=info["groups"][index]
    require(group["block"]==index and group["id"]==d.digest(
        ("fixture|"+audit["streams"]["lens"]+"|"+audit["streams"]["morphology"]).encode()),
        "group identity")
    require(group["id"] not in used,"group reuse")
    used.add(group["id"])
    check_ids(blobs,audit,n,used)


def check_thresholds(audit,c):
    expected={"centred_4x","centred_8x","pixel_area_4x","pixel_area_8x","zero_mass_4x",
              "zero_mass_8x","unit_flux","deflection","noise_moments","finite_images",
              "resolved","clean_4x","change_4x"}
    require(audit["passed"] is True and not audit["violations"] and
            audit["checks"]==dict.fromkeys(expected,True),"incomplete physical flags")
    require(abs(audit["unit_flux"]-1)<=c["flux"] and len(audit["deflection_relative"])==3 and
            max(audit["deflection_relative"])<=c["deflection"] and len(audit["clean_relative"])==2
            and max(audit["clean_relative"])<=c["clean"] and audit["change_relative"]<=c["change"],
            "physical thresholds")


def check_ids(blobs,audit,n,used):
    shaped=[hashing.array_sha256(np.frombuffer(b,"<f8").reshape(n,n)) for b in blobs]
    ids=[audit["lens_sha256"],audit["source_sha256"],*audit["clean_sha256"],*shaped,
         *map(d.digest,blobs)]
    require(len(blobs)==2 and audit["image_sha256"]==shaped and
            len(ids)==len(set(ids))==8 and used.isdisjoint(ids),"image or ancestry collision")
    hashing.assert_disjoint({"excluded":used,"fixture":ids})
    used.update(ids)


def anonymous(blobs,n):
    images=dict(enumerate(sorted(blobs,key=d.digest)))
    ids=[d.digest(v) for v in images.values()]
    shaped=[hashing.array_sha256(np.frombuffer(v,"<f8").reshape(n,n)) for v in images.values()]
    require(len(set(ids+shaped))==2*N==2*len(images),"anonymous roster")
    return images,dict(images=ids,shaped=shaped)


def timing(ledger,run,finish):
    edges=[b["committed"] for b in run["batches"][N:]]
    setup=run["render_start"]-run["start"]
    generation=run["serial_start"]-run["render_start"]
    serial=run["serial_end"]-run["serial_start"]
    require(len(edges)==N and 0<setup and 0<generation and 0<serial and
            run["serial_end"]<edges[0] and edges[-1]<finish,"timestamps")
    spans=[edges[0]-run["serial_end"]+setup]+[b-a for a,b in zip(edges,edges[1:])]
    spans[-1]+=finish-edges[-1]
    require(min(spans)>0 and sum(spans)+serial+generation==finish-run["start"],"unpriced interval")
    worst=max(max(spans),ledger["previous_ns"])
    guard=worst*ledger["units"]/(2*NS)
    return dict(batches_ns=spans,setup_ns=setup,physical_ns=generation,serial_ns=serial,
                finalize_ns=finish-edges[-1],worst_ns=worst,effective_s=worst/(2*NS),
                guard_s=guard,projected_s=guard+ledger["reserve"]+ledger["learning"],
                headroom_s=ledger["room"]-guard,fits_budget=within(ledger,worst))


def verify(run,cfg,prev,spec):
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


def independent(trace,spec,lim):
    """Controller-side scalar replay from the private moment receipt only."""
    import math
    import struct
    record=trace["materialized"]
    require(d.digest(d.canonical(record))==trace["terms"] and
            record["digest"]==trace["attempts"][-2]["vector_sha256"] and
            record["continued"]==trace["attempts"][-1]["vector_sha256"],"moment commitment")
    b=spec["baseline"]
    coarse=b["angles"]*len(b["radii_arcsec"])
    k=b["subdivision"]
    n=b["angles"]*k*((len(b["radii_arcsec"])-1)*k+1)
    center=record["terms"]["center"]
    energy=record["terms"]["robust"]
    ref=[x/math.sqrt(y) for x,y in zip(center,energy,strict=True)]
    require(len(ref)==2*n,"plane size")
    banks={"raw":ref,"small_fine":ref[n:],"reference_coarse":ref[:coarse],
           "both_fine":[max(ref[j],ref[n+j]) for j in range(n)]}
    for key,v in banks.items():
        actual=struct.unpack("<%dd"%len(v),bytes.fromhex(trace["scores"]["fp64le"][key]))
        require(all(math.isclose(x,y,abs_tol=lim["atol"]+lim["rtol"]*abs(y),rel_tol=0)
                    for x,y in zip(actual,v,strict=True)),"reference score")
        if key in b["banks"]:
            top=max(v)
            leaders=[i for i,x in enumerate(v) if x==top]
            p=trace["scores"]["peaks"][key]
            require(p["leaders"]==leaders and p["positive"]==(top>0)
                    and p["choice"]==(leaders[0] if top>0 and len(leaders)==1 else None),
                    "reference decision")
