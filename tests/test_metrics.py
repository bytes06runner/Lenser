"""Tests for lenser.metrics (pure numpy)."""

import numpy as np
import pytest

from lenser import metrics as M


def test_accuracy_nll_brier_on_hand_example():
    p = np.array([[0.7, 0.2, 0.1], [0.1, 0.8, 0.1], [0.3, 0.3, 0.4]])
    y = np.array([0, 1, 0])
    assert M.accuracy(p, y) == pytest.approx(2 / 3)
    assert M.nll(p, y) == pytest.approx(-(np.log(0.7) + np.log(0.8) + np.log(0.3)) / 3)
    expected_brier = ((0.3**2 + 0.2**2 + 0.1**2) + (0.1**2 + 0.2**2 + 0.1**2) + (0.7**2 + 0.3**2 + 0.4**2)) / 3
    assert M.brier(p, y) == pytest.approx(expected_brier)


def test_binary_auc_matches_pair_counting_with_ties():
    rng = np.random.default_rng(0)
    s = rng.integers(0, 5, 60).astype(float)  # many ties
    pos = rng.random(60) < 0.4
    pairs = [(a > b) + 0.5 * (a == b) for a in s[pos] for b in s[~pos]]
    assert M.binary_auc(s, pos) == pytest.approx(np.mean(pairs))
    assert np.isnan(M.binary_auc(s, np.ones(60, bool)))


def test_auc_perfect_and_reversed():
    s = np.array([0.1, 0.2, 0.8, 0.9])
    assert M.binary_auc(s, np.array([0, 0, 1, 1], bool)) == 1.0
    assert M.binary_auc(s, np.array([1, 1, 0, 0], bool)) == 0.0


def test_ece_perfect_and_overconfident():
    # 10 images at confidence 0.8, exactly 8 right -> calibrated in that bin
    p = np.tile([0.8, 0.1, 0.1], (10, 1))
    y = np.array([0] * 8 + [1] * 2)
    assert M.ece(p, y) == pytest.approx(0.0)
    # confidence 0.99 but only half right -> ECE = 0.49
    p2 = np.tile([0.99, 0.005, 0.005], (10, 1))
    y2 = np.array([0] * 5 + [1] * 5)
    assert M.ece(p2, y2) == pytest.approx(0.49)


def test_ece_puts_confidence_one_in_last_bin():
    p = np.array([[1.0, 0.0, 0.0]])
    assert M.ece(p, np.array([0])) == pytest.approx(0.0)


def test_softmax_and_input_checks():
    p = M.softmax(np.array([[1000.0, 0.0, 0.0], [0.0, 0.0, 0.0]]))
    assert np.allclose(p.sum(1), 1) and p[0, 0] == pytest.approx(1.0)
    with pytest.raises(ValueError):
        M.accuracy(np.array([[0.5, 0.6, 0.1]]), np.array([0]))
    with pytest.raises(ValueError):
        M.accuracy(np.array([[0.5, 0.5, 0.0]]), np.array([3]))


def test_confusion_and_summary():
    p = np.array([[0.9, 0.05, 0.05], [0.2, 0.7, 0.1], [0.6, 0.3, 0.1]])
    y = np.array([0, 1, 2])
    assert M.confusion(p, y) == [[1, 0, 0], [0, 1, 0], [1, 0, 0]]
    s = M.summary(p, y)
    assert s["n"] == 3 and set(s) >= {"accuracy", "macro_auc", "nll", "brier", "ece_15_equal_width"}
