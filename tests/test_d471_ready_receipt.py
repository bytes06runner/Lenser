"""Read only the engineering archive. No GPU, fitting or launch."""
import json
import pytest

from lenser import results_io
from scripts import s3_d471_ready_report as receipt


def record():
    return results_io.read_results(receipt.OUT)["results"] | {
        "probe": results_io.read_results(receipt.DEVICE)
    }


def test_kaggle_completion_cannot_promote_failure():
    evidence = record()
    assert evidence["history"][-1]["event"] == "COMPLETE"
    assert receipt.check(evidence) is False
    assert not evidence["accepted"]
    assert not json.loads(evidence["launcher_json"])["success"]
    assert not evidence["probe"]["results"]["passed"]


def test_modified_receipt_or_deployment_fails():
    evidence = record()
    evidence["probe"]["results"]["passed"] = True
    with pytest.raises(ValueError, match="receipt hashes"):
        receipt.check(evidence)
    evidence = record()
    evidence["returned"]["dataset_sources"] = ["unregistered"]
    with pytest.raises(ValueError, match="returned dataset_sources"):
        receipt.check(evidence)


def test_missed_queue_deadline_is_invalid():
    evidence = record()
    issued = evidence["package"]["issued"]
    for i, row in enumerate(evidence["history"][2:]):
        row["time"] = issued + receipt.CFG["queue_seconds"] + i
    with pytest.raises(ValueError, match="queue"):
        receipt.check(evidence)


def test_render_uses_committed_evidence(capsys):
    receipt.report()
    actual = [line.rstrip() for line in capsys.readouterr().out.splitlines()]
    expected = (receipt.ROOT/"docs/generated/P6_D471_readiness.md").read_text()
    assert actual == expected.splitlines()
