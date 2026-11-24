"""scripts/p6_posthoc.py (D-127, post hoc): log-space ensemble scores, the two orders of fix 1, fix 2's sign,
fix 5 at the rung's conditions, and the seed-and-image bootstrap, on known answers and a toy store."""

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module
from lenser import metrics

ph = load_module("scripts/p6_posthoc.py", "p6_posthoc_t")


def test_pooled_logp_is_the_log_of_the_mean_softmax_even_when_probabilities_underflow():
    rng = np.random.default_rng(0)
    zs = [rng.normal(0, 3, (50, 3)) for _ in range(5)]
    want = np.log(np.mean([metrics.softmax(z) for z in zs], axis=0))
    assert np.allclose(ph.pooled_logp(zs), want)
    big = [np.array([[0.0, 900.0, 0.0]]), np.array([[0.0, 800.0, 0.0]])]
    lp = ph.pooled_logp(big)
    assert np.isfinite(lp).all() and lp[0, 0] == pytest.approx(-800 - np.log(2), rel=1e-9)   # far below any clip


def test_uniform_scores_and_clip_share():
    y = np.array([0, 1, 2, 0])
    s = ph.scores(np.log(np.full((4, 3), 1 / 3)), y)
    assert s["nll_exact"] == pytest.approx(np.log(3)) and s["brier"] == pytest.approx(2 / 3)
    sure_wrong = ph.log_softmax(np.array([[0.0, 100.0, 0.0]] * 4))
    s2 = ph.scores(sure_wrong, np.array([0, 0, 0, 0]))
    assert s2["share_at_clip"] == 1.0 and s2["nll_exact"] > s2["nll_clipped"] == pytest.approx(-np.log(1e-12))
    assert s2["predicted_shares"] == [0.0, 1.0, 0.0]


def test_rescale_identity_and_direction():
    lp = np.log(np.array([[0.7, 0.2, 0.1]]))
    assert np.allclose(ph.rescale(lp, 0.0), lp)
    assert np.exp(ph.rescale(lp, np.log(2.0)))[0, 0] < 0.7 < np.exp(ph.rescale(lp, np.log(0.5)))[0, 0]


def _toy(n=60, seed=1):
    rng = np.random.default_rng(seed)
    y = np.repeat(np.arange(3), n // 3)
    L = {(u, s, r): rng.normal(0, 4, (n, 3)) + 3 * np.eye(3)[y] * (r == "R0")
         for u in ph.UNITS for s in ph.SEEDS for r in ("R0", "F2_noise_x4", "F7_euclid_vis")}
    temps = {u: {"ensemble": 1.2, "members": {str(s): 1.5 for s in ph.SEEDS}} for u in ph.UNITS}
    return L, {r: y for r in ("R0", "F2_noise_x4", "F7_euclid_vis")}, temps


def test_run_on_a_toy_store(monkeypatch):
    monkeypatch.setattr(ph, "seed_bootstrap", lambda *a, **k: None)          # tested separately below
    L, Y, temps = _toy()
    ladder = yaml.safe_load((REPO_ROOT / "configs/p4_ladder_v1.yaml").read_text())
    fixes = yaml.safe_load((REPO_ROOT / "configs/p6_fixes_v1.yaml").read_text())
    fit = {u: {"ensemble": {"theta": [0.0, 1.0, 1.0]}} for u in ph.UNITS}
    out = ph.run(L, Y, temps, fit, ladder, fixes, log=lambda *_: None)
    k = "vit_tiny/F2_noise_x4"
    assert out["fix2"][k]["change"]["nll_exact"] <= 1e-12                      # convexity: never positive
    assert set(out["fix5"]) == {f"{u}/{r}" for u in ph.UNITS for r in ("R0", "F2_noise_x4")}   # no instrument rung
    assert out["fix5"][k]["temperature"] == pytest.approx(np.exp(np.log(0.04 / 0.01)))
    assert out["fix1"][k]["pool_then_scale"]["brier"] != out["fix1"][k]["scale_then_pool"]["brier"]
    assert len(out["collapse"][k]) == 5 and out["reference"]["uniform"]["nll"] == pytest.approx(np.log(3))


def test_seed_bootstrap_interval_contains_the_full_data_change():
    L, Y, _ = _toy(n=90, seed=3)
    zs = [L[("vit_tiny", s, "R0")] for s in ph.SEEDS]
    y = Y["R0"]

    def ch(z, yy):
        return np.subtract(ph._brier_nll(ph.rescale(ph.pooled_logp(z), np.log(2.0)), yy), ph._brier_nll(ph.pooled_logp(z), yy))

    full = ch(zs, y)
    iv = ph.seed_bootstrap(ch, zs, y, seed=5, n=300)
    assert iv["brier"][0] <= full[0] <= iv["brier"][1] and iv["n_resamples"] == 300
