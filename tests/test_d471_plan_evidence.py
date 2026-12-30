"""Audit metadata and paper-only arithmetic. No tensor or device calls."""
from fractions import Fraction
import json

import pytest
import yaml

from scripts import s3_d471_plan_evidence as audit


def ledger():
    return [audit.read_job(name) for name in ("readiness","backward")]


def plans():
    return [yaml.safe_load((audit.ROOT/f"configs/p6_s3_d471_{k}_plan_v1.yaml").read_text())
            for k in ("primitive","transparent")]


def test_displayed_index_exclusion_is_one_way():
    # A tiny signed error at a nonzero reference can be ruled out.
    # At zero the same residual cannot classify the index.
    tiny = 2.**-30
    assert audit.excluded(dict(ref=1., value=1.+tiny, signed=tiny), 144)
    assert not audit.excluded(dict(ref=0., value=tiny, signed=tiny), 144)
    with pytest.raises(ValueError, match="signed residual"):
        audit.excluded(dict(ref=0., value=tiny, signed=-tiny), 144)


def test_edges_and_bound_coverage():
    r,_ = ledger()[-1]
    rows = audit.inventory(r)
    target = plans()[0]["target"]
    hits = [x for x in rows if x[-1]["excess"]]
    assert all(p["outside"] == e["outside"] == 0 for _,_,_,p,e,_ in hits)
    assert sum(b["excess"] for *_,b in hits) == r["checks"]["conditional_excess"]
    for _,_,_,_,err,b in hits:
        k = b["terms"]*2+2
        v = Fraction(k, 2**53)
        # Compare against an independent representation of the retained floor.
        lhs = Fraction(abs(err["signed"]))
        rhs = Fraction(abs(err["ref"]))*Fraction(k,2**24-k)*(1-2*v)
        assert audit.excluded(err,b["terms"]) == (lhs < rhs)
    check = [row for row in hits if row[:2] == (target,"dX")]
    assert {x[2] for x in check} == {"shared","native"}
    assert all(audit.excluded(e,b["terms"]) for *_,e,b in check)
    native = next(row for row in check if row[2]=="native")
    assert native[4] == r["layers"]["decoder_2_1"]["incoming"]["cuda"]["error"]
    assert any(p["outside"] and not b["excess"] for k,t,_,p,_,b in rows if k==target and t=="dW")
    r["checks"]["conditional_excess"] -= 1
    with pytest.raises(ValueError, match="unmapped"):
        audit.inventory(r)


def test_no_double_count_or_missing_edge():
    r,_ = ledger()[-1]
    r["plan"].append(r["plan"][-1])
    with pytest.raises(ValueError, match="ambiguous|invalid graph"):
        audit.inventory(r)


def test_only_closed_receipts_and_unapproved_designs():
    old, current = ledger()
    assert old[0]["passed"] is False and current[0]["checks"]["conditional_excess"] > 0
    a,b = plans()
    assert a["authorized"] is b["authorized"] is False
    assert a["science"] is b["science"] is False
    assert a["holdout"] == b["holdout"] == "sealed"
    assert a["calls"] == {"cpu":1,"cuda":1}
    assert a["primary"]=="exact_cuda_dX" and a["retries"] == 0
    assert b["single_backend_eligible_for_original_gate"] is False
    assert json.loads(audit.archived("results/p6/s3_d471_readiness_v1.json"))["results"]["accepted"] is False


def test_design_ceiling_and_auxiliary_pass_guards():
    a,b = plans()
    spec = yaml.safe_load(audit.archived(b["inherit"]))
    receipts = ledger()
    b["extra_reverse_passes_each"] -= 1
    with pytest.raises(ValueError, match="auxiliary workload"):
        audit.estimates(spec,a,b,receipts)
    a,b = plans()
    a["patterns"]["G"]["maximum_integer"] *= 2
    with pytest.raises(ValueError, match="exactness budget"):
        audit.estimates(spec,a,b,receipts)


def test_report_from_receipts(capsys):
    audit.report()
    assert capsys.readouterr().out == (audit.ROOT/"docs/generated/P6_D471_execution.md").read_text()
