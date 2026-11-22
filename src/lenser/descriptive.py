"""Descriptive analyses of pre-registration §4 and §7 (D-107): no hypothesis test, no Holm correction.

- selective_rows       selective accuracy and realised coverage at the threshold frozen on R0 VALIDATION (§4; re-audit
                       L9: never the rung's own 80% coverage)
- worst_group          per class x Einstein-radius tercile on an F3 rung (terciles from that rung's own radii, §7.2)
- flip_rows            share of lenses whose predicted class changes between R0 and a shifted rung (§7.3)
- ideal_observer_rows  the two-class ceiling Phi(S/N / 2) beside the model's two-class accuracy (§4)
- blind_floor_rows     the lensing-blind logistic floor on every rung, beside the models' accuracy (§7.1)
- bootstrap_interval   class-stratified percentile interval for a descriptive number (§6: 2,000 resamples)

Every function takes plain arrays in the canonical sealed row order (lenser.evaluate.load_sealed_rung) and returns
JSON-ready dicts; undefined values are None (lenser.evaluate._defined).
"""

from __future__ import annotations

from typing import Callable

import numpy as np

from lenser import confirmatory as C


def _defined(x) -> float | None:
    x = float(x)
    return x if np.isfinite(x) else None


def _probs(p, y=None):
    p = np.asarray(p, dtype=np.float64)
    if p.ndim != 2 or p.shape[1] != 3 or not np.all(np.isfinite(p)):
        raise ValueError("probabilities must be a finite (n, 3) array")
    if y is not None and len(np.asarray(y)) != len(p):
        raise ValueError("one label per row is needed")
    return p


def bootstrap_interval(stat: Callable[[np.ndarray], float], labels, n_boot: int, seed: int,
                       level: float = 0.95) -> dict:
    """Percentile interval of stat(rows) over resamples stratified by true class (the row is the sealed lens, §6).
    Resamples where the statistic is undefined are dropped and counted."""
    y = np.asarray(labels)
    if int(n_boot) < 1:
        raise ValueError("n_boot must be at least 1")
    groups = [np.flatnonzero(y == c) for c in np.unique(y)]
    rng = np.random.default_rng(seed)
    vals = np.array([stat(np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups]))
                     for _ in range(int(n_boot))], dtype=np.float64)
    fin = vals[np.isfinite(vals)]
    lo, hi = (np.quantile(fin, [(1 - level) / 2, (1 + level) / 2]) if len(fin) else (np.nan, np.nan))
    return {"low": _defined(lo), "high": _defined(hi), "level": level, "resamples": int(n_boot),
            "undefined_resamples": int(n_boot - len(fin))}


# ------------------------------------------------------------------ abstention at the frozen threshold (§4, L9)


def frozen_threshold(val_probs, coverage: float) -> float:
    """The confidence threshold that keeps `coverage` of the R0 VALIDATION images (frozen with the models)."""
    return C.coverage_threshold(_probs(val_probs).max(axis=1), coverage)


def selective_rows(probs_by_rung: dict, labels, threshold: float) -> dict:
    """rung -> realised coverage and selective accuracy at the frozen threshold."""
    y = np.asarray(labels).astype(int)
    return {r: {k: _defined(v) for k, v in C.selective_at_threshold(_probs(p, y), y, threshold).items()}
            for r, p in probs_by_rung.items()}


# ------------------------------------------------------------------ worst group (§7.2)


def worst_group(probs, labels, theta_e, n_groups: int = 3) -> dict:
    """Per (true class, Einstein-radius group) accuracy and per (predicted class, group) gap, with the worst group
    (lowest accuracy). Groups are quantiles of this rung's own recorded Einstein radii."""
    p, y = _probs(probs, labels), np.asarray(labels).astype(int)
    t = np.asarray(theta_e, dtype=np.float64)
    if t.shape != y.shape:
        raise ValueError("one Einstein radius per row is needed")
    g = C.quantile_groups(t, n_groups)
    rows = C.group_table(p, y, g)
    for r in rows:
        r["gap"] = _defined(r["gap"])
        m = g == r["group"]
        r["theta_e_range"] = [float(t[m].min()), float(t[m].max())]
    worst = min(rows, key=lambda r: (r["accuracy"], r["class"], r["group"]))
    return {"rows": rows, "worst": {"class": worst["class"], "group": worst["group"], "accuracy": worst["accuracy"]},
            "overall_accuracy": float(np.mean(p.argmax(axis=1) == y))}


# ------------------------------------------------------------------ paired flips (§7.3)


def flip_rows(probs_ref, probs_shift, labels) -> dict:
    """Share of lenses whose predicted class differs between the reference rung and the shifted rung, overall and per
    true class, with how many of the flips go from right to wrong and from wrong to right."""
    a, b = _probs(probs_ref), _probs(probs_shift)
    y = np.asarray(labels).astype(int)
    if a.shape != b.shape or len(y) != len(a):
        raise ValueError("paired rows must match")
    pa, pb = a.argmax(axis=1), b.argmax(axis=1)
    flip = pa != pb
    out = {"share": float(flip.mean()), "n": int(len(y)),
           "right_to_wrong": int(np.sum(flip & (pa == y) & (pb != y))),
           "wrong_to_right": int(np.sum(flip & (pa != y) & (pb == y))), "per_class": {}}
    for c in np.unique(y):
        m = y == c
        out["per_class"][int(c)] = float(flip[m].mean())
    return out


# ------------------------------------------------------------------ ideal-observer ceiling (§4)


def ideal_observer_rows(probs, labels, snr, cls: int, nonlinearity=None, nonlinear_cut: float = 1.0) -> dict:
    """The two-class question 'class `cls` or no substructure' on the lenses with an information value.

    The ceiling is the mean over those class-`cls` lenses of Phi(S/N / 2) (equal priors, known template, Gaussian
    noise; lenser.information.ideal_observer_accuracy). The model's two-class accuracy is computed on the same
    class-`cls` lenses together with the no-substructure lenses of the same indices (equal numbers, equal priors), and,
    for reference, on all images of the two classes. `nonlinearity` (prior_nonlinearity_max per row): the share above
    `nonlinear_cut` is reported, where the linear ceiling is approximate (§4)."""
    from lenser.information import ideal_observer_accuracy

    p, y = _probs(probs, labels), np.asarray(labels).astype(int)
    s = np.asarray(snr, dtype=np.float64)
    if s.shape != y.shape:
        raise ValueError("one information value per row is needed")
    if cls == 0:
        raise ValueError("cls must be a substructure class")
    n = int(np.sum(y == 0))
    if int(np.sum(y == cls)) != n:
        raise ValueError("the rung must hold equal numbers of each class (canonical sealed order)")
    rows_c = np.flatnonzero(y == cls)
    rows_0 = np.flatnonzero(y == 0)
    have = np.isfinite(s[rows_c])
    k_c = rows_c[have]
    k_0 = rows_0[have]                     # the no-substructure lenses with the same indices (row i of each class)
    out = {"class": int(cls), "n_with_information": int(have.sum()), "n_class": n,
           "two_class_accuracy_all": C.two_class_accuracy(p, y, 0, cls)}
    if not have.any():
        return {**out, "ceiling": None, "two_class_accuracy": None, "snr_median": None, "share_nonlinear": None}
    rows = np.concatenate([k_0, k_c])
    out.update(ceiling=float(np.mean(ideal_observer_accuracy(s[k_c]))),
               two_class_accuracy=C.two_class_accuracy(p[rows], y[rows], 0, cls),
               snr_median=float(np.median(s[k_c])))
    if nonlinearity is not None:
        # an undefined value counts as non-linear, as in the plan's own definition (§5 S3; QA D107 M1)
        nl = np.asarray(nonlinearity, dtype=np.float64)[k_c]
        out["share_nonlinear"] = float(np.mean(~(nl <= nonlinear_cut)))
        out["n_nonlinearity_undefined"] = int(np.sum(~np.isfinite(nl)))
    else:
        out["share_nonlinear"] = None
    return out


# ------------------------------------------------------------------ the lensing-blind floor (§7.1)


def blind_floor_rows(model: dict, features_by_rung: dict, labels, n_boot: int, seed_of: Callable[[str], int]) -> dict:
    """rung -> accuracy (with a class-stratified bootstrap interval), NLL and per-class recall of the lensing-blind
    logistic model (C.fit_logistic on the R0 training statistics). Chance is 1/3."""
    from lenser.metrics import nll

    y = np.asarray(labels).astype(int)
    out = {}
    for r, F in features_by_rung.items():
        p = C.predict_logistic(model, F)
        if len(p) != len(y):
            raise ValueError(f"{r}: one feature row per image is needed")
        correct = (p.argmax(axis=1) == y).astype(float)
        out[r] = {"accuracy": float(correct.mean()), "nll": float(nll(p, y)),
                  "recall": {int(c): float(correct[y == c].mean()) for c in np.unique(y)},
                  "accuracy_interval": bootstrap_interval(lambda i: correct[i].mean(), y, n_boot, seed_of(r))}
    return out
