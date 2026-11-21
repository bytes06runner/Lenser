"""lenser.secondary and configs/p5_secondary_v1.yaml (D-095; pre-registration §5 secondary families, amendment A1)."""

import math

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT
from lenser import secondary as S

CFG = yaml.safe_load((REPO_ROOT / "configs/p5_secondary_v1.yaml").read_text())
FAMILY = yaml.safe_load((REPO_ROOT / "configs/prereg_family_v1.yaml").read_text())
LADDER = yaml.safe_load((REPO_ROOT / "configs/p4_ladder_v1.yaml").read_text())


def _probs(rng, n, temp):
    z = rng.normal(0, 2, (n, 3)) / temp
    return np.exp(z) / np.exp(z).sum(1, keepdims=True)


def test_config_matches_the_frozen_plan():
    assert CFG["S2"]["ece_bins"] == 15 and CFG["S2"]["ece_binning"] == "equal_mass"
    assert CFG["S2"]["noise_floor_redraws"] == 2000
    assert CFG["S1"]["bootstrap_resamples_preregistered"] == 2000 and CFG["S3"]["bootstrap_resamples"] == 2000
    assert CFG["S4"]["thresholds"] == [pytest.approx(math.sqrt(10)), 10.0]
    assert CFG["S3"]["p6_nonlinearity_cut"] == 1.0 and CFG["S3"]["p1_shifts"] == ["F3_lens_small", "F3_lens_medium"]
    assert set(CFG["S1"]["metrics"]) == set(S.METRICS)
    assert len(S.s3_tests(FAMILY, CFG["S3"])) == 12


def test_every_secondary_family_can_reach_significance():
    """The smallest attainable p-value must be below Holm's first level, or the family can never reject. With the
    pre-registered 2,000 resamples S1 (two-sided, 60 tests) cannot: amendment A1 raises S1 to 10,000."""
    units, n_rungs, alpha = len(FAMILY["model_units"]), len(LADDER["rungs"]), CFG["alpha"]
    s1_tests = units * (n_rungs - 1)
    assert s1_tests == 60
    assert 2 / (CFG["S1"]["bootstrap_resamples_preregistered"] + 1) > alpha / s1_tests       # the defect A1 fixes
    assert 2 / (CFG["S1"]["bootstrap_resamples"] + 1) < alpha / s1_tests
    assert 1 / (CFG["S2"]["noise_floor_redraws"] + 1) < alpha / (units * n_rungs)
    assert 1 / (CFG["S3"]["bootstrap_resamples"] + 1) < alpha / 12


def test_two_sided_change_is_null_on_identical_rungs_and_finds_a_planted_change():
    rng = np.random.default_rng(1)
    y = np.repeat(np.arange(3), 200)
    p = _probs(rng, len(y), 1.0)
    r = S.two_sided_change(S.METRICS["nll"], p, p, y, 199, 5)
    assert r["estimate"] == 0.0 and r["p_value"] == 1.0
    hot = _probs(np.random.default_rng(1), len(y), 0.3)            # same images, sharper (wrong) confidences
    r2 = S.two_sided_change(S.METRICS["nll"], p, hot, y, 199, 5)
    assert r2["estimate"] > 0 and r2["p_value"] <= 2 / 200 and r2["lo"] > 0
    r3 = S.two_sided_change(S.METRICS["nll"], hot, p, y, 199, 5)   # the other direction is found too (two-sided)
    assert r3["estimate"] < 0 and r3["p_value"] <= 2 / 200


def test_s1_s2_shapes_and_holm():
    rng = np.random.default_rng(2)
    y = np.repeat(np.arange(3), 60)
    units, rungs = ["u1", "u2"], ["R0", "A", "B"]
    probs = {(u, r): _probs(rng, len(y), 1.0) for u in units for r in rungs}
    cfg1 = dict(CFG["S1"], bootstrap_resamples=49)
    out = S.s1(probs, y, units, rungs, cfg1, 0.05)
    assert set(out) == set(CFG["S1"]["metrics"])
    assert all(len(rows) == 4 and all(r["p_holm"] >= r["p_value"] - 1e-12 for r in rows) for rows in out.values())
    rows = S.s2(probs, y, units, rungs, dict(CFG["S2"], noise_floor_redraws=49), 0.05)
    assert len(rows) == 6 and all(0 < r["p_value"] <= 1 for r in rows)


def test_s4_counts_cdm_rows_below_each_threshold():
    from lenser import evaluate as E

    y = np.repeat(np.arange(3), 4)
    v = np.array([np.nan] * 4 + [1.0, 2.0, 5.0, 20.0] + [0.1] * 4)
    c2 = next(t for t in FAMILY["tests"] if t["id"] == "C2")
    rows = S.s4(FAMILY, CFG["S4"], {(c2["rung"], c2["measure"]): v}, y, 0.05)
    assert [r["n_below"] for r in rows] == [2, 3] and all(r["n"] == 4 for r in rows)
    assert E.class_index("cdm") == 1


def test_s3_runs_twelve_tests_and_drops_non_linear_images_for_p6():
    from lenser import evaluate as E

    rng = np.random.default_rng(3)
    n = 30
    y = np.repeat(np.arange(3), n)
    lens = E.lens_ids(n)
    tests = S.s3_tests(FAMILY, CFG["S3"])
    rungs = {r for t in tests for r in [t.get(k) for k in ("reference", "shift", "rung")] + list(t.get("rungs", [])) if r}
    probs = {(u, r): _probs(rng, len(y), 1.0) for u in FAMILY["model_units"] for r in rungs}
    info = {}
    for r in rungs:
        for m in ("snr_oracle", "snr_refit", "snr_prior"):
            info[(r, m)] = np.where(y > 0, rng.gamma(2, 2, len(y)), np.nan)
        nl = np.where(y > 0, rng.uniform(0, 2, len(y)), np.nan)
        nl[n] = np.nan                                     # one cdm image with an undefined value: excluded too
        info[(r, "prior_nonlinearity_max")] = nl
    rows = S.s3(FAMILY, dict(CFG["S3"], bootstrap_resamples=49), probs, {}, y, lens, info, 0.05)
    assert len(rows) == 12 and all("p_holm" in r for r in rows)
    p6 = [r for r in rows if r["hypothesis"] == "S3:P-6_linear"]
    nl = info[("F3_lens_large", "prior_nonlinearity_max")]
    expected = int(((y > 0) & ~(np.isfinite(nl) & (nl <= 1))).sum())
    assert len(p6) == 3 and all(r["n_excluded_nonlinear"] == expected for r in p6)
    assert all(r["n_rows"] == 2 * n - expected for r in p6)
