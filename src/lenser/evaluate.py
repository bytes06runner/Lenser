"""Evaluate the pre-registered confirmatory family (WP5 of docs/P4_build_plan.md; pre-registration §5-§6; D-060, D-061).

The family is a config file (configs/prereg_family_v1.yaml). `expand_family` turns it into the list of tests (one per
model unit where `per_model` is true), `validate_inputs` checks every array before anything is computed, and
`run_family` computes every test from

  probs[(model, rung)]              (n, 3) ensemble probabilities on a sealed rung, rows in the canonical sealed order
  probs_ts[(model, rung)]           the same after temperature scaling: ONE temperature fitted on the ensemble's R0
                                    validation log-probabilities (pre-registration §5 P-5, §8 item 2)
  rung_index[rung]                  {"labels": (n,), "lens": (n,)} read from the sealed sidecars (load_sealed_rung);
                                    must be identical on every rung (same lenses in the same rows)
  info[(rung, measure)]             (n,) per-image information-limit values, NaN where not computed
  probs_seeds[(model, seed, rung)]  optional: each member's probabilities (and probs_ts_seeds with its own
                                    temperature) for the robustness rule

Only lenser.confirmatory.UndefinedStatistic turns a test into "not supported" (p = 1); any other error is a bug and
stops the run. Holm's correction is applied over the whole family (lenser.stats.holm).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from lenser import confirmatory as C
from lenser.sim.deeplense_like import CLASSES

KINDS = {"share_below": ("rung", "class", "measure", "threshold", "null_share"),
         "shortcut_collapse": ("reference", "shift", "class"),
         "gap_difference": ("reference", "shift", "class", "versus"),
         "auc_difference": ("rungs", "classes", "better", "worse"),
         "gap_change": ("reference", "shift", "class"),
         "gap_positive_temperature_scaled": ("rung", "class")}
MEASURES = ("snr_oracle", "snr_linear", "snr_refit", "snr_prior", "snr_prior_los_infl")


def class_index(name: str) -> int:
    if name not in CLASSES:
        raise ValueError(f"unknown class {name!r}; choose from {CLASSES}")
    return CLASSES.index(name)


def expand_family(family: dict) -> list[dict]:
    """One entry per test; per-model hypotheses are repeated for every model unit, in the config's order. Checks the
    fields each kind needs, class and measure names."""
    tests = []
    for t in family["tests"]:
        if t.get("kind") not in KINDS:
            raise ValueError(f"unknown test kind {t.get('kind')!r}")
        missing = [k for k in KINDS[t["kind"]] if k not in t]
        if missing:
            raise ValueError(f"test {t.get('id')}: missing fields {missing}")
        for k in ("class", "versus"):
            if k in t:
                class_index(t[k])
        for c in t.get("classes", []):
            class_index(c)
        for k in ("measure", "better", "worse"):
            if k in t and t[k] not in MEASURES:
                raise ValueError(f"test {t['id']}: unknown measure {t[k]!r}")
        if t.get("per_model", False):
            tests += [{**t, "model": m, "test_id": f"{t['id']}:{m}"} for m in family["model_units"]]
        else:
            tests.append({**t, "model": None, "test_id": t["id"]})
    ids = [t["test_id"] for t in tests]
    if len(set(ids)) != len(ids):
        raise ValueError("test ids must be unique")
    return tests


def family_rungs(family: dict) -> set[str]:
    out = set()
    for t in family["tests"]:
        out.update(t[k] for k in ("reference", "shift", "rung") if k in t)
        out.update(t.get("rungs", []))
    return out


def holm_levels(m: int, alpha: float) -> list[float]:
    """Holm's step-down thresholds alpha / (m - k), k = 0..m-1."""
    return [alpha / (m - k) for k in range(m)]


# ------------------------------------------------------------------ loading a sealed rung in canonical order


def load_sealed_rung(set_dir, cfg: dict) -> dict:
    """Images, labels and lens ids of an OPENED sealed rung (call lenser.seal.open_sealed_set first), in the canonical
    order: classes in CLASSES order, blocks by start index. Labels come from the block file names, lens ids from the
    sidecar parameters (class, index), so a rung whose rows are out of order cannot pass validate_inputs."""
    from lenser import ladder as L

    d = Path(set_dir)
    X, labels, lens = [], [], []
    for c, start, stop in L.blocks(int(cfg["n_per_class"]), int(cfg["block"]), len(CLASSES)):
        x = np.load(d / f"images_{CLASSES[c]}_{start:06d}.npy", allow_pickle=False)
        meta = json.loads((d / f"block_{CLASSES[c]}_{start:06d}.json").read_text())["meta"]
        if len(meta) != len(x) or [m["index"] for m in meta] != list(range(start, stop)):
            raise ValueError(f"{d}: block {CLASSES[c]} {start} is not in canonical order")
        X.append(x)
        labels += [c] * len(x)
        lens += [c * 10**9 + m["index"] for m in meta]
    return {"images": np.concatenate(X), "labels": np.asarray(labels), "lens": np.asarray(lens)}


# ------------------------------------------------------------------ validation


def validate_inputs(family: dict, probs: dict, probs_ts: dict, rung_index: dict, info: dict) -> np.ndarray:
    """Every array the family needs exists, has the right shape and holds valid probabilities; every rung has the same
    labels and lens ids in the same rows. Returns the common labels. Raises ValueError (a bug, never 'not supported')."""
    rungs = family_rungs(family)
    missing = sorted(rungs - set(rung_index))
    if missing:
        raise ValueError(f"no rung index for {missing}")
    ref = rung_index[sorted(rungs)[0]]
    y, lens = np.asarray(ref["labels"]).astype(int), np.asarray(ref["lens"])
    for r in rungs:
        if not (np.array_equal(rung_index[r]["labels"], y) and np.array_equal(rung_index[r]["lens"], lens)):
            raise ValueError(f"rung {r}: rows are not the same lenses in the same order")
    n = len(y)
    for t in expand_family(family):
        need_rungs = [t[k] for k in ("reference", "shift", "rung") if k in t] + list(t.get("rungs", []))
        if t["model"] is not None:
            store = probs_ts if t["kind"] == "gap_positive_temperature_scaled" else probs
            for r in need_rungs:
                p = store.get((t["model"], r))
                if p is None:
                    raise ValueError(f"{t['test_id']}: no probabilities for ({t['model']}, {r})")
                p = np.asarray(p)
                if p.shape != (n, len(CLASSES)) or not np.all(np.isfinite(p)) or np.any(p < 0) \
                        or not np.allclose(p.sum(axis=1), 1.0, atol=1e-6):
                    raise ValueError(f"{t['test_id']}: invalid probabilities for ({t['model']}, {r})")
        for k in ("measure", "better", "worse"):
            if k in t:
                for r in need_rungs:
                    v = info.get((r, t[k]))
                    if v is None or np.asarray(v).shape != (n,):
                        raise ValueError(f"{t['test_id']}: information values ({r}, {t[k]}) missing or wrong shape")
    return y


# ------------------------------------------------------------------ the tests


def run_test(t: dict, probs: dict, probs_ts: dict, y: np.ndarray, lens: np.ndarray, info: dict, n_boot: int) -> dict:
    """One confirmatory test: estimate and one-sided p-value (and its parts)."""
    seed = C.derive_seed(t["test_id"], "prereg_family")
    kind, m = t["kind"], t.get("model")
    if kind == "share_below":
        rows = y == class_index(t["class"])
        v = np.asarray(info[(t["rung"], t["measure"])], dtype=np.float64)[rows]
        ok = np.isfinite(v)
        r = C.share_below_test(v[ok], float(t["threshold"]), float(t["null_share"]))
        return {"estimate": r["share_below"], "p_value": r["p_value"], "n": r["n"],
                "n_missing_information": int((~ok).sum())}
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
        a_all, b_all, ok_all, st_all, cl_all, missing = [], [], [], [], [], 0
        for rung in t["rungs"]:
            a = np.asarray(info[(rung, t["better"])], dtype=np.float64)
            b = np.asarray(info[(rung, t["worse"])], dtype=np.float64)
            correct = probs[(m, rung)].argmax(axis=1) == y
            in_cls = np.isin(y, classes)
            keep = in_cls & np.isfinite(a) & np.isfinite(b)
            missing += int((in_cls & ~keep).sum())
            a_all.append(a[keep]); b_all.append(b[keep]); ok_all.append(correct[keep])
            st_all.append(y[keep]); cl_all.append(lens[keep])
        r = C.auc_difference_test(np.concatenate(a_all), np.concatenate(b_all), np.concatenate(ok_all),
                                  np.concatenate(st_all), np.concatenate(cl_all), n_boot, seed)
        return {**{k: r[k] for k in ("estimate", "lo", "hi", "p_value", "n_undefined")},
                "n_rows": int(sum(len(x) for x in a_all)), "n_missing_information": missing}
    raise ValueError(kind)


def effect_holds(t: dict, res: dict) -> bool:
    """The direction of the hypothesis on point estimates (used per seed by the robustness rule)."""
    if res.get("estimate") is None:
        return False
    if t["kind"] == "shortcut_collapse":
        a = res["accuracy_part"]
        return bool(a["accuracy_shift"] < a["accuracy_ref"] and res["estimate"] > 0)
    if t["kind"] == "share_below":
        return bool(res["estimate"] > float(t["null_share"]))
    return bool(res["estimate"] > 0)


def run_family(family: dict, probs: dict, probs_ts: dict, rung_index: dict, info: dict, n_boot: int | None = None,
               probs_seeds: dict | None = None, probs_ts_seeds: dict | None = None) -> dict:
    """All tests, Holm-adjusted over the whole family, plus the robustness rule when per-seed probabilities are given
    (pre-registration §6: a supported model hypothesis is called ROBUST only if its effect has the hypothesised
    direction in at least `robustness.share_of_seeds` of the members; with 5 seeds that is 4 of 5, with 3 seeds 3 of
    3; C2 involves no model and is not subject to it)."""
    from lenser.stats import holm

    y = validate_inputs(family, probs, probs_ts, rung_index, info)
    lens = np.asarray(rung_index[sorted(family_rungs(family))[0]]["lens"])
    tests = expand_family(family)
    B = int(n_boot if n_boot is not None else family["bootstrap_resamples"])
    rows = []
    for t in tests:
        try:
            out = run_test(t, probs, probs_ts, y, lens, info, B)
        except C.UndefinedStatistic as e:      # only a genuinely undefined statistic; any other error stops the run
            out = {"estimate": None, "p_value": 1.0, "undefined": str(e)}
        rows.append({"test_id": t["test_id"], "hypothesis": t["id"], "model": t["model"], "kind": t["kind"], **out})
    adj = holm([r["p_value"] for r in rows])
    alpha = float(family["alpha"])
    share = float(family["robustness"]["share_of_seeds"])
    for t, r, a in zip(tests, rows, adj):
        r["p_holm"] = a
        r["supported"] = bool(a < alpha)
        if t["model"] is not None and probs_seeds is not None:
            seeds = sorted({s for (m, s, _) in probs_seeds if m == t["model"]})
            holds = []
            for s in seeds:
                ps = {(t["model"], rr): probs_seeds[(t["model"], s, rr)] for (m, ss, rr) in probs_seeds
                      if m == t["model"] and ss == s}
                pts = {(t["model"], rr): (probs_ts_seeds or {})[(t["model"], s, rr)] for (m, ss, rr) in
                       (probs_ts_seeds or {}) if m == t["model"] and ss == s}
                try:
                    holds.append(effect_holds(t, run_test(t, ps, pts, y, lens, info, 1)))
                except C.UndefinedStatistic:
                    holds.append(False)
            r["seeds_with_effect"] = int(sum(holds))
            r["n_seeds"] = len(seeds)
            r["robust"] = bool(r["supported"] and len(seeds) > 0 and sum(holds) >= share * len(seeds) - 1e-9)
    return {"family": family["name"], "alpha": alpha, "n_tests": len(rows), "bootstrap_resamples": B,
            "holm_levels": holm_levels(len(rows), alpha), "tests": rows}
