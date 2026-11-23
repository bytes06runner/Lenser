"""S5 for the fixes (lenser.secondary S5 functions, scripts/p6_s5.py; pre-registration §5 S5, amendment A5, D-117)."""

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module
from lenser import evaluate as E
from lenser import secondary as S

S5 = yaml.safe_load((REPO_ROOT / "configs/p6_s5_v1.yaml").read_text())
s5 = load_module("scripts/p6_s5.py", "p6_s5")


def _probs(rng, n, temp):
    z = rng.normal(0, 2, (n, 3)) / temp
    return np.exp(z) / np.exp(z).sum(1, keepdims=True)


def test_config_reads_the_plan():
    assert set(S5["metrics"]) == {"nll", "ece"} and S5["metrics"]["ece"] == {"bins": 15, "binning": "equal_mass"}
    assert S5["alpha"] == 0.05 and S5["bootstrap_resamples_preregistered"] == 2000 and S5["bootstrap_resamples"] == 10000
    assert S5["fixes"]["fix2_ensemble"]["baseline"] == "mean_of_member_values"


def test_ensemble_vs_members_null_and_planted():
    rng = np.random.default_rng(2)
    y = np.repeat(np.arange(3), 150)
    m = _probs(rng, len(y), 1.0)
    r = S.two_sided_change_vs_members(S.METRICS["nll"], m, [m, m, m], y, 199, 3)
    assert r["estimate"] == 0.0 and r["p_value"] == 1.0
    hot = _probs(np.random.default_rng(2), len(y), 0.3)          # members sharper and wrong more confidently
    r2 = S.two_sided_change_vs_members(S.METRICS["nll"], m, [hot, hot], y, 199, 3)
    assert r2["estimate"] < 0 and r2["p_value"] <= 2 / 200
    with pytest.raises(ValueError):
        S.two_sided_change_vs_members(S.METRICS["nll"], m, [m[:10]], y, 9, 0)


def test_s5_family_rows_labels_and_holm():
    rng = np.random.default_rng(5)
    y = np.repeat(np.arange(3), 100)
    base, same = _probs(rng, len(y), 1.0), None
    hot = _probs(np.random.default_rng(5), len(y), 0.3)
    cfg = {**S5, "bootstrap_resamples": 99}
    pairs = {("u", "R0"): (base, base), ("u", "F2_noise_x2"): (base, hot)}
    rows = S.s5_family("fixX", pairs, y, cfg, 0.05, {"covered": ["F2_noise_x2"]})
    assert len(rows) == 4 and {r["metric"] for r in rows} == {"nll", "ece"}
    by = {(r["rung"], r["metric"]): r for r in rows}
    assert by[("R0", "nll")]["estimate"] == 0.0 and not by[("R0", "nll")]["significant"]
    assert by[("F2_noise_x2", "nll")]["estimate"] > 0 and by[("F2_noise_x2", "nll")]["label"] == "covered"
    assert all("p_holm" in r for r in rows) and same is None


def test_script_pairs_and_run_on_a_toy_store():
    rng = np.random.default_rng(7)
    n = 30
    y = np.repeat(np.arange(3), n // 3)
    lens = E.lens_ids(n // 3)
    rungs = ["R0", "F1_psf_0.2"]
    units = S5["fixes"]["fix1_temperature"]["units"]
    R = lambda a: E.Rows(a, lens)                                                   # noqa: E731
    st = {"probs": {(u, r): R(_probs(rng, n, 1.0)) for u in units for r in rungs},
          "probs_ts": {(u, r): R(_probs(rng, n, 1.5)) for u in units for r in rungs},
          "probs_seeds": {(u, s, r): R(_probs(rng, n, 1.0)) for u in units for s in range(5) for r in rungs}}
    d = {"rung_index": {r: {"labels": y, "lens": lens} for r in rungs}, "store": st, "rungs": rungs,
         "meta": {"temperatures": {"u": 1.0}}}
    cfg = {**S5, "bootstrap_resamples": 19}
    out = s5.run(d, cfg, ["fix1_temperature", "fix2_ensemble"], log=lambda *_: None)
    assert out["families"]["fix1_temperature"]["n_tests"] == 3 * 2 * 2
    assert out["families"]["fix2_ensemble"]["n_tests"] == 3 * 2 * 2
    with pytest.raises(SystemExit, match="not computed"):
        s5.run(d, cfg, ["fix3_augmentation"], log=lambda *_: None)
