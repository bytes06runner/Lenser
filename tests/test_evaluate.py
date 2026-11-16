"""lenser.evaluate (D-060): family expansion, Holm levels, each test kind on synthetic data with a known answer, and
the rule that an undefined test counts as not supported."""

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT
from lenser import evaluate as E

FAMILY = yaml.safe_load((REPO_ROOT / "configs/prereg_family_v1.yaml").read_text())


def _softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def _data(n_per_class=300, seed=0, shift_overconfident=False):
    """R0: calibrated probabilities with labels drawn from them; shifted rungs: optionally sharpened (overconfident)
    and with a fraction of axion images pushed to cdm (accuracy drop)."""
    rng = np.random.default_rng(seed)
    y = np.repeat(np.arange(3), n_per_class)
    z = rng.normal(size=(len(y), 3)) + 2.0 * np.eye(3)[y]
    p0 = _softmax(z)
    rungs = set(E.family_rungs(FAMILY))
    probs, probs_ts, info = {}, {}, {}
    for m in FAMILY["model_units"]:
        for r in rungs:
            zr = z.copy()
            if r != "R0" and shift_overconfident:
                ax = np.flatnonzero(y == 2)
                flip = ax[: len(ax) // 3]
                zr[flip] = zr[flip][:, [0, 2, 1]]                       # some vortex images now look like cdm
                zr = 3.0 * zr                                           # and everything is overconfident
            probs[(m, r)] = _softmax(zr) if r != "R0" else p0
            probs_ts[(m, r)] = probs[(m, r)]
    for r in rungs:
        oracle = rng.gamma(3.0, 5.0, len(y))
        refit = np.where(np.arange(len(y)) % 2 == 0, oracle * 0.1, oracle * 0.05) + rng.normal(0, 0.05, len(y))
        info[(r, "snr_oracle")] = np.where(y > 0, oracle, np.nan)
        info[(r, "snr_refit")] = np.where(y > 0, np.abs(refit), np.nan)
    return probs, probs_ts, y, info


def test_family_expands_to_sixteen_tests_and_holm_levels():
    tests = E.expand_family(FAMILY)
    assert len(tests) == 16
    assert len({t["test_id"] for t in tests}) == 16
    lv = E.holm_levels(16, 0.05)
    assert lv[0] == pytest.approx(0.05 / 16) and lv[-1] == pytest.approx(0.05) and lv == sorted(lv)


def test_planted_effects_are_found_and_absent_effects_are_not():
    probs, probs_ts, y, info = _data(shift_overconfident=True)
    res = E.run_family(FAMILY, probs, probs_ts, y, info, n_boot=499)
    by = {t["test_id"]: t for t in res["tests"]}
    for m in FAMILY["model_units"]:
        assert by[f"P-1:{m}"]["supported"]            # vortex accuracy falls and the vortex gap grows
        assert by[f"P-4:{m}"]["supported"]            # cdm gap grows on the shifted rung
    assert by["C2"]["supported"]                       # refit S/N far below 3 for these cdm images
    calm = _data(shift_overconfident=False)
    res2 = E.run_family(FAMILY, *calm, n_boot=499)
    by2 = {t["test_id"]: t for t in res2["tests"]}
    for m in FAMILY["model_units"]:
        assert not by2[f"P-1:{m}"]["supported"] and not by2[f"P-4:{m}"]["supported"]   # identical rungs: no effect


def test_undefined_test_counts_as_not_supported():
    probs, probs_ts, y, info = _data()
    for k in list(probs):
        probs[k] = np.tile([1.0, 0.0, 0.0], (len(y), 1))                 # nothing is ever predicted as vortex/cdm
        probs_ts[k] = probs[k]
    res = E.run_family(FAMILY, probs, probs_ts, y, info, n_boot=50)
    gap = [t for t in res["tests"] if t["hypothesis"] in ("P-2", "P-4", "P-5")]
    assert all(t["p_value"] == 1.0 and "undefined" in t and not t["supported"] for t in gap)
