"""lenser.stage2_stats (D-141): resampling, bootstrap p-values, Holm, the seed rule and the verdict labels."""

import numpy as np
import pytest

from lenser import stage2_stats as T


def test_stratified_and_cluster_resampling():
    rng = np.random.default_rng(0)
    y = np.repeat([0, 1], [6, 4])
    r = T.resample_indices(y, rng)
    assert np.bincount(y[r]).tolist() == [6, 4]
    cl = np.array([1, 1, 1, 2, 2, 3, 7, 7, 8, 8])
    rc = T.resample_indices(y, np.random.default_rng(1), clusters=cl)
    for g in np.unique(cl[rc]):                                 # every drawn cluster comes with all its rows
        assert np.sum(cl[rc] == g) % np.sum(cl == g) == 0


def test_paired_bootstrap_null_and_planted():
    rng = np.random.default_rng(2)
    y = np.repeat(np.arange(3), 300)
    a = rng.normal(0, 1, 900)
    null = T.paired_bootstrap(lambda r: a[r].mean() - a[r].mean(), 200, y, seed=3)
    assert null["estimate"] == 0.0 and null["p_value"] == 1.0
    big = T.paired_bootstrap(lambda r: (a[r] - 1.0).mean() - a[r].mean(), 999, y, seed=3)
    assert big["estimate"] == pytest.approx(-1.0) and big["p_value"] == pytest.approx(2 / 1000)
    assert big["ci95"][1] < 0


def test_holm():
    assert T.holm([0.001, 0.02, 0.04], 0.05) == [True, True, True]
    assert T.holm([0.001, 0.03, 0.04], 0.05) == [True, False, False]
    assert T.holm([0.2, 0.001], 0.05) == [False, True]


def test_worst_class_brier_change_and_labels():
    y = np.array([0, 0, 1, 1])
    good = np.eye(3)[[0, 0, 1, 1]]
    bad = np.eye(3)[[0, 0, 0, 0]]                               # class 1 always wrong
    stat = T.wcb_change(good, bad, y)
    assert stat(np.arange(4)) == pytest.approx(0.0 - 2.0)
    test = {"estimate": -2.0}
    assert T.label_row(test, [-1, -1, -1, -1, 1], True, True) == "fixes"
    assert T.label_row(test, [-1, -1, -1, 1, 1], True, True) == "no detectable effect"     # seed rule fails
    assert T.label_row({"estimate": 0.3}, [1] * 5, True, False) == "harms"
    assert T.label_row(test, [-1] * 5, False, True) == "no detectable effect"


def test_family_verdict_and_noninferiority():
    labels = {"a1": "fixes", "a2": "fixes", "a3": "helps", "b1": "fixes", "b2": "harms"}
    v = T.family_verdict(labels, {"A": ["a1", "a2", "a3"], "B": ["b1", "b2"]})
    assert v["A"]["fixed"] and not v["B"]["fixed"]                 # 1 of 2 is not a majority
    ok = T.r0_noninferior(np.full(100, 0.001), np.full(100, -0.002), 0.01, 0.01)
    assert ok["noninferior"]
    assert not T.r0_noninferior(np.linspace(0, 0.02, 100), np.zeros(100), 0.01, 0.01)["noninferior"]


def test_augrc_change_prefers_a_score_that_ranks_errors_last():
    y = np.array([0, 0, 0, 1])
    p = np.eye(3)[[0, 0, 0, 0]] * 0.97 + 0.01                    # last image wrong
    bad_conf = np.array([0.1, 0.2, 0.3, 0.9])                       # most confident on the error
    good_conf = -bad_conf
    assert T.augrc_change(p, y, good_conf, bad_conf)(np.arange(4)) < 0
