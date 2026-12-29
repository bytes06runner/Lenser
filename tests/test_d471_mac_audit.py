"""Small deterministic controls only. No fixtures or private inputs."""
import pytest

from scripts import s3_d471_mac_audit as audit


def test_exact_integer_reference():
    assert audit.control(3, 5)["exact"]


def test_reject_missing_or_changed_log():
    d = {"results": {"render": [{"block": 0}], "guard": [{}]},
         "provenance": {"config": {"registration_commit": "main"}, "git_commit": "source"}}
    log = ("Mac excluded fixtures main source\nSpatial algebra complete\nOptics check 0\n"
           "/some/path/src/lenser/example.py:2: RuntimeWarning: overflow encountered in matmul\n"
           "Crop parity check 1\nFixture decision True stage complete\n")
    assert audit.read_log(log, d) == [["example.py:2", "overflow encountered in matmul", 3]]
    for key in ("Crop parity check 1", "main source", "matmul", "True"):
        with pytest.raises(ValueError):
            audit.read_log(log.replace(key, "other"), d)
