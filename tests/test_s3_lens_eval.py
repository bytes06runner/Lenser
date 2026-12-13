import json
from pathlib import Path

import numpy as np
import pytest
import yaml

from scripts import s3_lens_eval as E

ROOT = Path(__file__).resolve().parents[1]


def test_empirical_half_recovery_ties_and_perfect():
    p = np.tile(np.eye(3), (7, 1, 1))
    r = E.compare(p, p, seed=42, n_boot=10)
    for d in r["intervention_minus_control"].values():
        assert d == {"estimate": 0, "lo": 0, "hi": 0}
    for name in ("any", "cdm", "axion"):
        assert r["scores"]["teacher_off"][name + "_fpr_at_half"] == 0
        assert r["scores"]["teacher_off"][name + "_auc"] == 1
        tied = E.measures(p*0+1/3)
        assert tied[name + "_recovery"] == tied[name + "_fpr_at_half"] == 1
    assert E.threshold(np.arange(7)) == 3
    assert E.threshold(np.arange(6)) == 3


def test_pairing_and_direction():
    p = np.tile(np.eye(3), (7, 1, 1))
    q = p.copy()
    q[:, 0] = [0, 1, 0]
    d = E.compare(p, q, seed=1, n_boot=12)["intervention_minus_control"]
    assert d["smooth_false_alarm"]["lo"] == 1
    assert d["accuracy"]["hi"] == pytest.approx(-1/3)
    with pytest.raises(ValueError):
        E.compare(p, q[:3], seed=1)


def test_verify_on_historical_control(monkeypatch):
    path = ROOT / "results/kaggle/p6_s3_m7_teacher_compare/v1/s3train/student_n15000_s0_teacher_off/results.json"
    doc = E.read_results(path)
    cfg = yaml.safe_load((ROOT / E.CFG).read_text())
    manifest = json.loads((ROOT / E.train.BANK_INPUTS).read_text())["merged"]
    with pytest.raises(ValueError):
        E.verify(doc, "teacher_off", cfg, manifest)
    monkeypatch.setattr(E, "PIN", doc["provenance"]["git_commit"])
    result = E.verify(doc, "teacher_off", cfg, manifest)
    assert result["best_step"] == 6000
    with pytest.raises(ValueError):
        E.verify(doc, "lens_groups", cfg, manifest)
    doc["results"]["history"].pop()
    with pytest.raises(ValueError):
        E.verify(doc, "teacher_off", cfg, manifest)


def test_auc_agrees_with_pairwise_ranking_including_ties():
    rng = np.random.default_rng(9294)
    smooth = rng.integers(0, 5, size=11)
    injected = rng.integers(0, 5, size=(11, 2))
    d = injected[..., None] - smooth
    expected = (d > 0).mean() + .5*(d == 0).mean()
    assert E.auc(smooth, injected) == pytest.approx(expected)
