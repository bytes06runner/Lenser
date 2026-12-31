"""Independently verify public bytes and reject damage. No launches or draws."""
from copy import deepcopy
import hashlib
import json
import math
import struct

import pytest

from scripts import s3_d473_report as r

WORKER = r.results_io.read_results(r.a.OUT)["results"]
REVIEW = r.results_io.read_results(r.OUT)["results"]


def test_render(capsys):
    r.report()
    assert capsys.readouterr().out==(r.ROOT/"docs/generated/P6_D473.md").read_text()
    with pytest.raises(ValueError, match="closed"):
        r.save()


def test_score_bytes_and_choices():
    serial = {}
    names = [("S",), ("S",), ("S",), ("S",), ("L","R"), ("L","R"), ("L","R"), ("L","R")]
    assignment = [[0],[1],[2],[3],[0,1],[2,3],[1,0],[3,2]]
    for batch,slots,ids in zip(WORKER["batches"],names,assignment,strict=True):
        jobs = batch["jobs"]
        assert max(j["start"] for j in jobs)<min(j["end"] for j in jobs)
        for job,slot,i in zip(jobs,slots,ids,strict=True):
            row = job["trace"]
            assert (job["slot"],job["index"])==(slot,i)
            assert row["image"]==WORKER["manifest"]["images"][i]
            blob = json.dumps(row,sort_keys=True,allow_nan=False)
            if slot=="S":
                serial[i]=blob
            else:
                assert blob==serial[i]
            scores=row["scores"]
            arrays = {k:bytes.fromhex(v) for k,v in scores["fp64le"].items()}
            assert {k:hashlib.sha256(v).hexdigest() for k,v in arrays.items()}==scores["fp"]
            raw = struct.unpack("<560d",arrays["raw"])
            assert all(map(math.isfinite,raw))
            assert arrays["small_fine"]==arrays["raw"][280*8:]
            assert arrays["reference_coarse"]==arrays["raw"][:80*8]
            assert struct.unpack("<280d",arrays["both_fine"])==tuple(map(max,raw[:280],raw[280:]))
            for name in ("small_fine","both_fine"):
                vals=struct.unpack("<280d",arrays[name])
                best,second=sorted(vals,reverse=True)[:2]
                ties=[k for k,v in enumerate(vals) if v==best]
                assert scores["peaks"][name]==dict(top=best,second=second,leaders=ties,positive=best>0,
                      choice=ties[0] if best>0 and len(ties)==1 else None)


def test_independent_timing_and_memory():
    w,s=WORKER,REVIEW["shell"]
    points=[w["serial_end"]]+[z["committed"] for z in w["batches"][4:7]]+[s["post"]["finish"]]
    costs=[b-a for a,b in zip(points,points[1:])]
    costs[0]+=w["serial_start"]-w["start"]
    assert costs==REVIEW["timing"]["batches_ns"]
    assert max(costs)*2848<=20400*10**9
    assert sum(costs)==REVIEW["elapsed_ns"]-REVIEW["serial_ns"]
    u=s["ack"]["usage"]
    assert u["peak_sum"]==u["parent_peak"]+max(u["pre_peak"],WORKER["processes"]["S"]["peak"],
         WORKER["processes"]["L"]["peak"]+WORKER["processes"]["R"]["peak"])
    assert REVIEW["schedule"]=="GO" and REVIEW["screen"]=="NO-GO" and not REVIEW["request"]["authorized"]


@pytest.mark.parametrize("field",["exit","stderr","hash","missing","assignment","raw","peak",
                                  "status","history","pin","clock","peak_sum","cpu","warning","guard"])
def test_reject_corruption(field):
    w,s=deepcopy(WORKER),deepcopy(REVIEW["shell"])
    b=w["batches"][-1]
    row=b["jobs"][0]["trace"]
    if field=="exit":
        s["exit"]=1
    elif field=="stderr":
        s["stderr"]=2
    elif field=="hash":
        s["ack"]["sha256"]="0"*64
    elif field=="missing":
        b["jobs"].pop()
    elif field=="assignment":
        b["jobs"].reverse()
    elif field=="raw":
        row["scores"]["fp64le"]["raw"]="00"*4480
    elif field=="peak":
        row["scores"]["peaks"]["both_fine"]["choice"]=None
    elif field=="status":
        row["attempts"][-1]["success"]=False
    elif field=="history":
        row["attempts"].clear()
    elif field=="pin":
        row["grid"]="0"*64
    elif field=="clock":
        b["provisional_ns"]+=1
    elif field=="peak_sum":
        w["usage_before_write"]["peak_sum"]-=1
    elif field=="cpu":
        w["usage_before_write"]["cpu"]*=.5
    elif field=="warning":
        row["warnings"].append("unexpected warning")
    elif field=="guard":
        row["operators"]+=1
    with pytest.raises((ValueError,IndexError)):
        r.analyze(s,w,*r.a.read())
