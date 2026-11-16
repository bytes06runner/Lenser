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
    assert ok["converged"] and ok["share_t_star_finite"] == 1.0 and ok["medians_ordered"]
    # D-058: criterion (iii) uses class medians, so per-image cross-fit noise alone does not fail the rule
    noisy_cf = dict(arr, snr_prior_los_cf=infl * (0.95 + rng.normal(0, 0.08, n)))
    assert script.los_convergence_corrected(noisy_cf, 64)["converged"]
    swapped = dict(arr, snr_prior_los_cf=infl * 1.2)
    assert not script.los_convergence_corrected(swapped, 64)["converged"]
    drift = dict(arr, snr_prior_los_infl_m32=infl * 1.05)
    assert not script.los_convergence_corrected(drift, 64)["converged"]
    flagged = dict(arr, snr_prior_los_infl=np.where(np.arange(n) < 5, np.nan, infl))
    assert not script.los_convergence_corrected(flagged, 64)["converged"]       # 10% flagged > 5% allowed
    assert script.los_convergence_corrected({}, 64)["checked"] is False
    # every image flagged: no crash, strict JSON (QA of D-057, finding 1)
    import json
    allnan = dict(arr, snr_prior_los_infl=np.full(n, np.nan), snr_prior_los_infl_m32=np.full(n, np.nan))
    r = script.los_convergence_corrected(allnan, 64)
    json.dumps(r, allow_nan=False)
    assert r["converged"] is False
    assert script.summarise(np.array([]))["quantiles"] is None
    assert script.finite_list(np.array([1.0, np.nan, np.inf])) == [1.0, None, None]
    assert script.nan_to_none([{"a": float("inf"), "b": 2.0}]) == [{"a": None, "b": 2.0}]


def test_k_whitening_matters_and_is_done_right():
    """QA of D-057 (finding 4): with a large K overlapping the clutter, skipping the K-whitening or mis-scaling t*
    biases the result; the implemented estimator stays within 1% (many repetitions)."""
    rng = np.random.default_rng(31)
    p, k, rank, M = 300, 4, 25, 32
    var = np.ones(p)
    U = np.linalg.qr(rng.normal(size=(p, rank)))[0]
    ev = 2.0 * rng.gamma(2.0, 1.0, rank)
    J = U[:, :k] * 30.0 + 0.1 * rng.normal(size=(p, k))       # the nuisance overlaps the clutter strongly
    pv = [1.0] * k
    s = U @ rng.normal(size=rank) * 0.5 + 0.3 * rng.normal(size=p)
    truth = _truth(s, var, J, pv, U, ev)
    vals = [I.los_estimates(s, var, J, pv, _renders(rng, U, ev, var, M), M)["snr_inflated"] / truth for _ in range(80)]
    assert abs(np.mean(vals) - 1.0) < max(3 * np.std(vals) / np.sqrt(len(vals)), 0.01)


def test_crossfit_tracks_the_detector_it_builds_and_needs_enough_held_out_samples():
    """The pooled cross-fit should be close to (and on average not above) the S/N its detector really achieves
    under the true clutter covariance (QA of D-057, finding 2)."""
    rng, var, J, U, ev, s = _problem(p=300, rank=40, scale=1.0, seed=41)
    pv = [0.2, 0.0, 0.7]
    truth = _truth(s, var, J, pv, U, ev)
    cf = [I.los_estimates(s, var, J, pv, _renders(rng, U, ev, var, 32), 32)["snr_crossfit"] / truth
          for _ in range(40)]
    assert np.mean(cf) <= 1.0 + 3 * np.std(cf) / np.sqrt(len(cf))
    assert np.mean(cf) > 0.5                                     # informative, not degenerate
    assert np.isnan(I.los_estimates(s, var, J, pv, _renders(rng, U, ev, var, 16), 16)["snr_crossfit"])  # folds of 4


def test_bad_prior_variances_are_refused_and_flat_columns_of_any_scale_agree():
    rng, var, J, U, ev, s = _problem(seed=9)
    R = _renders(rng, U, ev, var, 16)
    with pytest.raises(ValueError):
        I.los_estimates(s, var, J, [-1.0, 0.0, 1.0], R, 16)
    with pytest.raises(ValueError):
        I.los_estimates(s, var, J, [float("nan"), 0.0, 1.0], R, 16)
    J2 = J.copy()
    J2[:, 0] *= 1e9                                              # flat columns of very different scales
    J2[:, 1] *= 1e-3
    a = I.los_estimates(s, var, J2, [None, None, 1.0], R, 16)["snr_plugin"]
    b = I._los_prior(s, var, J2, [None, None, 1.0], R, 16, 1e-8)
    assert a == pytest.approx(b, rel=1e-6)


def test_t_star_comes_from_k_whitened_samples_and_is_used_exactly():
    """Exact algebraic check (catches skipping the K-whitening or mis-scaling t*, which a Monte Carlo test with a
    tolerance cannot see when the effect is small): K^-1/2 by a dense eigen-decomposition, t* from those whitened
    samples, and the inflated S/N equal to the dense formula with that t*."""
    rng, var, J, U, ev, s = _problem(p=120, k=3, rank=15, scale=2.0, seed=12)
    J = J * 5.0                                                   # a K far from the identity
    pv = [0.5, 0.0, 2.0]
    M = 24
    R = _renders(rng, U, ev, var, M)
    e = I.los_estimates(s, var, J, pv, R, M)
    w = 1 / np.sqrt(var)
    A, b = J * w[:, None], s * w
    D = (R - R.mean(axis=1, keepdims=True)) * w[:, None]
    K = np.eye(len(b)) + A[:, [0, 2]] @ np.diag([0.5, 2.0]) @ A[:, [0, 2]].T
    vals, vecs = np.linalg.eigh(K)
    Kmh = (vecs / np.sqrt(vals)) @ vecs.T
    Y = Kmh @ D
    t_ref = I._inflation_factor(np.linalg.eigvalsh(Y.T @ Y / (M - 1)), M - 1)
    assert e["t_star"] == pytest.approx(t_ref, rel=1e-9)
    t_unwhitened = I._inflation_factor(np.linalg.eigvalsh(D.T @ D / (M - 1)), M - 1)
    assert abs(t_unwhitened - t_ref) > 1e-3 * t_ref               # the whitening matters in this setting
    dense = float(np.sqrt(b @ np.linalg.solve(K + e["t_star"] * D @ D.T / (M - 1), b)))
    assert e["snr_inflated"] == pytest.approx(dense, rel=1e-9)
