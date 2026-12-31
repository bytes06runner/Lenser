"""Test the receipt checks without constructing operands or contacting the service."""
from copy import deepcopy

import pytest

from scripts import s3_d471_dw2_report as receipt


def test_require_running_and_complete_within_both_limits():
    events = ["SUBMIT", "VERSION_1", "RUNNING", "COMPLETE"]
    h = [dict(elapsed_us=t*10**6,event=s) for t,s in zip([0,2,4,70],events,strict=True)]
    assert receipt.check_history(h) == (4,70)
    for i,k,x in [(2,"event","QUEUED"), (2,"elapsed_us",300_000_000),
                  (3,"event","ERROR"), (3,"elapsed_us",900_000_000)]:
        changed = deepcopy(h)
        changed[i][k] = x
        if i == 2 and k == "elapsed_us":
            changed[-1]["elapsed_us"] = x+10**6
        with pytest.raises(ValueError):
            receipt.check_history(changed)


def panels():
    """Synthetic hash strings only. Every fault below changes just one field."""
    rows = {}
    for name in receipt.CFG["sha256"]:
        dense = name == "dense"
        zero = dict(max_abs=0, max_ratio=0, outside=0, unequal=0)
        rows[name] = dict(cpu="a"*64, emulator="a"*64, cpu_replay="a"*64, fp64="b"*64,
                          exact="b"*64, gpu=["a"*64]*(2+(receipt.CFG["calls"] if dense else 0)),
                          pair=zero.copy(), destinations=6912 if dense else 9, warmup_ns=[1,2],
                          comparisons={k:zero.copy() for k in ("exact","fp64","rounded_exact")})
    rows["dense"].update(wall_ns=1,event_ms=1.0)
    return rows


def test_require_all_controls_and_replays():
    rows = panels()
    assert receipt.check_rows(rows) == "BELOW_CEILING"
    rows["dense"]["wall_ns"] = 10**10
    assert receipt.check_rows(rows) == "REJECT_SCHEDULE"
    for mutate in (lambda x:x.pop("tiny"), lambda x:x["dense"]["gpu"].pop(),
                   lambda x:x["order"]["gpu"].__setitem__(1,"f"*64),
                   lambda x:x["edge"].update(cpu_replay="d"*64),
                   lambda x:x["edge"].update(fp64="e"*64),
                   lambda x:x["dense"].update(event_ms=float("nan")),
                   lambda x:x["upper"]["comparisons"]["fp64"].update(max_abs=1e-9,
                       unequal=1,max_ratio=0.1),
                   lambda x:x["dense"]["comparisons"]["rounded_exact"].update(
                       unequal=1,max_ratio=0.1,max_abs=1e-9),
                   lambda x:x["tiny"]["comparisons"]["rounded_exact"].update(outside=1)):
        changed = panels()
        mutate(changed)
        with pytest.raises(ValueError):
            receipt.check_rows(changed)
