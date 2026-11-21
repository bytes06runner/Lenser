"""Statistics for the confirmatory tests and shortcut controls of the P4 pre-registration (draft v2 §4-§7;
WP4 of docs/P4_build_plan.md; decision D-052).

Conventions: `probs` (n, K) rows summing to 1, `labels` (n,) int. Two arrays of probabilities "on the same images"
are PAIRED: row i of both belongs to the same sealed lens (rung re-renders share seeds), so differences between
rungs are resampled image by image. Every resampling seed is derived from names (`derive_seed`), never typed.

Hypotheses are one-sided ("the effect is larger than zero"). A bootstrap p-value here is
(1 + #{resampled estimate <= 0 or undefined}) / (B + 1): the share of resamples that do not show the effect. Its smallest
possible value is 1 / (B + 1), so B must be large enough for the smallest Holm level in use (checked by the
family script, WP5).

Contents
- derive_seed                       resampling seeds from names
- confidence_gap                    G_c = mean max probability - share correct, over images PREDICTED as class c
- gap_change_test                   P-1 (gap part), P-4: G_c(shift) - G_c(reference) > 0, paired bootstrap
- gap_change_difference_test        P-2: [G_a(shift) - G_a(ref)] - [G_b(shift) - G_b(ref)] > 0
- gap_positive_test                 P-5: G_c > 0 on one rung
- accuracy_drop_test                P-1 (accuracy part): exact one-sided McNemar on the paired images
- intersection_union                P-1: both parts must hold; p = the larger p-value
- auc, auc_difference_test          P-3: does one per-image score predict correctness better than another?
                                    (resamples whole lenses across rungs: cluster bootstrap)
- two_class_accuracy                model accuracy on "a or b?", beside the ideal-observer ceiling
- share_below_test                  C2: is the share of values below a threshold larger than a given share?
- coverage_threshold, selective_at_threshold   abstention threshold frozen on R0 validation
- group_table, quantile_groups, paired_flip_share    shortcut controls (worst group, flips)
- image_statistics, logistic_loss, fit_logistic, predict_logistic   the lensing-blind floor
"""

from __future__ import annotations

import hashlib
import math
from typing import Callable

import numpy as np

from lenser.metrics import _check

# ------------------------------------------------------------------ seeds and one-sided bootstrap


class UndefinedStatistic(ValueError):
    """The statistic cannot be computed on these data (e.g. no image is predicted as the class). Only this error may
    turn a confirmatory test into "not supported"; any other error is a bug and must stop the run (QA of WP5)."""


def derive_seed(*names) -> int:
    """A 63-bit seed from the names of what is being resampled (model, rung, test): different tests get unrelated
    streams, and the same test always gets the same stream."""
    text = "\x1f".join(str(n) for n in names)
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big") >> 1


def _bootstrap(stat: Callable[[np.ndarray], float], groups: list[np.ndarray], n_boot: int, seed: int,
               level: float = 0.95, members: list[np.ndarray] | None = None) -> dict:
    """Percentile bootstrap of `stat(idx)` with a one-sided p-value for stat > 0.

    `groups` are strata; inside each, UNITS are resampled with replacement. Without `members` a unit is one row.
    With `members`, unit u stands for the rows members[u] (e.g. every rung of one sealed lens), so rows that share
    a lens are resampled together and their dependence is kept (cluster bootstrap; QA of WP4).

    p-value = (1 + #{resamples not showing the effect}) / (B + 1), where a resample whose statistic is undefined
    (NaN) counts as not showing the effect (conservative; QA of WP4). The interval uses the defined resamples."""
    if n_boot < 0:
        raise ValueError("n_boot must be at least 0")
    if any(len(g) == 0 for g in groups):
        raise ValueError("every resampling group needs at least one unit")
    rows = (lambda units: units) if members is None else (lambda units: np.concatenate([members[u] for u in units]))
    rng = np.random.default_rng(seed)
    estimate = float(stat(rows(np.concatenate(groups))))
    if n_boot == 0:     # point estimate only (the per-seed robustness rule); never used for a reported p-value
        return {"estimate": estimate, "lo": float("nan"), "hi": float("nan"), "p_value": float("nan"),
                "n_boot": 0, "n_undefined": 0, "seed": int(seed), "level": level}
    values = np.empty(n_boot)
    for b in range(n_boot):
        values[b] = stat(rows(np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])))
    finite = values[np.isfinite(values)]
    if len(finite) == 0:
        raise UndefinedStatistic("the statistic is undefined in every resample")
    alpha = (1.0 - level) / 2.0
    not_shown = int(np.sum(finite <= 0)) + (n_boot - len(finite))
    return {"estimate": estimate, "lo": float(np.quantile(finite, alpha)), "hi": float(np.quantile(finite, 1 - alpha)),
            "p_value": float((1 + not_shown) / (n_boot + 1)), "n_boot": int(n_boot),
            "n_undefined": int(n_boot - len(finite)), "seed": int(seed), "level": level}


# ------------------------------------------------------------------ the class-conditional confidence gap


def confidence_gap(probs, labels, cls: int) -> float:
    """G_c = mean confidence minus accuracy over the images PREDICTED as class c (pre-registration §4, D-053).
    Positive: when the model says "c", it is more sure than it is right. NaN if no image is predicted as c.

    Why the predicted class and not the true class: for a perfectly calibrated model,
    P(true = c | prediction = c, probabilities) = max probability, so this gap is zero in expectation on every
    rung. Averaging over images of TRUE class c instead selects on the outcome and gives a non-zero gap even for a
    perfectly calibrated model (found by tests/test_confirmatory.py while building WP4)."""
    p, y = _check(probs, labels)
    m = p.argmax(axis=1) == cls
    if not m.any():
        return float("nan")
    return float(p[m].max(axis=1).mean() - np.mean(y[m] == cls))


def _finite_estimate(r: dict) -> dict:
    if not np.isfinite(r["estimate"]):
        raise UndefinedStatistic("the statistic is undefined on the full data (no image predicted as the class)")
    return r


def _paired(probs_ref, probs_shift, labels):
    a, y = _check(probs_ref, labels)
    b, y2 = _check(probs_shift, labels)
    if a.shape != b.shape:
        raise ValueError("paired probability arrays must have the same shape")
    return a, b, y


def _class_groups(y: np.ndarray) -> list[np.ndarray]:
    """Resampling strata: all images, within each true class (keeps the class balance of the sealed set)."""
    return [np.flatnonzero(y == c) for c in np.unique(y)]


def gap_change_test(probs_ref, probs_shift, labels, cls: int, n_boot: int, seed: int) -> dict:
    """H1: G_cls(shift) - G_cls(ref) > 0. Paired bootstrap over ALL images (stratified by true class), because the
    set of images predicted as `cls` is itself random and differs between the two rungs."""
    a, b, y = _paired(probs_ref, probs_shift, labels)
    return _finite_estimate(_bootstrap(lambda i: confidence_gap(b[i], y[i], cls) - confidence_gap(a[i], y[i], cls),
                                       _class_groups(y), n_boot, seed))


def gap_change_difference_test(probs_ref, probs_shift, labels, cls_a: int, cls_b: int, n_boot: int, seed: int) -> dict:
    """H1: [G_a(shift) - G_a(ref)] - [G_b(shift) - G_b(ref)] > 0 (P-2), same resampling as gap_change_test."""
    a, b, y = _paired(probs_ref, probs_shift, labels)

    def stat(i):
        return ((confidence_gap(b[i], y[i], cls_a) - confidence_gap(a[i], y[i], cls_a))
                - (confidence_gap(b[i], y[i], cls_b) - confidence_gap(a[i], y[i], cls_b)))
    return _finite_estimate(_bootstrap(stat, _class_groups(y), n_boot, seed))


def gap_positive_test(probs, labels, cls: int, n_boot: int, seed: int) -> dict:
    """H1: G_cls > 0 on one rung (P-5, after temperature scaling)."""
    p, y = _check(probs, labels)
    return _finite_estimate(_bootstrap(lambda i: confidence_gap(p[i], y[i], cls), _class_groups(y), n_boot, seed))


# ------------------------------------------------------------------ exact one-sided tests


def binomial_upper_tail(k: int, n: int, p: float = 0.5) -> float:
    """P(X >= k) for X ~ Binomial(n, p), exact (log-space sum)."""
    if not 0 <= k <= n + 1 or not 0.0 < p < 1.0:
        raise ValueError("need 0 <= k <= n + 1 and 0 < p < 1")
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    logs = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p)
            + (n - i) * math.log1p(-p) for i in range(k, n + 1)]
    m = max(logs)
    return float(min(1.0, math.exp(m) * sum(math.exp(t - m) for t in logs)))


def accuracy_drop_test(probs_ref, probs_shift, labels, cls: int) -> dict:
    """H1: accuracy on images of true class `cls` is lower on the shifted rung than on the reference (exact
    one-sided McNemar). b = images right on the reference and wrong after the shift; c = the opposite.
    Under the null b ~ Binomial(b + c, 1/2); p = P(X >= b)."""
    a, s, y = _paired(probs_ref, probs_shift, labels)
    m = y == cls
    if not m.any():
        raise UndefinedStatistic(f"no image of true class {cls}")
    ra, rs = a[m].argmax(axis=1) == cls, s[m].argmax(axis=1) == cls
    b, c = int((ra & ~rs).sum()), int((~ra & rs).sum())
    p = 1.0 if b + c == 0 else binomial_upper_tail(b, b + c, 0.5)
    return {"b": b, "c": c, "accuracy_ref": float(ra.mean()), "accuracy_shift": float(rs.mean()), "p_value": p}


def intersection_union(*p_values: float) -> float:
    """p-value of 'all of these effects hold' (intersection-union test): the largest component p-value."""
    if not p_values:
        raise ValueError("need at least one p-value")
    return float(max(p_values))


def share_below_test(values, threshold: float, null_share: float = 0.5) -> dict:
    """H1: the share of `values` below `threshold` is larger than `null_share` (exact binomial; C2)."""
    v = np.asarray(values, dtype=np.float64)
    if v.ndim != 1 or len(v) == 0 or not np.all(np.isfinite(v)):
        raise ValueError("values must be a non-empty 1-D array of finite numbers")
    k = int(np.sum(v < threshold))
    return {"n": int(len(v)), "n_below": k, "share_below": k / len(v),
            "p_value": binomial_upper_tail(k, len(v), null_share)}


# ------------------------------------------------------------------ AUC of a score as a predictor of correctness


def auc(score, positive) -> float:
    """Probability that a random positive has a higher score than a random negative (ties count one half):
    the Mann-Whitney form of the ROC AUC. NaN if either group is empty."""
    s = np.asarray(score, dtype=np.float64)
    pos = np.asarray(positive, dtype=bool)
    if s.shape != pos.shape or s.ndim != 1:
        raise ValueError("score and positive must be 1-D arrays of the same length")
    if not np.all(np.isfinite(s)):
        raise ValueError("scores must be finite")
    n1, n0 = int(pos.sum()), int((~pos).sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s))
    sorted_s = s[order]
    start = np.flatnonzero(np.r_[True, sorted_s[1:] != sorted_s[:-1]])
    stop = np.r_[start[1:], len(s)]
    # average rank of each run of tied scores, assigned without a Python loop (QA 2026-11-21 D092-D096 M-5);
    # the same arithmetic as the former loop, so the values are identical
    group = np.cumsum(np.r_[True, sorted_s[1:] != sorted_s[:-1]]) - 1
    ranks[order] = ((start + stop - 1) / 2.0 + 1.0)[group]
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def auc_difference_test(score_a, score_b, correct, strata, clusters, n_boot: int, seed: int) -> dict:
    """H1: AUC(score_a predicts correctness) - AUC(score_b predicts correctness) > 0 (P-3), on the same rows.

    Rows are (lens, rung) pairs pooled over several rungs. The same sealed lens appears on every rung, so rows are
    NOT independent: `clusters` gives each row its lens id and whole lenses (all their rungs) are resampled together,
    within `strata` (the lens's true class, constant across rungs). Resampling rows independently would make the
    interval too narrow (QA of WP4). Undefined resamples (all right or all wrong) count as no effect."""
    a, b = np.asarray(score_a, float), np.asarray(score_b, float)
    c, st, cl = np.asarray(correct, bool), np.asarray(strata), np.asarray(clusters)
    if not (a.shape == b.shape == c.shape == st.shape == cl.shape):
        raise ValueError("all inputs must have the same shape")
    ids, inverse = np.unique(cl, return_inverse=True)
    members = [np.flatnonzero(inverse == u) for u in range(len(ids))]
    unit_stratum = []
    for m in members:
        s = np.unique(st[m])
        if len(s) != 1:
            raise ValueError("every cluster (lens) must lie in exactly one stratum (its true class)")
        unit_stratum.append(s[0])
    unit_stratum = np.asarray(unit_stratum)
    groups = [np.flatnonzero(unit_stratum == g) for g in np.unique(unit_stratum)]
    return _bootstrap(lambda i: auc(a[i], c[i]) - auc(b[i], c[i]), groups, n_boot, seed, members=members)


# ------------------------------------------------------------------ abstention at a frozen threshold


def coverage_threshold(confidence, coverage: float) -> float:
    """Confidence threshold that keeps `coverage` of the images: the smallest confidence among the
    ceil(coverage * n) most confident ones. Fitted on R0 VALIDATION and frozen with the models."""
    c = np.asarray(confidence, dtype=np.float64)
    if c.ndim != 1 or len(c) == 0 or not np.all(np.isfinite(c)):
        raise ValueError("confidence must be a non-empty 1-D array of finite numbers")
    if not 0.0 < coverage <= 1.0:
        raise ValueError("coverage must be in (0, 1]")
    c = np.sort(c)[::-1]
    k = int(np.ceil(round(coverage * len(c), 9)))          # round first: 0.07 * 100 is 7.000000000000001
    return float(c[k - 1])


def selective_at_threshold(probs, labels, threshold: float) -> dict:
    """Answer only images with confidence >= threshold: realised coverage and accuracy on the answered ones."""
    p, y = _check(probs, labels)
    conf = p.max(axis=1)
    keep = conf >= threshold
    return {"coverage": float(keep.mean()),
            "selective_accuracy": float(np.mean(p[keep].argmax(axis=1) == y[keep])) if keep.any() else float("nan")}


# ------------------------------------------------------------------ worst group and paired flips (shortcut controls)


def quantile_groups(values, n_groups: int) -> np.ndarray:
    """Group index 0..n_groups-1 by the values' own ranks (e.g. Einstein-radius terciles of the rung). Equal values
    always share a group (average ranks, as the equal-mass calibration bins), so heavy ties give unequal groups;
    the counts are reported by group_table."""
    from lenser.uncertainty import _bins_equal_mass

    v = np.asarray(values, dtype=np.float64)
    if n_groups < 1:
        raise ValueError("n_groups must be at least 1")
    if v.ndim != 1 or len(v) == 0 or not np.all(np.isfinite(v)):
        raise ValueError("values must be a non-empty 1-D array of finite numbers")
    return _bins_equal_mass(v, n_groups)


def group_table(probs, labels, groups) -> list[dict]:
    """Per (class, group): accuracy (recall) over images of that TRUE class, and the confidence gap over images
    PREDICTED as that class (as in confidence_gap). The worst group is the row with the lowest accuracy."""
    p, y = _check(probs, labels)
    g = np.asarray(groups)
    if g.shape != y.shape:
        raise ValueError("groups must have one entry per image")
    pred = p.argmax(axis=1)
    rows = []
    for c in np.unique(y):
        for k in np.unique(g):
            m = (y == c) & (g == k)
            if m.any():
                in_group = g == k
                rows.append({"class": int(c), "group": k.item() if hasattr(k, "item") else k, "n": int(m.sum()),
                             "accuracy": float(np.mean(pred[m] == c)),
                             "n_predicted": int(np.sum(in_group & (pred == c))),
                             "gap": confidence_gap(p[in_group], y[in_group], int(c))})
    return rows


def two_class_accuracy(probs, labels, cls_a: int, cls_b: int) -> float:
    """Accuracy on the two-class question 'a or b?' over images whose true class is a or b, choosing the larger of
    the two predicted probabilities (the model's three-class output renormalised over the two classes). Compared
    with the ideal-observer ceiling lenser.information.ideal_observer_accuracy (pre-registration §4)."""
    p, y = _check(probs, labels)
    m = (y == cls_a) | (y == cls_b)
    if not m.any():
        raise ValueError("no images of either class")
    pick = np.where(p[m, cls_a] >= p[m, cls_b], cls_a, cls_b)
    return float(np.mean(pick == y[m]))


def paired_flip_share(probs_a, probs_b) -> float:
    """Share of paired images whose predicted class differs between two rungs."""
    a, b = np.asarray(probs_a, float), np.asarray(probs_b, float)
    if a.shape != b.shape:
        raise ValueError("paired arrays must have the same shape")
    return float(np.mean(a.argmax(axis=1) != b.argmax(axis=1)))


# ------------------------------------------------------------------ the lensing-blind floor


def _moments(img: np.ndarray):
    n = img.shape[0]
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float64)
    w = np.clip(img, 0.0, None)
    tot = w.sum()
    if tot <= 0:
        return 0.0, 0.0, 0.0, (n - 1) / 2.0, (n - 1) / 2.0
    cx, cy = (w * xx).sum() / tot, (w * yy).sum() / tot
    ixx = (w * (xx - cx) ** 2).sum() / tot
    iyy = (w * (yy - cy) ** 2).sum() / tot
    ixy = (w * (xx - cx) * (yy - cy)).sum() / tot
    return ixx, iyy, ixy, cx, cy


def _feature(img: np.ndarray, name: str, options: dict) -> list[float]:
    n = img.shape[0]
    c0 = (n - 1) / 2.0
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float64)
    r = np.hypot(xx - c0, yy - c0)
    w = np.clip(img, 0.0, None)
    if name == "total_flux":
        return [float(img.sum())]
    if name == "peak_flux":
        return [float(img.max())]
    if name == "ring_radius":            # light-weighted rms distance from the image centre (lens centre), pixels
        return [float(np.sqrt((w * r ** 2).sum() / w.sum())) if w.sum() > 0 else 0.0]
    if name == "light_ellipticity":
        ixx, iyy, ixy, _, _ = _moments(img)
        den = ixx + iyy
        return [float(np.hypot(ixx - iyy, 2 * ixy) / den) if den > 0 else 0.0]
    if name == "pixel_quantiles":
        return [float(q) for q in np.quantile(img, options["levels"])]
    if name == "radial_profile":         # mean brightness in equal-width rings out to the half-width
        edges = np.linspace(0.0, c0, int(options["bins"]) + 1)
        k = np.digitize(r, edges) - 1
        return [float(img[k == i].mean()) if np.any(k == i) else 0.0 for i in range(int(options["bins"]))]
    raise ValueError(f"unknown image statistic {name!r}")


def image_statistics(images, spec: dict) -> np.ndarray:
    """Feature matrix (n, d) of scalar image statistics with no spatial lensing model. `spec` maps statistic names
    to their options and comes from a committed config (pre-registration §7); its order fixes the columns."""
    imgs = np.asarray(images, dtype=np.float64)
    if imgs.ndim != 3 or imgs.shape[1] != imgs.shape[2]:
        raise ValueError("images must be (n, N, N)")
    return np.array([[v for name, opt in spec.items() for v in _feature(im, name, opt or {})] for im in imgs])


def logistic_loss(theta: np.ndarray, Z: np.ndarray, Y: np.ndarray, l2: float) -> tuple[float, np.ndarray]:
    """Mean multinomial negative log-likelihood + (l2 / 2) ||W||^2 and its gradient. theta = [W (d x k) flat, c (k)];
    Z standardised features (n, d); Y one-hot labels (n, k)."""
    n, d = Z.shape
    k = Y.shape[1]
    W, c = theta[: d * k].reshape(d, k), theta[d * k:]
    logits = Z @ W + c
    logits -= logits.max(axis=1, keepdims=True)
    P = np.exp(logits)
    P /= P.sum(axis=1, keepdims=True)
    val = -np.mean(np.log(np.clip((P * Y).sum(axis=1), 1e-300, None))) + 0.5 * l2 * np.sum(W ** 2)
    G = (P - Y) / n
    return float(val), np.concatenate([(Z.T @ G + l2 * W).ravel(), G.sum(axis=0)])


def fit_logistic(X, y, l2: float, n_classes: int | None = None) -> dict:
    """Multinomial logistic regression with an L2 penalty `l2` on the weights (not the intercepts), on
    standardised features, by L-BFGS. Returns a model dict usable by predict_logistic."""
    from scipy.optimize import minimize

    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y).astype(int)
    if X.ndim != 2 or y.shape != (X.shape[0],):
        raise ValueError("X must be (n, d) and y (n,)")
    if l2 < 0:
        raise ValueError("l2 must be >= 0")
    if not np.all(np.isfinite(X)):
        raise ValueError("features must be finite")
    k = int(n_classes or y.max() + 1)
    mu, sd = X.mean(axis=0), X.std(axis=0)
    sd = np.where(sd > 0, sd, 1.0)
    Z = (X - mu) / sd
    d = Z.shape[1]
    Y = np.eye(k)[y]
    res = minimize(logistic_loss, np.zeros(d * k + k), args=(Z, Y, l2), jac=True, method="L-BFGS-B")
    return {"W": res.x[: d * k].reshape(d, k), "c": res.x[d * k:], "mu": mu, "sd": sd,
            "converged": bool(res.success), "n_iter": int(res.nit)}


def predict_logistic(model: dict, X) -> np.ndarray:
    Z = (np.asarray(X, dtype=np.float64) - model["mu"]) / model["sd"]
    logits = Z @ model["W"] + model["c"]
    logits -= logits.max(axis=1, keepdims=True)
    P = np.exp(logits)
    return P / P.sum(axis=1, keepdims=True)
