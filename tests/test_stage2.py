"""lenser.stage2 (D-134): known-answer tests for the stage-2 metric and methods M1-M4."""

import math

import numpy as np
import pytest

from lenser import stage2 as S


def test_worst_class_brier_catches_one_bad_class():
    y = np.array([0, 0, 1, 1, 2, 2])
    p = np.array([[1, 0, 0], [1, 0, 0], [0, 1, 0], [0, 1, 0], [1, 0, 0], [1, 0, 0]], float)
    cb = S.class_brier(p, y)
    assert cb == {0: 0.0, 1: 0.0, 2: 2.0} and S.worst_class_brier(p, y) == 2.0
    u = np.full((6, 3), 1 / 3)
    assert S.worst_class_brier(u, y) == pytest.approx(2 / 3)
    assert np.mean(S.brier_per_image(p, y)) == pytest.approx(2 / 3)      # overall Brier hides the bad class


def test_calibrate_then_pool():
    z = [np.array([[2.0, 0.0, 0.0]]), np.array([[0.0, 2.0, 0.0]])]
    p = S.calibrate_then_pool(z, [1.0, 2.0])
    assert np.allclose(p, (S.softmax(z[0]) + S.softmax(z[1] / 2)) / 2)
    with pytest.raises(ValueError):
        S.calibrate_then_pool(z, [1.0])


def test_guarded_temperature_never_below_t_val_and_monotone():
    lt = math.log(1.2)
    assert S.guarded_log_temperature(lt, -3.0, 5.0, 0.087, 0.01) == pytest.approx(lt)        # training conditions
    assert S.guarded_log_temperature(lt, 1.0, 1.0, 0.05, 0.005) == pytest.approx(lt)         # below them too
    a = S.guarded_log_temperature(lt, 0.0, 0.0, 0.2, 0.01)
    b = S.guarded_log_temperature(lt, 0.0, 0.0, 0.6, 0.01)
    assert lt < a < b and a == pytest.approx(lt + math.log(2) * math.log(0.2 / 0.087))


def test_fit_guarded_temperature_softens_where_the_data_ask_for_it():
    rng = np.random.default_rng(0)
    conds = {"R0": (0.087, 0.01), "blur": (0.6, 0.01)}
    z = {c: rng.normal(0, 4, (3000, 3)) for c in conds}
    y = {"R0": S.softmax(z["R0"]).argmax(1),                                # confident and right at R0
         "blur": rng.integers(0, 3, 3000)}                                  # random labels under blur: T should grow
    f = S.fit_guarded_temperature(z, y, conds, 0.0)
    assert f["converged"] and S.guarded_log_temperature(0.0, f["beta"], f["gamma"], *conds["blur"]) > 1.0


def test_relative_mahalanobis_and_ranks():
    rng = np.random.default_rng(1)
    y = np.repeat(np.arange(3), 400)
    F = rng.normal(0, 1, (1200, 5)) + 5 * np.eye(3, 5)[y]
    M = S.RelativeMahalanobis(F, y)
    assert np.mean(M.class_distances(F).argmin(1) == y) > 0.95
    # relative Mahalanobis flags NEAR-unfamiliar points: one between the classes (far from every class, typical of
    # the background) scores far above every training point; a point far out in every direction is also far from
    # the background, so the subtraction cancels much of it (Ren et al.'s design; plain distance stays available)
    between = F.mean(axis=0, keepdims=True)
    assert M.score(between)[0] > np.quantile(M.score(F), 0.99)
    assert M.class_distances(np.full((1, 5), 40.0)).min() > M.class_distances(F).min(axis=1).max()
    ref = np.array([0.0, 1.0, 2.0, 3.0])
    assert np.allclose(S.rank_against([-1.0, 1.0, 10.0], ref), [0.0, 0.375, 1.0])
    e = S.ensemble_unfamiliarity([np.array([1.0]), np.array([3.0])], [ref, ref])
    assert e[0] == pytest.approx((0.375 + 0.875) / 2)
    thr = S.threshold_for_coverage(np.arange(100.0), 0.8)
    assert np.mean(np.arange(100.0) <= thr) == pytest.approx(0.8, abs=0.01)
    sr = S.selective_risk(np.eye(3)[[0, 1, 2, 0]], np.array([0, 1, 0, 0]), np.array([1, 1, 1, 0], bool))
    assert sr == {"coverage": 0.75, "selective_risk": pytest.approx(1 / 3)}
    none = S.selective_risk(np.eye(3)[[0, 1]], np.array([0, 1]), np.zeros(2, bool))       # D-149: nothing answered
    assert none == {"coverage": 0.0, "selective_risk": None}


def _ll_setup(seed=2, n=600, d=4):
    rng = np.random.default_rng(seed)
    y = rng.integers(0, 3, n)
    F = rng.normal(0, 1, (n, d)) + 1.5 * np.eye(3, d)[y]
    W = rng.normal(0, 0.5, (3, d))
    b = rng.normal(0, 0.1, 3)
    return F, y, W, b


def test_laplace_ggn_matches_the_hessian_of_the_cross_entropy():
    """For a softmax last layer the GGN equals the Hessian of the summed cross-entropy: check by finite differences."""
    F, y, W, b = _ll_setup(n=50, d=2)
    L = S.LastLayerLaplace(W, b, F)

    def grad(theta):
        Wt = np.stack([theta[i * 3:i * 3 + 2] for i in range(3)])
        bt = np.array([theta[i * 3 + 2] for i in range(3)])
        p = S.softmax(F @ Wt.T + bt)
        G = p - np.eye(3)[y]
        phi = np.c_[F, np.ones(len(F))]
        return np.concatenate([G[:, i] @ phi for i in range(3)])

    theta = np.concatenate([np.r_[W[i], b[i]] for i in range(3)])
    eps = 1e-6
    Hn = np.stack([(grad(theta + eps * e) - grad(theta - eps * e)) / (2 * eps) for e in np.eye(len(theta))], axis=1)
    assert np.allclose(L.H, Hn, atol=1e-5)


def test_laplace_prediction_limits():
    F, y, W, b = _ll_setup()
    L = S.LastLayerLaplace(W, b, F)
    L.set_prior(1e12)                                                       # no posterior spread: the MAP softmax
    assert np.allclose(L.predict(F[:5]), S.softmax(F[:5] @ W.T + b), atol=1e-6)
    L.set_prior(1.0)
    far = 100.0 * np.ones((1, F.shape[1]))
    assert L.predict(far).max() < S.softmax(far @ W.T + b).max()           # less sure far from the data
    sel = L.select_prior(F[:200], y[:200], grid=[1e-2, 1.0, 1e2])
    assert sel["tau"] in (1e-2, 1.0, 1e2) and len(sel["val_nll"]) == 3 and L.tau == sel["tau"]
