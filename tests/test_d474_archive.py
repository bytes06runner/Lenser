"""Public receipt-only invariants. No access to private files or experiment."""
from copy import deepcopy
from fractions import Fraction
import hashlib
import json

import pytest

from scripts import s3_d474_report as report, s3_d474_tables as tables


def test_record_and_tables(capsys):
    result=report.verified()
    assert result["physical"]==result["screen"]=="NO-GO"
    assert result["training"] is result["approved"] is False
    assert result["effective_s"] is result["worker_peak"] is result["projection_s"] is None
    assert result["guard_s"] is None and result["completed_pairs"]==0
    assert b"/Users/" not in report.OUT.read_bytes()
    for generate,name in ((tables.ledger,"P6_D474"),(tables.evidence,"P6_D474_evidence")):
        generate()
        assert capsys.readouterr().out==(report.ROOT/f"docs/generated/{name}.md").read_text()
    with pytest.raises(ValueError,match="closed"):
        report.save()


def test_independent_clocks():
    data=json.loads(report.OUT.read_bytes())["results"]
    shell=data["receipts"]
    raw=shell["archive"]["results"]
    encode=lambda x: json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()+b"\n"
    assert shell["stdout_sha256"]==hashlib.sha256(encode(shell["ack"])+encode(shell["post"])).hexdigest()
    assert shell["post"]["finish"]-raw["start"]==sum(data[k] for k in
        ("setup_ns","partial_check_ns","receipt_ns"))==data["wall_ns"]
    assert shell["post"]["timing"] is None
    assert shell["exit"]!=0 and not raw["complete"]
    assert not raw["batches"] and not raw["physical"] and not raw["processes"]
    u=shell["ack"]["usage"]
    assert u["peak_sum"]==u["parent_peak"]+u["pre_peak"]
    assert u["samples"]==u["rss_sample"]==0
    left=31200-900
    room=left-7200-3600
    charged=4*(16+128+2*640)
    limit=Fraction(room,charged)
    b=data["ledger"]
    assert b["left"]==left and b["debit"]==900
    assert b["limit_s"]==float(limit) and b["max_joint_ns"]==int(limit*2_000_000_000)
    assert data["reserve_per_unit_s"]==7200/(4*(4096*2+128+640))


@pytest.mark.parametrize("key,value",[
    ("complete",True),("physical",[{}]),("serial_start",0),("processes",{"S":{}}),
    ("failure","unknown"),("reason","other failure"),("projection",{}),
])
def test_refuse_unsupported_account(key,value):
    shell=deepcopy(json.loads(report.OUT.read_bytes())["results"]["receipts"])
    shell["archive"]["results"][key]=value
    with pytest.raises(ValueError):
        report.check(shell)
