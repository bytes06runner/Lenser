"""Tests for the prior-aware information limit (WP1 of docs/P4_build_plan.md, decision D-052).

Toy cases with known answers first, then a Monte Carlo check that the formula really is the detectability of the
signal for an observer who knows the nuisance population, then the settings mapping against the simulator's draws.
"""

import dataclasses
import importlib.util

import numpy as np
import pytest

from lenser import information as I

from conftest import sim_extra

sim_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy")),
                                reason="needs the sim extra")


def _toy(n=120, k=4, seed=0):
    rng = np.random.default_rng(seed)
    return rng.normal(size=n), rng.uniform(0.5, 2.0, n), rng.normal(size=(n, k)), rng


def _direct(s, var, J, pv):
    """Reference: b^T (I + A Sigma A^T)^-1 b with dense matrices (small n only)."""
    w = 1 / np.sqrt(var)
    b, A = s * w, J * w[:, None]
    C = np.eye(len(b)) + A @ np.diag(pv) @ A.T
    return float(np.sqrt(b @ np.linalg.solve(C, b)))


def test_matches_dense_woodbury_formula():
    s, var, J, rng = _toy()
    pv = rng.uniform(0.01, 3.0, J.shape[1])
    out = I.prior_aware_snr(s, var, J, list(pv))
    assert out["snr_prior"] == pytest.approx(_direct(s, var, J, pv), rel=1e-9)


def test_limits_known_population_is_oracle_and_flat_population_is_projection():
    s, var, J, _ = _toy(seed=1)
    k = J.shape[1]
    known = I.prior_aware_snr(s, var, J, [0.0] * k)
    assert known["snr_prior"] == pytest.approx(known["snr_oracle"], rel=1e-12)
    assert known["n_known"] == k
    flat = I.prior_aware_snr(s, var, J, [None] * k)
    assert flat["snr_prior"] == pytest.approx(I.project_out(s, var, J).snr_marginalised, rel=1e-9)
    assert flat["n_flat"] == k
    assert I.prior_aware_snr(s, var, J, [float("inf")] * k)["snr_prior"] == pytest.approx(flat["snr_prior"], rel=1e-9)


def test_monotone_in_population_width_and_between_the_two_limits():
    s, var, J, rng = _toy(seed=2)
    base = rng.uniform(0.1, 1.0, J.shape[1])
    oracle = I.project_out(s, var, J).snr_oracle
    flat = I.project_out(s, var, J).snr_marginalised
    values = [I.prior_aware_snr(s, var, J, list(base * f))["snr_prior"] for f in np.logspace(-6, 6, 25)]
    assert all(a >= b - 1e-12 for a, b in zip(values, values[1:]))       # wider population, less signal
    assert all(flat - 1e-9 <= v <= oracle + 1e-9 for v in values)
    assert values[0] == pytest.approx(oracle, rel=1e-4) and values[-1] == pytest.approx(flat, rel=1e-4)


def test_mixed_known_gaussian_and_flat_parameters():
    s, var, J, _ = _toy(seed=3)
    pv = [0.0, 0.5, None, 2.0]
    out = I.prior_aware_snr(s, var, J, pv)
    # exact reference: drop the known column; project the flat column out of the signal and of the Gaussian
    # columns (marginalising a flat parameter is that projection); then the dense formula on what remains
    w = 1 / np.sqrt(var)
    b, A = s * w, J * w[:, None]
    f = A[:, [2]]
    P = np.eye(len(b)) - f @ np.linalg.pinv(f)
    bp, G = P @ b, P @ A[:, [1, 3]]
    C = np.eye(len(b)) + G @ np.diag([0.5, 2.0]) @ G.T
    ref = float(np.sqrt(bp @ np.linalg.lstsq(C, bp, rcond=None)[0]))
    assert out["snr_prior"] == pytest.approx(ref, rel=1e-8)
    assert (out["n_known"], out["n_flat"]) == (1, 1)


def test_tiny_variance_behaves_like_known_and_does_not_drop_data_directions():
    """QA of WP1: a tiny but non-zero variance makes a huge prior row; it must not push real data directions under
    the singular-value cutoff."""
    s, var, J, _ = _toy(seed=5)
    k = J.shape[1]
    tiny = I.prior_aware_snr(s, var, J, [1e-20] + [None] * (k - 1))["snr_prior"]
    known = I.prior_aware_snr(s, var, J, [0.0] + [None] * (k - 1))["snr_prior"]
    assert tiny == pytest.approx(known, rel=1e-6)


def test_bad_inputs_are_refused():
    s, var, J, _ = _toy(seed=4)
    with pytest.raises(ValueError):
        I.prior_aware_snr(s, var, J, [1.0] * (J.shape[1] - 1))
    with pytest.raises(ValueError):
        I.prior_aware_snr(s, var, J, [-1.0] + [1.0] * (J.shape[1] - 1))
    with pytest.raises(ValueError):
        I.prior_aware_snr(s, -var, J, [1.0] * J.shape[1])


@sim_extra
def test_monte_carlo_detectability_equals_the_formula():
    """Nuisance x ~ N(0, Sigma) and unit noise; data = A x + n without the signal, b + A x + n with it. The best
    statistic t = b^T C^-1 d (C = I + A Sigma A^T) separates the two by exactly snr_prior standard deviations,
    and the best equal-prior decision reaches accuracy Phi(snr_prior / 2)."""
    rng = np.random.default_rng(10)
    n, k, trials = 60, 3, 20000
    A = rng.normal(size=(n, k))
    b = 0.15 * rng.normal(size=n) + A @ np.array([0.2, -0.1, 0.05])     # partly imitable by the nuisance
    sigma2 = np.array([0.3, 1.5, 0.05])
    d = I.prior_aware_snr(b, np.ones(n), A, list(sigma2))["snr_prior"]
    C = np.eye(n) + A @ np.diag(sigma2) @ A.T
    filt = np.linalg.solve(C, b)
    x = rng.normal(size=(trials, k)) * np.sqrt(sigma2)
    noise = rng.normal(size=(trials, n))
    t0 = (x @ A.T + noise) @ filt
    t1 = (b + x @ A.T + noise) @ filt
    sep = (t1.mean() - t0.mean()) / np.sqrt(0.5 * (t0.var() + t1.var()))
    se = np.sqrt(2.0 / trials + sep ** 2 / (2 * trials))                  # standard error of a d' estimate
    assert abs(sep - d) < 5 * se
    acc = 0.5 * (np.mean(t0 < 0.5 * b @ filt) + np.mean(t1 >= 0.5 * b @ filt))
    p = float(I.ideal_observer_accuracy(d))
    assert abs(acc - p) < 5 * np.sqrt(p * (1 - p) / (2 * trials))


@sim_extra
def test_ideal_observer_accuracy():
    assert float(I.ideal_observer_accuracy(0.0)) == pytest.approx(0.5)
    v = I.ideal_observer_accuracy(np.linspace(0, 10, 11))
    assert np.all(np.diff(v) > 0) and v[-1] < 1.0
    with pytest.raises(ValueError):
        I.ideal_observer_accuracy(-1.0)


# ---------------------------------------------------------------- settings mapping (needs the simulator)

@sim_needed
def test_population_variances_match_the_simulators_own_draws():
    """Each mapped variance must equal the empirical variance of the parameter as the simulator draws it."""
    from lenser.sim.deeplense_like import DeepLenseLikeSimulator, PRESETS, image_seed

    s = dataclasses.replace(PRESETS["deeplensesim_model_I"], num_pix=20, main_halo_log10_mass_sigma=0.2,
                            lens_e_sigma=0.2, shear_sigma=0.08)
    sim = DeepLenseLikeSimulator(s)
    pv = dict(zip([f"{b}{i}.{p}" for b, i, p, _, _ in I.DEFAULT_NUISANCE], I.nuisance_prior_from_settings(sim)))
    n = 4000
    draws = [sim.draw("no_sub", image_seed(5, 0, 0, i)) for i in range(n)]
    emp = {f"{b}{i}.{p}": [(d.lens_kw if b == "lens" else d.src_kw)[i][p] for d in draws]
           for b, i, p, _, _ in I.DEFAULT_NUISANCE}                           # every one of the 14 parameters
    assert set(emp) == set(pv)
    for key, vals in emp.items():
        v = np.asarray(vals)
        ev = v.var(ddof=1)
        if pv[key] == 0.0:
            assert np.ptp(v) == 0.0, key                                     # the same value in every image
        else:
            # standard error of a sample variance, from the sample's own fourth moment
            se = np.sqrt((np.mean((v - v.mean()) ** 4) - ev ** 2) / n)
            assert abs(ev - pv[key]) < 5 * se, (key, ev, pv[key])


@sim_needed
def test_recipe_as_coded_knows_the_lens_and_real_galaxies_have_flat_source_parameters():
    from lenser.sim.deeplense_like import DeepLenseLikeSimulator, PRESETS

    r0 = DeepLenseLikeSimulator(dataclasses.replace(PRESETS["deeplensesim_model_I"], num_pix=20))
    pv = I.nuisance_prior_from_settings(r0)
    names = [f"{b}{i}.{p}" for b, i, p, _, _ in I.DEFAULT_NUISANCE]
    known = {n for n, v in zip(names, pv) if v == 0.0}
    # in the recipe as coded every lens parameter and the source shape are fixed; only the source position varies
    assert known == set(names) - {"source0.center_x", "source0.center_y"}
    real = DeepLenseLikeSimulator(dataclasses.replace(PRESETS["deeplensesim_model_I"], num_pix=20, source_model="cosmos"))
    pr = dict(zip([f"{b}{i}.{p}" for b, i, p, _, _ in I.IMAGE_SOURCE_NUISANCE],
                  I.nuisance_prior_from_settings(real, I.IMAGE_SOURCE_NUISANCE)))
    assert pr["source0.amp"] is None and pr["source0.phi_G"] is None and pr["source0.scale"] is None
    with pytest.raises(ValueError):
        I.nuisance_prior_from_settings(r0, I.IMAGE_SOURCE_NUISANCE)      # Sersic source has no phi_G rule
    knots = DeepLenseLikeSimulator(dataclasses.replace(PRESETS["deeplensesim_model_I"], num_pix=20, source_knots=3))
    with pytest.raises(ValueError):
        I.nuisance_prior_from_settings(knots)                             # random knots are not modelled


@sim_needed
def test_linearity_diagnostic_shrinks_with_the_spread():
    """Nonlinearity over one standard deviation must fall when the spread shrinks (to first order linearly)."""
    from lenser.oracle import clean_simulator, noise_variance
    from lenser.sim.deeplense_like import SimSettings, image_seed

    sim = clean_simulator(SimSettings(num_pix=40, pix_scale=0.15, n_sub=5, vortex_n=10, lens_e_sigma=0.1))
    parts = sim.draw("cdm", image_seed(13, 0, 1, 0))
    smooth = sim.render(parts.lens_list[:2], parts.lens_kw[:2], parts.src_list, parts.src_kw, parts.exp_time)
    var = noise_variance(smooth, parts.exp_time, sim.s.background_rms, sim.s.double_poisson)
    J, _ = I.smooth_jacobian(sim, parts)
    pv = I.nuisance_prior_from_settings(sim)
    wide = I.prior_linearity(sim, parts, I.DEFAULT_NUISANCE, pv, var, J)
    narrow = I.prior_linearity(sim, parts, I.DEFAULT_NUISANCE, [None if v is None else v / 100 for v in pv], var, J)
    assert set(wide["per_parameter"]) == {"lens0.e1", "lens0.e2", "source0.center_x", "source0.center_y"}
    for key in wide["per_parameter"]:
        assert narrow["per_parameter"][key] < wide["per_parameter"][key]


@sim_needed
def test_image_information_prior_lies_between_flat_and_oracle_and_grows_with_known_lens():
    from lenser.oracle import clean_simulator
    from lenser.sim.deeplense_like import SimSettings, image_seed

    base = SimSettings(num_pix=40, pix_scale=0.15, n_sub=5, vortex_n=10)
    wide = dataclasses.replace(base, main_halo_log10_mass_sigma=0.2, lens_e_sigma=0.2, shear_sigma=0.08)
    for settings in (base, wide):
        sim = clean_simulator(settings)
        pv = I.nuisance_prior_from_settings(sim)
        for label in ("cdm", "axion"):
            out = I.image_information(sim, label, image_seed(13, 0, 1, 0), prior_variance=pv)
            assert out["snr_marginalised"] - 1e-9 <= out["snr_prior"] <= out["snr_oracle"] + 1e-9
    # same image, same Jacobian: narrowing the population can only raise the prior-aware S/N
    sim = clean_simulator(wide)
    seed = image_seed(13, 0, 2, 0)
    narrow = I.image_information(sim, "axion", seed, prior_variance=I.nuisance_prior_from_settings(clean_simulator(base)))
    broad = I.image_information(sim, "axion", seed, prior_variance=I.nuisance_prior_from_settings(sim))
    assert narrow["snr_prior"] >= broad["snr_prior"] - 1e-9
