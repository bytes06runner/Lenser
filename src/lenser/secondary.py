"""Secondary families S1-S4 of the pre-registration (§5; D-094; configs/p5_secondary_v1.yaml).

None of these can support an abstract claim alone; each family is Holm-corrected within itself. Inputs are the same
validated stores the confirmatory family uses (lenser.evaluate: probabilities per (model unit, rung), information
values per (rung, measure), labels and lens ids identical on every rung), so a row is the same sealed lens everywhere.

S1  change of a metric from R0 on each other rung, per ensemble, two-sided paired bootstrap (one family per metric)
S2  top-label ECE (equal-mass bins) above its consistency-resampling noise floor, every rung, per ensemble
S3  P-3 with the prior-aware S/N; P-6 without non-linear images; P-1 at the smaller F3 severities (one family)
S4  C2's share below two further S/N thresholds on F5-fiducial
"""

from __future__ import annotations

from typing import Callable

import numpy as np

from lenser import confirmatory as C
from lenser import metrics as M
from lenser import uncertainty as U


def _accuracy(p, y) -> float:
    p, y = M._check(p, y)
    return float(np.mean(p.argmax(axis=1) == y))


METRICS: dict[str, Callable] = {"nll": M.nll, "brier": M.brier, "accuracy": _accuracy, "augrc": U.augrc,
                                "failure_auroc": U.failure_auroc}


def two_sided_change(metric: Callable, probs_ref, probs_shift, labels, n_boot: int, seed: int) -> dict:
    """metric(shift) - metric(ref) on the same images, paired bootstrap stratified by true class (the row is the
    sealed lens, the same on both rungs). Two-sided p = min(1, 2 * smaller tail), each tail counted as in §6
    ((1 + resamples on that side of 0, or undefined) / (B + 1)), so it agrees with the percentile interval."""
    if int(n_boot) < 1:
        raise ValueError("n_boot must be at least 1 (a p-value needs resamples)")
    a, b, y = C._paired(probs_ref, probs_shift, labels)
    groups = C._class_groups(y)

    def stat(i):
        return metric(b[i], y[i]) - metric(a[i], y[i])

    est = float(stat(np.arange(len(y))))
    if not np.isfinite(est):
        raise C.UndefinedStatistic("the change is undefined on the full data")
    rng = np.random.default_rng(seed)
    vals = np.empty(n_boot)
    for k in range(n_boot):
        vals[k] = stat(np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups]))
    fin = vals[np.isfinite(vals)]
    undef = n_boot - len(fin)
    if len(fin) == 0:
        raise C.UndefinedStatistic("the change is undefined in every resample")
    lower = (1 + np.sum(fin <= 0) + undef) / (n_boot + 1)
    upper = (1 + np.sum(fin >= 0) + undef) / (n_boot + 1)
    return {"estimate": est, "lo": float(np.quantile(fin, 0.025)), "hi": float(np.quantile(fin, 0.975)),
            "p_value": float(min(1.0, 2 * min(lower, upper))), "n_boot": int(n_boot), "n_undefined": int(undef),
            "seed": int(seed)}


def two_sided_change_vs_members(metric: Callable, probs_ensemble, members: list, labels, n_boot: int, seed: int) -> dict:
    """S5 for fix 2 (§5): metric(ensemble) - mean over members of metric(member), on the same images, paired bootstrap
    stratified by true class; two-sided p as in `two_sided_change`."""
    if int(n_boot) < 1:
        raise ValueError("n_boot must be at least 1 (a p-value needs resamples)")
    e = np.asarray(probs_ensemble, dtype=np.float64)
    ms = [np.asarray(m, dtype=np.float64) for m in members]
    y = np.asarray(labels).astype(int)
    if not ms or any(m.shape != e.shape for m in ms) or len(y) != len(e):
        raise ValueError("the ensemble and every member must give probabilities for the same images")
    groups = C._class_groups(y)

    def stat(i):
        return metric(e[i], y[i]) - float(np.mean([metric(m[i], y[i]) for m in ms]))

    est = float(stat(np.arange(len(y))))
    if not np.isfinite(est):
        raise C.UndefinedStatistic("the change is undefined on the full data")
    rng = np.random.default_rng(seed)
    vals = np.empty(n_boot)
    for k in range(n_boot):
        vals[k] = stat(np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups]))
    fin = vals[np.isfinite(vals)]
    undef = n_boot - len(fin)
    if len(fin) == 0:
        raise C.UndefinedStatistic("the change is undefined in every resample")
    lower = (1 + np.sum(fin <= 0) + undef) / (n_boot + 1)
    upper = (1 + np.sum(fin >= 0) + undef) / (n_boot + 1)
    return {"estimate": est, "lo": float(np.quantile(fin, 0.025)), "hi": float(np.quantile(fin, 0.975)),
            "p_value": float(min(1.0, 2 * min(lower, upper))), "n_boot": int(n_boot), "n_undefined": int(undef),
            "seed": int(seed)}


def s5_metrics(cfg: dict) -> dict[str, Callable]:
    """The S5 metrics of configs/p6_s5_v1.yaml: NLL and top-label ECE (15 equal-mass bins, §4)."""
    e = cfg["metrics"]["ece"]
    return {"nll": M.nll, "ece": lambda p, y: U.ece(p, y, n_bins=int(e["bins"]), binning=str(e["binning"]))}


def s5_family(fix: str, pairs: dict, y: np.ndarray, cfg: dict, alpha: float, labels: dict | None = None) -> list[dict]:
    """One S5 family (one fix): pairs[(unit, rung)] = (baseline probs, fixed probs) or, for fix 2,
    ("members", [member probs], ensemble probs). Two-sided, B from the config, Holm within the family."""
    metrics, B = s5_metrics(cfg), int(cfg["bootstrap_resamples"])
    rows = []
    for (u, r), pr in sorted(pairs.items()):
        for name, fn in metrics.items():
            seed = C.derive_seed("S5", fix, u, r, name)
            if isinstance(pr[0], str) and pr[0] == "members":
                rows.append(_guard(lambda: two_sided_change_vs_members(fn, pr[2], pr[1], y, B, seed),
                                   fix=fix, unit=u, rung=r, metric=name))
            else:
                rows.append(_guard(lambda: two_sided_change(fn, pr[0], pr[1], y, B, seed),
                                   fix=fix, unit=u, rung=r, metric=name))
            for lab, rs in (labels or {}).items():
                if r in rs:
                    rows[-1]["label"] = lab
    return _holm_rows(rows, alpha)


def accuracy_change(probs_ref, probs_shift, labels) -> dict:
    """S1 accuracy: change of the share of correct answers from the reference rung, exact two-sided McNemar on the
    same images (§6: "Exact McNemar for accuracy")."""
    from lenser.stats import mcnemar_exact

    a, b, y = C._paired(probs_ref, probs_shift, labels)
    ra, rb = a.argmax(axis=1) == y, b.argmax(axis=1) == y
    m = mcnemar_exact(ra, rb)
    return {"estimate": float(rb.mean() - ra.mean()), "p_value": m["p_value"], "b": m["b"], "c": m["c"],
            "test": "exact two-sided McNemar"}


def _holm_rows(rows: list[dict], alpha: float) -> list[dict]:
    from lenser.stats import holm

    adj = holm([r["p_value"] for r in rows])
    for r, a in zip(rows, adj):
        r["p_holm"] = a
        r["significant"] = bool(a < alpha)
    return rows


def _guard(fn, **row):
    try:
        return {**row, **fn()}
    except C.UndefinedStatistic as e:      # only a genuinely undefined statistic: not significant, reason kept
        return {**row, "estimate": None, "p_value": 1.0, "undefined": str(e)}


def s1(probs: dict, y: np.ndarray, units: list[str], rungs: list[str], cfg: dict, alpha: float,
       reference: str = "R0") -> dict:
    B = int(cfg["bootstrap_resamples"])
    out = {}
    for name in cfg["metrics"]:
        rows = []
        for u in units:
            for r in rungs:
                if r == reference:
                    continue
                seed = C.derive_seed("S1", name, u, r)
                if name == "accuracy":
                    rows.append(_guard(lambda: accuracy_change(probs[(u, reference)], probs[(u, r)], y),
                                       metric=name, model=u, rung=r))
                    continue
                rows.append(_guard(lambda: two_sided_change(METRICS[name], probs[(u, reference)], probs[(u, r)], y,
                                                            B, seed), metric=name, model=u, rung=r))
        out[name] = _holm_rows(rows, alpha)
    return out


def s2(probs: dict, y: np.ndarray, units: list[str], rungs: list[str], cfg: dict, alpha: float) -> list[dict]:
    bins, binning, R = int(cfg["ece_bins"]), cfg["ece_binning"], int(cfg["noise_floor_redraws"])

    def est(p, labels):
        return U.ece(p, labels, bins, binning)

    rows = []
    for u in units:
        for r in rungs:
            f = U.calibration_noise_floor(probs[(u, r)], est, n_resamples=R, seed=C.derive_seed("S2", u, r),
                                          observed_labels=y)
            rows.append({"model": u, "rung": r, "estimate": f["observed"], "floor_mean": f["floor_mean"],
                         "floor_q95": f["floor_q95"], "p_value": f["p_value"], "n_resamples": R})
    return _holm_rows(rows, alpha)


def s3_tests(family: dict, cfg: dict) -> list[dict]:
    """The 12 S3 tests as confirmatory-style test dicts (expanded per model unit), derived from the family file."""
    from lenser import evaluate as E

    base = {t["id"]: t for t in family["tests"]}
    defs = [dict(base["P-3"], id="S3:P-3_prior", better=cfg["p3_better"]),
            dict(base["P-6"], id="S3:P-6_linear")]
    defs += [dict(base["P-1"], id=f"S3:P-1_{s}", shift=s) for s in cfg["p1_shifts"]]
    return E.expand_family(dict(family, tests=defs))


def s3(family: dict, cfg: dict, probs: dict, probs_ts: dict, y: np.ndarray, lens: np.ndarray, info: dict,
       alpha: float) -> list[dict]:
    """S3 family. For P-6 without non-linear images, the information value of an image whose
    prior_nonlinearity_max is above the cut or undefined is set missing (the test then leaves it out) and the
    excluded share is reported."""
    from lenser import evaluate as E

    B = int(cfg["bootstrap_resamples"])
    rows = []
    for t in s3_tests(family, cfg):
        inf, extra = info, {}
        if t["id"] == "S3:P-6_linear":
            v = np.asarray(info[(t["rung"], t["measure"])], dtype=np.float64)
            nl = np.asarray(info[(t["rung"], cfg["p6_nonlinearity_measure"])], dtype=np.float64)
            drop = np.isfinite(v) & ~(np.isfinite(nl) & (nl <= float(cfg["p6_nonlinearity_cut"])))
            inf = dict(info)
            inf[(t["rung"], t["measure"])] = np.where(drop, np.nan, v)
            extra = {"n_excluded_nonlinear": int(drop.sum()),
                     "share_excluded_nonlinear": float(drop.sum() / max(1, np.isfinite(v).sum()))}
            in_cls = np.isin(y, [E.class_index(c) for c in t["classes"]])
            if not np.any(in_cls & np.isfinite(inf[(t["rung"], t["measure"])])):     # QA L-3: nothing left
                rows.append({"test_id": t["test_id"], "hypothesis": t["id"], "model": t["model"], "kind": t["kind"],
                             "estimate": None, "p_value": 1.0, "undefined": "no linear image left", **extra})
                continue
        row = _guard(lambda: E.run_test(t, probs, probs_ts, y, lens, inf, B), test_id=t["test_id"],
                     hypothesis=t["id"], model=t["model"], kind=t["kind"])
        rows.append({**row, **extra})
    return _holm_rows(rows, alpha)


def s4(family: dict, cfg: dict, info: dict, y: np.ndarray, alpha: float) -> list[dict]:
    from lenser import evaluate as E

    c2 = next(t for t in family["tests"] if t["id"] == "C2")
    v = np.asarray(info[(c2["rung"], c2["measure"])], dtype=np.float64)
    in_cls = y == E.class_index(c2["class"])
    keep = in_cls & np.isfinite(v)
    rows = []
    for th in cfg["thresholds"]:
        row = {"threshold": float(th), "n_missing_information": int((in_cls & ~keep).sum())}     # QA L-5
        if not keep.any():                                                                    # QA L-3
            rows.append({**row, "estimate": None, "p_value": 1.0, "undefined": "no information value"})
            continue
        r = C.share_below_test(v[keep], float(th), float(c2["null_share"]))
        rows.append({**row, **r, "estimate": r["share_below"]})
    return _holm_rows(rows, alpha)
