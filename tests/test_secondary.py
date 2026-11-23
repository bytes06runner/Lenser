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
    # S4: exact binomial on at least the cdm images of F5 with information values; smallest p = 0.5 ** n
    assert 0.5 ** 250 < alpha / 2
    # the confirmatory family: one-sided bootstrap with the registered resamples (QA D092 L-1)
    from lenser import evaluate as E

    m = len(E.expand_family(FAMILY))
    assert m == 19 and 1 / (FAMILY["bootstrap_resamples"] + 1) < FAMILY["alpha"] / m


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


def test_s1_accuracy_uses_exact_mcnemar_and_empty_inputs_give_undefined_rows():
    from lenser.stats import mcnemar_exact

    rng = np.random.default_rng(6)
    y = np.repeat(np.arange(3), 40)
    a, b = _probs(rng, len(y), 1.0), _probs(rng, len(y), 1.0)
    r = S.accuracy_change(a, b, y)
    ra, rb = a.argmax(1) == y, b.argmax(1) == y
    assert r["p_value"] == mcnemar_exact(ra, rb)["p_value"] and r["estimate"] == pytest.approx(rb.mean() - ra.mean())
    out = S.s1({("u", "R0"): a, ("u", "A"): b}, y, ["u"], ["R0", "A"], dict(CFG["S1"], bootstrap_resamples=19), 0.05)
    assert out["accuracy"][0]["test"] == "exact two-sided McNemar"
    with pytest.raises(ValueError, match="n_boot"):
        S.two_sided_change(S.METRICS["nll"], a, b, y, 0, 1)
    c2 = next(t for t in FAMILY["tests"] if t["id"] == "C2")
    rows = S.s4(FAMILY, CFG["S4"], {(c2["rung"], c2["measure"]): np.full(len(y), np.nan)}, y, 0.05)
    assert all(r["estimate"] is None and r["p_value"] == 1.0 and r["n_missing_information"] == 40 for r in rows)


def test_p5_secondary_run_on_synthetic_inputs_and_row_check():
    from conftest import load_module
    from lenser import evaluate as E

    sec = load_module("scripts/p5_secondary.py", "p5_secondary_t")
    rng = np.random.default_rng(7)
    n = 20
    y = np.repeat(np.arange(3), n)
    lens = E.lens_ids(n)
    rungs = list(LADDER["rungs"])
    idx = {r: {"labels": y, "lens": lens} for r in rungs}
    probs = {(u, r): E.Rows(_probs(rng, len(y), 1.0), lens) for u in FAMILY["model_units"] for r in rungs}
    info = {}
    for r in rungs:
        for m in ("snr_oracle", "snr_refit", "snr_prior"):
            info[(r, m)] = E.Rows(np.where(y > 0, rng.gamma(2, 2, len(y)), np.nan), lens)
        info[(r, "prior_nonlinearity_max")] = E.Rows(np.where(y > 0, rng.uniform(0, 2, len(y)), np.nan), lens)
    cfg = dict(CFG, S1=dict(CFG["S1"], bootstrap_resamples=9), S2=dict(CFG["S2"], noise_floor_redraws=9),
               S3=dict(CFG["S3"], bootstrap_resamples=9))
    d = {"family": FAMILY, "store": {"probs": probs, "probs_ts": probs}, "rung_index": idx, "info": info,
         "rungs": rungs}
    res = sec.run(d, cfg, log=lambda *_: None)
    assert len(res["S2"]) == 63 and len(res["S3"]) == 12 and len(res["S4"]) == 2
    assert all(len(rows) == 60 for rows in res["S1"].values())
    assert res["S1_note"]["smallest_two_sided_p_preregistered"] > res["S1_note"]["first_holm_level"]
    bad = dict(idx, R0={"labels": y, "lens": lens[::-1]})
    with pytest.raises(ValueError):
        sec.run(dict(d, rung_index=bad), cfg, log=lambda *_: None)


def test_s5_families_can_reach_significance():
    """Amendment A5: with 2,000 resamples the S5 families of fixes 1, 2 and 5 (two-sided) could never reject; with the
    amended 10,000 every S5 family can (one family per fix: units x rungs x 2 metrics)."""
    from pathlib import Path

    import yaml

    from conftest import REPO_ROOT

    s5 = yaml.safe_load((REPO_ROOT / "configs/p6_s5_v1.yaml").read_text())
    all_rungs = list(LADDER["rungs"])
    sizes = {}
    for name, f in s5["fixes"].items():
        rungs = all_rungs if f["rungs"] == "all" else f["rungs"]
        assert set(rungs) <= set(all_rungs)
        sizes[name] = len(f["units"]) * len(rungs) * len(s5["metrics"])
    assert sizes == {"fix1_temperature": 126, "fix2_ensemble": 126, "fix3_augmentation": 42, "fix4_dann": 42,
                     "fix5_condition_temperature": 102}
    alpha = s5["alpha"]
    assert 2 / (s5["bootstrap_resamples_preregistered"] + 1) > alpha / sizes["fix1_temperature"]   # the defect A5 fixes
    assert all(2 / (s5["bootstrap_resamples"] + 1) < alpha / m for m in sizes.values())
    fixes = yaml.safe_load((REPO_ROOT / s5["fixes_config"]).read_text())
    assert s5["fixes"]["fix5_condition_temperature"]["rungs"] == fixes["condition_temperature"]["applies_to"]
    assert s5["fixes"]["fix3_augmentation"]["labels"]["covered_by_augmentation"] == fixes["augmentation"]["covered_rungs"]
    assert s5["fixes"]["fix4_dann"]["seeds"] == fixes["dann"]["seeds"] and s5["fixes"]["fix4_dann"]["labels"]["in_domain_for_dann"] == [fixes["dann"]["matched_rung"]]
