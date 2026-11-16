"""D-057: corrected estimator for the prior-aware limit with an unknown line of sight (inflation t*, cross-fit).

Known answers: a dense formula for the plug-in, an exact truth for Gaussian clutter, and the limits of t*."""

import numpy as np
import pytest

from lenser import information as I


def _problem(p=300, k=3, rank=20, scale=1.0, seed=0):
    rng = np.random.default_rng(seed)
    var = rng.uniform(0.5, 2.0, p)
    J = rng.normal(size=(p, k))
    U = np.linalg.qr(rng.normal(size=(p, rank)))[0]
    ev = scale * rng.gamma(2.0, 1.0, rank)
    s = (0.4 * U @ rng.normal(size=rank) + 0.2 * rng.normal(size=p)) * np.sqrt(var)
    return rng, var, J, U, ev, s


def _renders(rng, U, ev, var, M):
    """M renders whose whitened fluctuation has covariance U diag(ev) U^T (in noise-whitened units)."""
    X = (U * np.sqrt(ev)) @ rng.normal(size=(U.shape[1], M))
    return X * np.sqrt(var)[:, None] + 5.0                    # an arbitrary common image, removed by centring


def _truth(s, var, J, pv, U, ev):
    w = 1 / np.sqrt(var)
    b, A = s * w, J * w[:, None]
    gauss = [i for i, p in enumerate(pv) if p is not None and p > 0]
    K = np.eye(len(b)) + A[:, gauss] @ np.diag([pv[i] for i in gauss]) @ A[:, gauss].T + (U * ev) @ U.T
    return float(np.sqrt(b @ np.linalg.solve(K, b)))


def test_plugin_equals_the_existing_estimate_and_a_dense_formula():
    rng, var, J, U, ev, s = _problem(seed=1)
    pv = [0.3, 0.0, 1.5]
    R = _renders(rng, U, ev, var, 16)
    e = I.los_estimates(s, var, J, pv, R, 16)
    assert e["snr_plugin"] == pytest.approx(I._los_prior(s, var, J, pv, R, 16, 1e-8), rel=1e-8)
    w = 1 / np.sqrt(var)
    D = (R - R.mean(axis=1, keepdims=True)) * w[:, None]
    A = J * w[:, None]
    K = np.eye(len(s)) + A[:, [0, 2]] @ np.diag([0.3, 1.5]) @ A[:, [0, 2]].T + D @ D.T / 15
    assert e["snr_plugin"] == pytest.approx(float(np.sqrt((s * w) @ np.linalg.solve(K, s * w))), rel=1e-8)


def test_flat_parameters_are_projected_out_like_the_existing_estimate():
    rng, var, J, U, ev, s = _problem(seed=2)
    pv = [None, 0.5, 0.0]
    R = _renders(rng, U, ev, var, 12)
    e = I.los_estimates(s, var, J, pv, R, 12)
    assert e["snr_plugin"] == pytest.approx(I._los_prior(s, var, J, pv, R, 12, 1e-8), rel=1e-7)


@pytest.mark.parametrize("rank,scale,M", [(20, 3.0, 32), (60, 1.0, 64), (60, 1.0, 128)])
def test_inflated_is_unbiased_for_gaussian_clutter_and_brackets_hold(rank, scale, M):
    rng, var, J, U, ev, s = _problem(p=400, rank=rank, scale=scale, seed=rank + M)
    pv = [0.2, 0.0, 0.7]
    truth = _truth(s, var, J, pv, U, ev)
    plug, infl, cf = [], [], []
    for _ in range(25):
        e = I.los_estimates(s, var, J, pv, _renders(rng, U, ev, var, M), M)
        assert np.isfinite(e["t_star"]) and e["t_star"] >= 1.0
        plug.append(e["snr_plugin"] / truth)
        infl.append(e["snr_inflated"] / truth)
        cf.append(e["snr_crossfit"] / truth)
    se = np.std(infl) / np.sqrt(len(infl))
    assert abs(np.mean(infl) - 1.0) < max(4 * se, 0.01)       # unbiased within its Monte Carlo error
    assert np.mean(plug) >= np.mean(infl) - 1e-9               # the plug-in is the upper end
    assert np.mean(cf) <= 1.0 + 4 * np.std(cf) / np.sqrt(len(cf))   # the cross-fit does not overshoot the truth


def test_too_few_samples_are_flagged_and_t_star_tends_to_one():
    rng, var, J, U, ev, s = _problem(p=400, rank=200, scale=0.3, seed=5)
    e = I.los_estimates(s, var, J, [0.2, 0.0, 0.7], _renders(rng, U, ev, var, 32), 32)
    assert np.isinf(e["t_star"]) and np.isnan(e["snr_inflated"])
    rng, var, J, U, ev, s = _problem(p=400, rank=5, scale=1.0, seed=6)
    ts = [I.los_estimates(s, var, J, [0.2, 0.0, 0.7], _renders(rng, U, ev, var, M), M)["t_star"] for M in (16, 64, 256)]
    assert ts[0] > ts[1] > ts[2] > 1.0 and ts[2] < 1.05


def test_inflation_factor_formula():
    lam = np.array([5.0, 1.0, 0.2])
    t = I._inflation_factor(lam, 10)
    theta = np.sum(t * lam / (1 + t * lam)) / 10
    assert t * (1 - theta) == pytest.approx(1.0, abs=1e-10)
    assert np.isinf(I._inflation_factor(np.full(10, 3.0), 10))     # n equal strong modes: no finite root
    with pytest.raises(ValueError):
        I.los_estimates(np.ones(5), np.ones(5), np.ones((5, 1)), [0.1], np.ones((5, 3)), 4)


def test_corrected_convergence_rule_and_strict_json_helpers():
    from conftest import load_module

    script = load_module("scripts/p3_information.py", "p3_information_d057")
    n = 50
    rng = np.random.default_rng(0)
    infl = rng.uniform(4, 6, n)
    arr = {"snr_prior_los_infl": infl, "snr_prior_los_infl_m32": infl * (1 + rng.normal(0, 0.003, n)),
           "snr_prior_los": infl * 1.05, "snr_prior_los_cf": infl * 0.95}
    ok = script.los_convergence_corrected(arr, 64)
    assert ok["converged"] and ok["share_t_star_finite"] == 1.0
    drift = dict(arr, snr_prior_los_infl_m32=infl * 1.05)
    assert not script.los_convergence_corrected(drift, 64)["converged"]
    flagged = dict(arr, snr_prior_los_infl=np.where(np.arange(n) < 5, np.nan, infl))
    assert not script.los_convergence_corrected(flagged, 64)["converged"]       # 10% flagged > 5% allowed
    assert script.los_convergence_corrected({}, 64)["checked"] is False
    assert script.finite_list(np.array([1.0, np.nan, np.inf])) == [1.0, None, None]
    assert script.nan_to_none([{"a": float("inf"), "b": 2.0}]) == [{"a": None, "b": 2.0}]
