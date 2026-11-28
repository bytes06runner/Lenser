"""scripts/p6_stage2_stats.py (D-141): the whole stage-2 analysis on a toy set of member outputs."""

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module

st = load_module("scripts/p6_stage2_stats.py", "p6_stage2_stats_t")
CFG = yaml.safe_load((REPO_ROOT / "configs/p6_stage2_v1.yaml").read_text())


def _members(rng, units, rungs, n=60, good_m4=False):
    y = np.repeat(np.arange(3), n // 3)
    out = {}
    for u in units:
        for s in range(5):
            m = {"labels": y, "lens": np.arange(n)}
            for r in rungs:
                bad = np.eye(3)[np.full(n, 2)] * 0.97 + 0.01             # always class 2, confidently: the errors
                                                                         # (classes 0, 1) come first in row order
                m[f"{r}__p0"] = bad
                m[f"{r}__p2"] = bad
                m[f"{r}__p4"] = np.eye(3)[y] * 0.97 + 0.01 if good_m4 and r != "R0" else bad
                m[f"{r}__rank"] = np.where(y == 2, 0.1, 0.9) + rng.uniform(0, 0.01, n)   # flags the errors
            out[f"{u}__s{s}"] = m
    return out


def test_toy_analysis_labels_m4_as_fixing_and_m2_as_no_effect():
    rng = np.random.default_rng(0)
    rungs = ["R0", "F1_psf_0.2", "F1_psf_0.45"]
    units = ["resnet18_pt", "resnet18_scratch", "vit_tiny"]
    cfg = {**CFG, "statistics": {**CFG["statistics"], "bootstrap_resamples": 1999}}   # enough to pass Holm for 6 tests
    out = st.run(_members(rng, units, rungs, good_m4=True), cfg, None, {u: 0.5 for u in units}, log=lambda *_: None)
    assert out["rungs"] == ["F1_psf_0.2", "F1_psf_0.45"]
    assert out["labels"]["M4/resnet18_pt"] == {"F1_psf_0.2": "fixes", "F1_psf_0.45": "fixes"}
    assert set(out["labels"]["M2/vit_tiny"].values()) == {"no detectable effect"}
    assert out["family_verdicts"]["M4/resnet18_pt"]["F1"]["n_fixed"] == 2
    assert all(r["label"] in ("fixes", "helps") for r in out["families"]["M1"])     # the score ranks errors last
    assert "R0" not in out["rungs"] and "M4/resnet18_pt" in out["r0_noninferiority"]


def test_k2_auc_interval_and_reading():
    ck = load_module("scripts/p6_stage2_checks.py", "p6_stage2_checks_t")
    rng = np.random.default_rng(5)
    y = np.repeat(np.arange(3), 200)
    sep = [np.c_[1 - (y == 1) * 0.8 - 0.1, (y == 1) * 0.8 + 0.1, np.zeros(600)] + rng.uniform(0, 0.05, (600, 3)) for _ in range(3)]
    sep = [p / p.sum(1, keepdims=True) for p in sep]
    r = ck.k2_auc_interval(sep, y, 300, 1)
    assert r["auc"] > 0.95 and ck.k2_reading(r["ci95"], CFG) == "separated by this network"
    noise = [rng.dirichlet(np.ones(3), 600) for _ in range(3)]
    r2 = ck.k2_auc_interval(noise, y, 300, 1)
    assert ck.k2_reading(r2["ci95"], CFG) in ("not separated by this network", "inconclusive")
    assert ck.k2_reading([0.40, 0.54], CFG) == "not separated by this network"
    assert ck.k2_reading([0.50, 0.70], CFG) == "inconclusive"


def test_power_mde():
    pw = load_module("scripts/p6_power_v2.py", "p6_power_v2_t")
    from scipy.stats import norm

    # half-width 1.96 -> SE 1; one test at alpha 0.05: z 1.96 + 0.84
    assert pw.mde(1.959963984540054, 0.05, 1) == pytest.approx(norm.ppf(0.975) + norm.ppf(0.8))
    assert pw.mde(0.1, 0.0167, 66) > pw.mde(0.1, 0.0167, 1)
    stats = {"families": {"M4": [{"unit": "u", "rung": "r", "test": {"ci95": [-0.2, 0.0]}, "members": [-0.1, -0.12, -0.09, -0.1, -0.11]}]}}
    r = pw.run(stats, CFG)
    assert r["M4"]["family_size"] == 1 and r["M4"]["metric"] == "worst-class Brier" and r["M4"]["rows"][0]["member_change_sd"] > 0
