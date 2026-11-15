"""Tests for lenser.oracle and scripts/p3_oracle_snr.py (decision D-034)."""

import dataclasses
import importlib.util

import numpy as np
import pytest

from conftest import REPO_ROOT, load_module

pytestmark = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy")),
                                reason="needs the sim extra")


def _sim(**overrides):
    from lenser import oracle
    from lenser.sim.deeplense_like import PRESETS

    return oracle.clean_simulator(dataclasses.replace(PRESETS["deeplensesim_model_I"], **overrides))


def _seed(i=0):
    from lenser.sim.deeplense_like import image_seed

    return image_seed(424242, 7, 1, i)  # test-only seed, never used for data


def test_noise_variance_formula():
    from lenser.oracle import noise_variance

    mu = np.array([0.0, 100.0, -4.0])
    assert noise_variance(mu, 10.0, 0.5, False).tolist() == [25.0, 125.0, 29.0]
    assert noise_variance(mu, 10.0, 0.5, True).tolist() == [25.0, 225.0, 29.0]


def test_variance_matches_the_simulator_noise():
    """Many noisy renderings of one lens: their pixel variance equals noise_variance (no double Poisson)."""
    from lenser.oracle import noise_variance
    from lenser.sim.deeplense_like import PRESETS, DeepLenseLikeSimulator

    s = dataclasses.replace(PRESETS["deeplensesim_model_I"], double_poisson=False, num_pix=40)
    mu, p = DeepLenseLikeSimulator(dataclasses.replace(s, noise=False)).simulate("no_sub", _seed())
    rng = np.random.default_rng(0)  # same formulas as simulate(), independent noise draws
    T, flux = p["exp_time"], mu.astype(float) / p["exp_time"]
    draws = np.stack([T * (flux + rng.standard_normal(flux.shape) * np.sqrt(np.abs(flux) / T)
                           + rng.standard_normal(flux.shape) * s.background_rms) for _ in range(4000)])
    ratio = draws.var(axis=0) / noise_variance(mu, T, s.background_rms, False)
    assert abs(np.median(ratio) - 1.0) < 0.02


def test_oracle_snr_is_deterministic_and_positive():
    from lenser.oracle import oracle_snr

    sim = _sim()
    a, b = oracle_snr(sim, "cdm", _seed()), oracle_snr(sim, "cdm", _seed())
    assert a == b and a["snr"] > 0 and a["peak_pixel_sigma"] <= a["snr"]
    assert oracle_snr(sim, "axion", _seed())["snr"] > 0


def test_heavier_subhalos_are_more_detectable():
    from lenser.oracle import oracle_snr

    light = np.mean([oracle_snr(_sim(sub_m_min=1e6, sub_m_max=1e7), "cdm", _seed(i))["snr"] for i in range(6)])
    heavy = np.mean([oracle_snr(_sim(sub_m_min=1e9, sub_m_max=1e10), "cdm", _seed(i))["snr"] for i in range(6)])
    assert heavy > 5 * light


def test_no_subhalos_means_zero_signal():
    from lenser.oracle import oracle_snr

    assert oracle_snr(_sim(n_sub=0), "cdm", _seed())["snr"] == 0.0


def test_rejects_noisy_simulator_and_bad_label():
    from lenser.oracle import oracle_snr
    from lenser.sim.deeplense_like import PRESETS, DeepLenseLikeSimulator

    with pytest.raises(ValueError, match="noise"):
        oracle_snr(DeepLenseLikeSimulator(PRESETS["deeplensesim_model_I"]), "cdm", _seed())
    with pytest.raises(ValueError, match="label"):
        oracle_snr(_sim(), "no_sub", _seed())


def test_config_matches_the_baseline_test_split_and_registry():
    import yaml

    from lenser.registry import check_config_against_registry, load_registry

    cfg = yaml.safe_load((REPO_ROOT / "configs/p3_oracle_snr_v1.yaml").read_text())
    base = yaml.safe_load((REPO_ROOT / "configs/p3_baselines_sim_v1.yaml").read_text())["sim"]
    assert (cfg["preset"], cfg["overrides"], cfg["base_seed"]) == (base["preset"], base["overrides"], base["base_seed"])
    assert cfg["split_id"] == base["splits"]["test"]["split_id"] and cfg["n_per_class"] == base["splits"]["test"]["n_per_class"]
    check_config_against_registry({"name": cfg["name"], "base_seed": cfg["base_seed"],
                                   "splits": {"test": {"split_id": cfg["split_id"]}}}, load_registry())


def test_script_run_on_a_tiny_registered_config(monkeypatch):
    mod = load_module("scripts/p3_oracle_snr.py", "p3_oracle_snr")
    cfg = {"name": "p3_oracle_snr_v1", "preset": "deeplensesim_model_I", "overrides": {}, "base_seed": 20261116,
           "split": "test", "split_id": 2, "n_per_class": 3, "pairs_with": "p3_baselines_sim_v1/test"}
    res = mod.run(cfg)
    assert set(res["classes"]) == {"cdm", "axion"} and res["classes"]["cdm"]["n"] == 3
    assert len(res["classes"]["axion"]["snr"]) == 3 and "q50" in res["classes"]["cdm"]["quantiles"]
    with pytest.raises(SystemExit):
        mod.run(dict(cfg, split_id=5))  # an unregistered split is refused
