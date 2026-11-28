"""Stage-2 statistics (docs/preregistration_v2_draft.md §4-§5; configs/p6_stage2_v1.yaml `statistics`; D-141).

In plain words:
- every comparison is between two methods on the SAME images: the images are resampled with replacement within each
  true class (and, on the real-galaxy rungs, whole groups of images that share a source galaxy are resampled
  together, because those images are not independent), and the change in the metric is recomputed each time;
- a two-sided p-value says how often the resampled change falls on the other side of zero; Holm's procedure then
  controls the chance of any false "significant" within a family of tests;
- a "helps" or "harms" verdict also needs the same direction for at least 4 of the 5 members;
- a rung is "fixed" if the method helps there AND its worst-class Brier is clearly below 0.60 (one-sided bound).
"""

from __future__ import annotations

import numpy as np

from lenser import stage2 as S


# ------------------------------------------------------------------ resampling


class Resampler:
    """Bootstrap resamples of row indices, stratified by true class; with `clusters`, whole clusters (e.g. source
    galaxies) are drawn within each class with all their rows. The grouping is built once."""

    def __init__(self, labels, clusters=None):
        y = np.asarray(labels).astype(int)
        self.groups = []
        for c in np.unique(y):
            rows = np.flatnonzero(y == c)
            if clusters is None:
                self.groups.append(("rows", rows))
            else:
                cl = np.asarray(clusters)[rows]
                order = np.argsort(cl, kind="mergesort")
                sorted_rows, sorted_cl = rows[order], cl[order]
                starts = np.flatnonzero(np.r_[True, sorted_cl[1:] != sorted_cl[:-1]])
                self.groups.append(("clusters", np.split(sorted_rows, starts[1:])))

    def draw(self, rng) -> np.ndarray:
        out = []
        for kind, g in self.groups:
            if kind == "rows":
                out.append(g[rng.integers(0, len(g), len(g))])
            else:
                pick = rng.integers(0, len(g), len(g))
                out.append(np.concatenate([g[k] for k in pick]))
        return np.concatenate(out)


def resample_indices(labels, rng, clusters=None) -> np.ndarray:
    """One resample (see Resampler)."""
    return Resampler(labels, clusters).draw(rng)


def paired_bootstrap(stat, n_boot: int, labels, seed: int, clusters=None) -> dict:
    """stat(rows) -> change (method minus comparator) on those rows. Two-sided p from the doubled smaller tail
    (as stage 1, A2), with the observed change on all rows and a 95% percentile interval."""
    rng = np.random.default_rng(seed)
    y = np.asarray(labels)
    est = float(stat(np.arange(len(y))))
    rs = Resampler(y, clusters)
    vals = np.array([stat(rs.draw(rng)) for _ in range(int(n_boot))], dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    n = len(vals)
    lo_tail = (np.sum(vals <= 0.0) + 1) / (n + 1)
    hi_tail = (np.sum(vals >= 0.0) + 1) / (n + 1)
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return {"estimate": est, "p_value": float(min(1.0, 2 * min(lo_tail, hi_tail))), "ci95": [float(lo), float(hi)],
            "n_boot": n, "boot": vals}


def upper_bound(vals: np.ndarray, alpha: float) -> float:
    """One-sided upper (1 - alpha) percentile bound of a bootstrap distribution."""
    return float(np.percentile(vals, 100 * (1 - alpha)))


def holm(pvals: list[float], alpha: float) -> list[bool]:
    """Holm's step-down procedure at level alpha: which hypotheses are rejected."""
    order = np.argsort(pvals)
    m, rej = len(pvals), [False] * len(pvals)
    for k, i in enumerate(order):
        if pvals[i] <= alpha / (m - k):
            rej[i] = True
        else:
            break
    return rej


# ------------------------------------------------------------------ metric changes


def wcb_change(p_method, p_comp, labels):
    """rows -> worst-class Brier(method) - worst-class Brier(comparator) on those rows."""
    bm, bc = S.brier_per_image(p_method, labels), S.brier_per_image(p_comp, labels)
    y = np.asarray(labels).astype(int)

    def stat(rows):
        yy = y[rows]
        cls = np.unique(yy)
        return (max(bm[rows][yy == c].mean() for c in cls) - max(bc[rows][yy == c].mean() for c in cls))

    return stat


def wcb_of(p, labels):
    b, y = S.brier_per_image(p, labels), np.asarray(labels).astype(int)

    def stat(rows):
        yy = y[rows]
        return max(b[rows][yy == c].mean() for c in np.unique(yy))

    return stat


def augrc_tied(probs, labels, confidence) -> float:
    """AUGRC (lenser.uncertainty.augrc) with tied confidences resolved by their EXPECTATION over random orders (D-148):
    within each block of equal confidences the error indicators are replaced by the block's error rate. AUGRC is
    linear in the ordered error indicators, so this is the exact expected value; without ties it equals augrc.
    Without this rule a saturated score (every image ranked above every reference image) would be ordered by the
    input order, which is by class."""
    p, y = np.asarray(probs), np.asarray(labels).astype(int)
    c = np.asarray(confidence, np.float64)
    wrong = (p.argmax(axis=1) != y).astype(np.float64)
    order = np.argsort(-c, kind="mergesort")
    cs, es = c[order], wrong[order]
    starts = np.flatnonzero(np.r_[True, cs[1:] != cs[:-1]])
    sizes = np.diff(np.r_[starts, len(es)])
    es = np.repeat(np.add.reduceat(es, starts) / sizes, sizes)
    return float(np.mean(np.cumsum(es) / len(es)))


def augrc_change(probs, labels, conf_method, conf_comp):
    """rows -> AUGRC(method's confidence) - AUGRC(comparator's confidence), same probabilities (M1 vs softmax),
    ties by expectation (augrc_tied)."""
    p, y = np.asarray(probs), np.asarray(labels).astype(int)
    a, b = np.asarray(conf_method, float), np.asarray(conf_comp, float)

    def stat(rows):
        return augrc_tied(p[rows], y[rows], a[rows]) - augrc_tied(p[rows], y[rows], b[rows])

    return stat


def seed_rule(member_changes: list[float], sign: int, k: int = 4) -> bool:
    """At least k of the members' changes have the given sign (-1: method lower, +1: method higher)."""
    return int(sum(np.sign(c) == sign for c in member_changes)) >= k


# ------------------------------------------------------------------ verdicts


def label_row(test: dict, member_changes: list[float], alpha_holm_rejected: bool, fixed: bool, k: int = 4,
              min_effect: float = 0.0) -> str:
    """'fixes' | 'helps' | 'harms' | 'negligible change' | 'no detectable effect' for one (method, architecture, rung).
    A significant change smaller than `min_effect` in size (D-151) is 'negligible change', in either direction."""
    for sign, label in ((-1, "fixes" if fixed else "helps"), (+1, "harms")):
        if alpha_holm_rejected and np.sign(test["estimate"]) == sign and seed_rule(member_changes, sign, k):
            return label if abs(test["estimate"]) >= min_effect else "negligible change"
    return "no detectable effect"


def family_verdict(row_labels: dict, factor_families: dict) -> dict:
    """A factor family is fixed if a strict majority of its severities are labelled 'fixes' (a 2-rung family needs
    both, a 1-rung family its one rung)."""
    out = {}
    for fam, rungs in factor_families.items():
        n = sum(row_labels.get(r) == "fixes" for r in rungs)
        out[fam] = {"n_fixed": n, "n_rungs": len(rungs), "fixed": n > len(rungs) / 2}
    return out


def r0_noninferior(d_wcb_boot: np.ndarray, d_acc_boot: np.ndarray, max_wcb: float, max_acc_drop: float) -> dict:
    """ONE-sided upper 95% bounds of the R0 worst-class-Brier increase and of the accuracy drop under the margins."""
    ub_wcb = upper_bound(d_wcb_boot, 0.05)
    ub_drop = upper_bound(-np.asarray(d_acc_boot), 0.05)
    return {"wcb_increase_upper95": ub_wcb, "accuracy_drop_upper95": ub_drop,
            "noninferior": bool(ub_wcb < max_wcb and ub_drop < max_acc_drop)}
