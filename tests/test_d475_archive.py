"""Read-only regression checks of the registered cold child and censored physical receipts."""
from copy import deepcopy
from fractions import Fraction
import hashlib
import json
import math

import pytest

from scripts import s3_d475_report as report, s3_d475_tables as tables

ROOT=report.ROOT


def result(name):
    return json.loads((ROOT/f"results/p6/s3_d475_{name}_v1.json").read_bytes())["results"]


def test_missing_directory_and_corrected_children():
    # These were actual fresh interpreters. CI must not launch another fixture or smoke.
    cold=result("start")
    prior=json.loads((ROOT/"results/p6/s3_d474_review_v1.json").read_bytes())["results"]
    error=cold["negative"]["expected_error"]
    assert cold["negative"]["exit"]!=0 and "AstropyUserWarning" in error
    assert error.replace("<absent>","<checkout>/logs/private/d474_physical_v1/config").endswith(
        prior["receipts"]["archive"]["results"]["reason"])
    actual=result("cpu")
    assert cold["complete"] and cold["directories"]==actual["directories"]
    assert set(cold["slots"])==set("SLR") and actual["environment"]["C"]==cold["controller"]
    assert actual["projection"]==cold["projection"]
    for slot,child in cold["slots"].items():
        assert child["exit"]==0 and child["env"]==actual["environment"][slot]
        assert child["env"]==dict(cold["controller"],slot=slot)
        assert child["env"]["config"]=="config/astropy" and child["env"]["cache"]=="cache/astropy"
    pins=json.loads((ROOT/"configs/p6_s3_d475_manifest_v1.json").read_bytes())["dependencies"]
    stamp=json.loads(report.a.START.read_bytes())["provenance"]
    assert stamp["packages"]=={k:v["version"] for k,v in pins.items()}


def test_receipt_arithmetic():
    r=result("cpu")
    v=report.verified()
    h=v["shell"]
    assert h["exit"]!=0 and h["stderr"]==0 and h["post"]["timing"] is None
    assert h["ack"]["sha256"]==hashlib.sha256(report.a.OUT.read_bytes()).hexdigest()
    assert h["post"]["finish"]-r["start"]==sum(v[k+"_ns"] for k in
             ["setup","init","stage","serial","launch","wait","stop"])==v["wall_ns"]
    b=v["ledger"]
    left=30300-900-60-60
    room=left-3600-7200
    limit=Fraction(room,(640*2+128+16)*2*2)
    assert b["left"]==left and b["room"]==room and b["limit_s"]==float(limit)
    assert b["max_joint_ns"]==int(limit*2*10**9)
    assert v["observed_ns"]==r["timeout_ns"]==v["setup_ns"]+v["launch_ns"]+v["wait_ns"]
    assert v["over_ns"]==v["observed_ns"]-b["max_joint_ns"]>0
    assert v["physical_gate"]==v["screen"]=="NO-GO"
    assert v["effective_s"] is v["projection_s"] is v["recovery"] is None
    assert v["parallel_complete"]==0 and r["batches"][-1]["jobs"]==[]
    assert "received" not in r["batches"][-1] and "committed" not in r["batches"][-1]
    usage=h["ack"]["usage"]
    assert usage["peak_sum"]==usage["parent_peak"]+max(usage["pre_peak"],
        r["processes"]["S"]["peak"],sum(r["processes"][s]["peak"] for s in "LR"))
    assert usage["disk"]+b["storage"]<4_000_000_000
    with pytest.raises(ValueError,match="closed"):
        report.save()


def test_physical_flags_and_serial_evidence_only():
    r=result("cpu")
    obs=report.a.read()[2]["physics"]["observation"]
    expected=obs["read_e"]**2+obs["seconds"]*obs["scale_arcsec"]**2*10**(
        0.4*(obs["zp"]-obs["sky_mag_arcsec2"]))
    assert len(r["physical"])==8
    for row in r["physical"]:
        assert all(row["checks"].values()) and not row["violations"]
        assert math.isclose(row["background_variance_e2"],expected,rel_tol=1e-12)
        assert max(row["deflection_relative"])<=1e-4 and abs(row["unit_flux"]-1)<=1e-10
        assert max(row["clean_relative"])<=.01 and row["change_relative"]<=.10
    assert len(r["batches"][:-1])==16
    for batch in r["batches"][:-1]:
        j,=batch["jobs"]
        t=j["trace"]
        assert j["slot"]=="S" and t["replay"]["identical_winners"] and t["replay"]["within_tolerance"]
        assert not t["warnings"] and all(m["success"] for m in t["attempts"])
        assert set(t["scores"])=={"fp","peak_digest"} and "materialized" not in t
    for path in (report.OUT,report.a.START,report.a.OUT):
        assert b"/Users/" not in path.read_bytes()


@pytest.mark.parametrize("key",["exit","stderr","sha","clock","digest","commitment"])
def test_invalid_receipt_is_rejected(key):
    h=deepcopy(result("review")["shell"])
    if key=="exit":
        h["exit"]=0
    elif key=="stderr":
        h["stderr"]=1
    elif key=="sha":
        h["ack"]["sha256"]="changed"
    elif key=="clock":
        h["post"]["finish"]-=1
    elif key=="digest":
        h["stdout_sha256"]="changed"
    else:
        h["serial_commitments"].pop()
    with pytest.raises(ValueError):
        report.check(h)


def test_tables_reproduce(capsys):
    for fn,name in [(tables.ledger,"P6_D475"),(tables.evidence,"P6_D475_evidence")]:
        fn()
        assert capsys.readouterr().out==(ROOT/f"docs/generated/{name}.md").read_text()


def test_manuscript_uses_secondary_evidence_as_such():
    from scripts import s3_d475_index
    q=s3_d475_index.verified()
    table=(ROOT/"docs/generated/P6_D475_evidence.md").read_text()
    assert q["secondary_only"]
    c=json.loads((ROOT/"results/p5/confirmatory_v1.json").read_bytes())["results"]
    for t in c["confirmatory"]["tests"]:
        if t["hypothesis"]=="P-3":
            assert t["n_rows"]==q["p3_used"]
            assert t["n_missing_information"]==q["p3_outside"]+q["p3_nonfinite"]
    assert next(line for line in table.splitlines() if line.startswith("|M1|")).split("|")[3]=="N/A"
    for unit,counts in q["refusals_from_posthoc_audit"].items():
        assert f"|{unit}|{counts['refused']:,} / {counts['total']:,}|" in table
    outline=(ROOT/"docs/research/P6_D475_outline.md").read_text()
    abstract=outline.split("## Abstract")[1].split("## ")[0]
    assert all(f"[A{k}]" in outline and f"## A{k} " in table for k in range(1,9))
    assert "[A4]" not in abstract and "[A8]" not in abstract
    assert "github.com" not in outline.lower() and "/Users/" not in outline
