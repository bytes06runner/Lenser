"""Classification metrics from predicted probabilities (pure numpy; P3, primer section 4).

All functions take `probs` (n x K, rows sum to 1) and integer `labels` (n,).
In P3 these are *descriptive* (in-distribution baseline). The calibration estimator used for
the study's claims (binning, bins, debiasing) is fixed later in the P4 pre-registration.
"""

from __future__ import annotations

import numpy as np


def _check(probs: np.ndarray, labels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    probs = np.asarray(probs, dtype=np.float64)
    labels = np.asarray(labels).astype(int)
    if probs.ndim != 2 or labels.shape != (probs.shape[0],):
        raise ValueError("probs must be (n, K) and labels (n,)")
    if np.any(labels < 0) or np.any(labels >= probs.shape[1]):
        raise ValueError("labels out of range")
    if np.any(probs < 0) or not np.all(np.isfinite(probs)):
        raise ValueError("probabilities must be finite and non-negative")
    if not np.allclose(probs.sum(axis=1), 1.0, atol=1e-4):
        raise ValueError("probability rows must sum to 1")
    return probs, labels


def softmax(logits: np.ndarray) -> np.ndarray:
    z = np.asarray(logits, dtype=np.float64)
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def accuracy(probs, labels) -> float:
    p, y = _check(probs, labels)
    return float(np.mean(p.argmax(axis=1) == y))


def nll(probs, labels, eps: float = 1e-12) -> float:
    """Mean negative log-likelihood of the true class (natural log)."""
    p, y = _check(probs, labels)
    return float(-np.mean(np.log(np.clip(p[np.arange(len(y)), y], eps, 1.0))))


def brier(probs, labels) -> float:
    """Multi-class Brier score: mean over images of the squared error summed over classes."""
    p, y = _check(probs, labels)
    onehot = np.eye(p.shape[1])[y]
    return float(np.mean(np.sum((p - onehot) ** 2, axis=1)))


def binary_auc(scores: np.ndarray, positive: np.ndarray) -> float:
    """Area under the ROC curve = P(score of a random positive > score of a random negative),
    ties counted as 1/2 (Mann-Whitney U with average ranks)."""
    scores = np.asarray(scores, dtype=np.float64)
    positive = np.asarray(positive, dtype=bool)
    n_pos, n_neg = int(positive.sum()), int((~positive).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    order = np.argsort(scores, kind="mergesort")
    ranks = np.empty(len(scores), dtype=np.float64)
    sorted_scores = scores[order]
    i = 0
    while i < len(scores):  # average ranks over ties
        j = i
        while j + 1 < len(scores) and sorted_scores[j + 1] == sorted_scores[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2.0 + 1.0
        i = j + 1
    u = ranks[positive].sum() - n_pos * (n_pos + 1) / 2.0
    return float(u / (n_pos * n_neg))


def auc_one_vs_rest(probs, labels) -> list[float]:
    p, y = _check(probs, labels)
    return [binary_auc(p[:, k], y == k) for k in range(p.shape[1])]


def macro_auc(probs, labels) -> float:
    return float(np.nanmean(auc_one_vs_rest(probs, labels)))


def ece(probs, labels, n_bins: int = 15) -> float:
    """Top-label expected calibration error with equal-width confidence bins (primer 4.3).

    Bin edges: [0, 1/n_bins, ..., 1]; a confidence equal to an edge goes to the upper bin,
    except 1.0, which goes to the last bin.
    """
    p, y = _check(probs, labels)
    conf = p.max(axis=1)
    correct = (p.argmax(axis=1) == y).astype(float)
    bins = np.minimum((conf * n_bins).astype(int), n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        m = bins == b
        if m.any():
            total += m.mean() * abs(correct[m].mean() - conf[m].mean())
    return float(total)


def confusion(probs, labels) -> list[list[int]]:
    p, y = _check(probs, labels)
    k = p.shape[1]
    cm = np.zeros((k, k), dtype=int)
    np.add.at(cm, (y, p.argmax(axis=1)), 1)
    return cm.tolist()


def summary(probs, labels) -> dict:
    return {
        "n": int(len(labels)),
        "accuracy": accuracy(probs, labels),
        "macro_auc": macro_auc(probs, labels),
        "auc_one_vs_rest": auc_one_vs_rest(probs, labels),
        "nll": nll(probs, labels),
        "brier": brier(probs, labels),
        "ece_15_equal_width": ece(probs, labels, 15),
        "confusion": confusion(probs, labels),
    }
