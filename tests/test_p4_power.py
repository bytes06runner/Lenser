"""Tests for scripts/p4_power.py."""

import numpy as np
import pytest

from conftest import load_module

P = load_module("scripts/p4_power.py", "p4_power")


def test_accuracy_halfwidth_matches_normal_approximation():
    rng = np.random.default_rng(0)
    hw = P.accuracy_halfwidth(3000, 0.8, 20000, rng)
    assert hw == pytest.approx(1.96 * np.sqrt(0.8 * 0.2 / 3000), rel=0.08)


def test_ece_noise_floor_shrinks_with_n():
    rng = np.random.default_rng(1)
    small = P.ece_noise_floor(300, (5, 1), 60, rng)["median"]
    large = P.ece_noise_floor(6000, (5, 1), 60, rng)["median"]
    assert large < small


def test_mcnemar_power_increases_with_effect_and_is_nominal_under_null():
    rng = np.random.default_rng(2)
    null = P.mcnemar_power(3000, 0.1, 0.0, 0.05, 400, rng)
    weak = P.mcnemar_power(3000, 0.1, 0.01, 0.05, 400, rng)
    strong = P.mcnemar_power(3000, 0.1, 0.04, 0.05, 400, rng)
    assert null < 0.08 and weak < strong and strong > 0.9
    assert np.isnan(P.mcnemar_power(100, 0.05, 0.1, 0.05, 10, rng))


def test_per_class_unit_is_less_precise_than_pooled():
    cfg = {"n_per_class": [500], "n_classes": 3, "true_accuracies": [0.8], "confidence_beta": [[5, 1]],
           "discordance_delta": [[0.1, 0.03]], "alpha": 0.05, "n_sim": 4000, "n_sim_ece": 20, "n_sim_power": 100}
    per = P.compute(cfg, np.random.default_rng(0), 0.0025, "per_class")
    pooled = P.compute(cfg, np.random.default_rng(0), 0.0025, "pooled")
    assert per["accuracy_halfwidth"]["500"]["0.8"] > pooled["accuracy_halfwidth"]["500"]["0.8"]
    assert per["mcnemar_power"]["500"]["disc_0.1_delta_0.03"]["alpha"] <= pooled["mcnemar_power"]["500"]["disc_0.1_delta_0.03"]["alpha"]
