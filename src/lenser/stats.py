"""Statistics for comparing models on the SAME test images (pure numpy; candidates for the P4 plan).

- `bootstrap_ci`: percentile bootstrap interval of any statistic of the test set. Resampling whole
  images keeps the pairing when the statistic compares two models on the same images (paired bootstrap).
- `mcnemar_exact`: exact McNemar test for two classifiers' correctness on the same images.
- `holm`: Holm's step-down correction when several tests are made together.

A bootstrap over images measures test-set sampling noise only. Seed-to-seed (training) noise is
separate: report the spread over seeds, or resample seeds as well.
"""

from __future__ import annotations

import math
from typing import Callable

import numpy as np


def bootstrap_ci(stat: Callable[[np.ndarray], float], n: int, n_boot: int = 2000, level: float = 0.95,
                 seed: int = 0, strata: np.ndarray | None = None) -> dict:
    """Percentile bootstrap. `stat(idx)` computes the statistic on the images `idx` (with repeats).

    strata: optional (n,) labels; resampling is then done within each stratum (e.g. per true class),
    which keeps the class balance of every resample equal to the test set's.
    """
    rng = np.random.default_rng(seed)
    groups = [np.arange(n)] if strata is None else [np.flatnonzero(strata == s) for s in np.unique(strata)]
    values = np.empty(n_boot)
    for b in range(n_boot):
        idx = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])
        values[b] = stat(idx)
    alpha = (1.0 - level) / 2.0
    return {"estimate": float(stat(np.arange(n))), "lo": float(np.quantile(values, alpha)),
            "hi": float(np.quantile(values, 1.0 - alpha)), "level": level, "n_boot": n_boot, "seed": seed}


def mcnemar_exact(correct_a, correct_b) -> dict:
    """Exact two-sided McNemar test. b = images only A gets right, c = images only B gets right.
    Under the null (equal accuracy) b ~ Binomial(b + c, 1/2). p = min(1, 2 * P(X <= min(b, c)))."""
    a = np.asarray(correct_a, dtype=bool)
    bb = np.asarray(correct_b, dtype=bool)
    if a.shape != bb.shape:
        raise ValueError("inputs must have the same shape")
    b, c = int((a & ~bb).sum()), int((~a & bb).sum())
    n, k = b + c, min(b, c)
    if n == 0:
        return {"b": b, "c": c, "p_value": 1.0}
    log_terms = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - n * math.log(2.0)
                 for i in range(k + 1)]
    m = max(log_terms)
    tail = math.exp(m) * sum(math.exp(t - m) for t in log_terms)
    return {"b": b, "c": c, "p_value": float(min(1.0, 2.0 * tail))}


def holm(p_values: list[float]) -> list[float]:
    """Holm-adjusted p-values (same order as the input). Controls the family-wise error rate."""
    m = len(p_values)
    order = sorted(range(m), key=lambda i: p_values[i])
    adjusted, running = [0.0] * m, 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p_values[i]))
        adjusted[i] = running
    return adjusted
