"""Verify saved D-472 evidence without invoking any fixed or scientific workload."""
import json

import pytest
import yaml

from scripts import s3_d472_report as report


def records():
    worker,wall,analysis = [json.loads(p.read_bytes())["results"] for p in
                            (report.CPU,report.WALL,report.OUT)]
    cfg = yaml.safe_load(report.PLAN.read_bytes())
    spec = yaml.safe_load((report.ROOT/"configs/p6_s3_d471_proposal_v1.yaml").read_text())
    return worker,wall,analysis,cfg,spec


def test_report_reproduction(capsys):
    report.report()
    assert capsys.readouterr().out==(report.ROOT/"docs/generated/P6_D472.md").read_text()
    with pytest.raises(ValueError,match="closed"):
        report.save()


@pytest.mark.parametrize("key",["exit","receipt","timeout","worker_code","wall_hash"])
def test_reject_broken_clock_chain(key):
    raw,w,a,cfg,_ = records()
    ack = a["ack"]
    if key=="exit":
        ack["exit"]=1
    elif key=="receipt":
        w["receipt"]="changed"
    elif key=="timeout":
        ack["post"]["wall_with_receipts"]=cfg["runtime"]["hard_seconds"]
    elif key=="worker_code":
        raw["returncode"]=1
    else:
        ack["post"]["receipt"]="changed"
    with pytest.raises(ValueError,match="clock"):
        report.clocks(ack,w,raw,cfg)


@pytest.mark.parametrize("key",["paired","rank","swap","grid","fit","guard","residual","blind"])
def test_reject_broken_evidence(key):
    raw,_,_,cfg,spec = records()
    data = raw["worker"]
    for run in data["cycles"]:
        fit = run["fit"]
        if key=="paired":
            fit["arms"]["paired"]["separation"]=cfg["checks"]["separation"]
        elif key=="rank":
            fit["qr_raw"]=0.
        elif key=="swap":
            data["identities"]["swaps"]["different_swap"]=data["identities"]["swaps"]["different"]
        elif key=="grid":
            fit["geometry"][0][2]+=1
        elif key=="fit":
            data["protected"][0]["attempts"][-1]["success"]=False
        elif key=="guard":
            data["protected"][-1]["both_fine"]="changed"
        elif key=="residual":
            fit["arms"]["disk"]["qr_residual"]=cfg["checks"]["residual"]
        elif key=="blind":
            run["predictions"]["scores"].clear()
    with pytest.raises(ValueError):
        report.verify(data,cfg,spec)


def test_cost_from_clocks():
    raw,_,a,cfg,spec = records()
    b = a["plan"]
    w = raw["worker"]
    learn = max(sum(z[k] for k in ("moments_s","qr_s","checks_s")) for z in w["cycles"])
    score = max(z["predict_s"] for z in w["cycles"])
    guard = max(z["seconds"] for z in w["protected"])
    roster = spec["sources"]
    exposures = roster["calibration_groups"]+2*(roster["evaluation_groups"]+roster["fixture_groups"])
    factor = cfg["cost"]["scale_factor"]*cfg["cost"]["scoring_passes"]
    bill = (learn*roster["training_blocks"]/cfg["panel"]["blocks"]+
            score*exposures/cfg["panel"]["blind"]+guard*exposures)*factor
    assert bill+cfg["cost"]["non_learning_cpu_s"]==pytest.approx(b["estimated_s"])
    assert b["learning_s"]<b["learning_ceiling"]
    assert b["guard_s"]+b["reserve"]>b["remaining"]
    assert b["failures"]==["CPU envelope"] and a["decision"]=="NO-GO"
    prop=a["proposal"]
    assert not prop["approved"]
    assert prop["guard_room_s"]+b["reserve"]+b["learning_ceiling"]+prop["reservation_s"]==b["remaining"]
    assert prop["seconds_per_image"]*factor*exposures==pytest.approx(prop["guard_room_s"])
    assert prop["required_speedup"]*prop["seconds_per_image"]==pytest.approx(guard)
