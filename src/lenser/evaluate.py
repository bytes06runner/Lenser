"""Evaluate the pre-registered confirmatory family (WP5 of docs/P4_build_plan.md; pre-registration §5-§6; D-060).

The family is a config file (configs/prereg_family_v1.yaml). `expand_family` turns it into the list of tests (one per
model unit where `per_model` is true), and `run_family` computes every test from

  probs[(model, rung)]              (n, 3) probabilities on a sealed rung, rows in the sealed order
  probs_ts[(model, rung)]           the same after temperature scaling fitted on R0 validation (for P-5)
  labels                            (n,) true classes, identical on every rung (same lenses)
  info[(rung, measure)]             (n,) per-image information-limit values, NaN where not computed

Row i is the same sealed lens on every rung (pairing), so row indices are the lens ids for the cluster bootstrap.
Resampling seeds are derived from the test id and model name (lenser.confirmatory.derive_seed). Holm's correction is
applied over the whole family (lenser.stats.holm). Nothing here opens sealed data or loads models: callers must do
that through lenser.seal.open_sealed_set and frozen_model_path.
"""

from __future__ import annotations

import numpy as np

from lenser import confirmatory as C
from lenser.sim.deeplense_like import CLASSES

KINDS = ("share_below", "shortcut_collapse", "gap_difference", "auc_difference", "gap_change",
         "gap_positive_temperature_scaled")


def class_index(name: str) -> int:
    if name not in CLASSES:
        raise ValueError(f"unknown class {name!r}; choose from {CLASSES}")
    return CLASSES.index(name)


def expand_family(family: dict) -> list[dict]:
    """One entry per test; per-model hypotheses are repeated for every model unit, in the config's order."""
    tests = []
    for t in family["tests"]:
        if t["kind"] not in KINDS:
            raise ValueError(f"unknown test kind {t['kind']!r}")
        if t.get("per_model", False):
            tests += [{**t, "model": m, "test_id": f"{t['id']}:{m}"} for m in family["model_units"]]
        else:
            tests.append({**t, "model": None, "test_id": t["id"]})
    ids = [t["test_id"] for t in tests]
    if len(set(ids)) != len(ids):
        raise ValueError("test ids must be unique")
    return tests


def family_rungs(family: dict) -> set[str]:
    """Every ladder rung the family needs (checked against the ladder config)."""
    out = set()
    for t in family["tests"]:
        out.update(r for k in ("reference", "shift", "rung") if k in t for r in [t[k]])
        out.update(t.get("rungs", []))
    return out


def holm_levels(m: int, alpha: float) -> list[float]:
    """Holm's step-down thresholds alpha / (m - k), k = 0..m-1 (the smallest p-value is compared with alpha / m)."""
    return [alpha / (m - k) for k in range(m)]


def run_test(t: dict, probs: dict, probs_ts: dict, labels: np.ndarray, info: dict, n_boot: int) -> dict:
    """One confirmatory test; returns its estimate and one-sided p-value (and the parts it is made of)."""
    y = np.asarray(labels).astype(int)
    seed = C.derive_seed(t["test_id"], "prereg_family")
    kind, m = t["kind"], t.get("model")
    if kind == "share_below":
        v = np.asarray(info[(t["rung"], t["measure"])], dtype=np.float64)[y == class_index(t["class"])]
        v = v[np.isfinite(v)]
        r = C.share_below_test(v, float(t["threshold"]), float(t["null_share"]))
        return {"estimate": r["share_below"], "p_value": r["p_value"], "n": r["n"]}
    if kind == "shortcut_collapse":
        c = class_index(t["class"])
        a = C.accuracy_drop_test(probs[(m, t["reference"])], probs[(m, t["shift"])], y, c)
        g = C.gap_change_test(probs[(m, t["reference"])], probs[(m, t["shift"])], y, c, n_boot, seed)
        return {"estimate": g["estimate"], "p_value": C.intersection_union(a["p_value"], g["p_value"]),
                "accuracy_part": a, "gap_part": {k: g[k] for k in ("estimate", "lo", "hi", "p_value", "n_undefined")}}
    if kind == "gap_difference":
        r = C.gap_change_difference_test(probs[(m, t["reference"])], probs[(m, t["shift"])], y,
                                         class_index(t["class"]), class_index(t["versus"]), n_boot, seed)
        return {k: r[k] for k in ("estimate", "lo", "hi", "p_value", "n_undefined")}
    if kind == "gap_change":
        r = C.gap_change_test(probs[(m, t["reference"])], probs[(m, t["shift"])], y, class_index(t["class"]),
                              n_boot, seed)
        return {k: r[k] for k in ("estimate", "lo", "hi", "p_value", "n_undefined")}
    if kind == "gap_positive_temperature_scaled":
        r = C.gap_positive_test(probs_ts[(m, t["rung"])], y, class_index(t["class"]), n_boot, seed)
        return {k: r[k] for k in ("estimate", "lo", "hi", "p_value", "n_undefined")}
    if kind == "auc_difference":
        classes = [class_index(c) for c in t["classes"]]
        a_all, b_all, ok_all, st_all, cl_all = [], [], [], [], []
        for rung in t["rungs"]:
            a = np.asarray(info[(rung, t["better"])], dtype=np.float64)
            b = np.asarray(info[(rung, t["worse"])], dtype=np.float64)
            correct = probs[(m, rung)].argmax(axis=1) == y
            keep = np.isin(y, classes) & np.isfinite(a) & np.isfinite(b)
            a_all.append(a[keep]); b_all.append(b[keep]); ok_all.append(correct[keep])
            st_all.append(y[keep]); cl_all.append(np.flatnonzero(keep))         # row index = lens id
        r = C.auc_difference_test(np.concatenate(a_all), np.concatenate(b_all), np.concatenate(ok_all),
                                  np.concatenate(st_all), np.concatenate(cl_all), n_boot, seed)
        return {k: r[k] for k in ("estimate", "lo", "hi", "p_value", "n_undefined")}
    raise ValueError(kind)


def run_family(family: dict, probs: dict, probs_ts: dict, labels: np.ndarray, info: dict,
               n_boot: int | None = None) -> dict:
    """All tests, Holm-adjusted over the whole family. Returns per-test results and the decisions."""
    from lenser.stats import holm

    tests = expand_family(family)
    B = int(n_boot if n_boot is not None else family["bootstrap_resamples"])
    rows = []
    for t in tests:
        try:
            out = run_test(t, probs, probs_ts, labels, info, B)
        except ValueError as e:
            # pre-registration §6: a test whose statistic is undefined on the data (e.g. no image predicted as the
            # class in any resample) counts as NOT supported, p = 1; the reason is reported (D-060)
            out = {"estimate": None, "p_value": 1.0, "undefined": str(e)}
        rows.append({"test_id": t["test_id"], "hypothesis": t["id"], "model": t["model"], "kind": t["kind"], **out})
    adj = holm([r["p_value"] for r in rows])
    alpha = float(family["alpha"])
    for r, a in zip(rows, adj):
        r["p_holm"] = a
        r["supported"] = bool(a < alpha)
    return {"family": family["name"], "alpha": alpha, "n_tests": len(rows), "bootstrap_resamples": B,
            "holm_levels": holm_levels(len(rows), alpha), "tests": rows}
