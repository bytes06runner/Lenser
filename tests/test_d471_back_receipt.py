"""Recheck saved backward receipts only, without any model execution."""
import json

import pytest

from lenser import results_io
from scripts import s3_d471_back_report as report


def record():
    return results_io.read_results(report.OUT)["results"] | {
        "probe": results_io.read_results(report.DEVICE)
    }


def test_service_completion_is_not_attribution():
    evidence = record()
    assert evidence["history"][-1]["event"] == "COMPLETE"
    assert json.loads(evidence["launcher_json"])["success"]
    r = evidence["probe"]["results"]
    assert r["measured"] and report.excesses(r)
    assert r["checks"]["conditional_excess"] > 0
    assert not any(n for k,n in r["checks"].items() if k != "conditional_excess")
    totals = dict(report.comparisons(r))
    assert any(v["pair"]["outside"] for v in totals["chain update"].values())
    assert not any(v["pair"]["outside"] for v in totals["common update"].values())
    assert all(any(v[d]["outside"] for v in totals["common update"].values())
               for d in ("cpu","cuda"))


def test_witness_selected_in_registered_order():
    r = record()["probe"]["results"]
    comparisons = dict(report.comparisons(r))
    w = report.witnesses(r)
    for group, name in (("Parameter derivatives", "native_witness"),
                        ("Shared local operands", "witness")):
        first = next(k for k,v in comparisons[group].items() if v["pair"]["outside"])
        a, b = w[name+"_cpu"], w[name+"_cuda"]
        assert a["parameter"] == b["parameter"] == first
        assert a["index"] == b["index"] == comparisons[group][first]["pair"]["index"]
        assert (b["observed"]-a["observed"]) == comparisons[group][first]["pair"]["signed"]
    assert w["native_witness_cpu"]["delta"] == w["native_witness_cuda"]["delta"]
    assert w["witness_cpu"]["exact"] == w["witness_cuda"]["exact"]
    assert w["native_witness_cpu"]["ascending_index"] == w["native_witness_cpu"]["observed"]


def test_tamper_evidence_and_refuse_overwrite():
    evidence = record()
    r = evidence["probe"]["results"]
    r["checks"]["conditional_excess"] = 0
    with pytest.raises(ValueError, match="bound totals"):
        report.excesses(r)
    with pytest.raises(ValueError, match="receipt hashes"):
        report.check(evidence)
    r["native_witness"]["cuda"]["terms"][0]["sha256"] = ""
    with pytest.raises(ValueError, match="operand digest"):
        report.witnesses(r)
    with pytest.raises(ValueError, match="closed receipt"):
        report.archive()


def test_resource_and_deployment_tampering():
    evidence = record()
    evidence["returned"]["model_sources"] = ["unexpected"]
    with pytest.raises(ValueError, match="returned model_sources"):
        report.check(evidence)
    evidence = record()
    for i,h in enumerate(evidence["history"][2:]):
        h["time"] = evidence["package"]["issued"] + report.CFG["queue_seconds"] + i
    with pytest.raises(ValueError, match="queue"):
        report.check(evidence)


def test_exact_read_only_report(capsys):
    report.report()
    text = capsys.readouterr().out
    assert "**UNRESOLVED.**" in text
    assert text == (report.ROOT/"docs/generated/P6_D471_backward.md").read_text()
