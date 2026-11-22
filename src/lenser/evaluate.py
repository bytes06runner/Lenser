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

Every array in probs, probs_ts, info and the per-seed stores is a `Rows` (values + the lens id of every row), and
`run_family` refuses any whose lens ids differ from the rung index: a permuted or mis-joined array cannot enter a
paired test silently (code QA 2026-11-21, Q2). `rows_from_rung` and `information_vectors` build them.

Only lenser.confirmatory.UndefinedStatistic turns a test into "not supported" (p = 1); any other error is a bug and
stops the run. Holm's correction is applied over the whole family (lenser.stats.holm).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from lenser import confirmatory as C
from lenser.sim.deeplense_like import CLASSES

KINDS = {"share_below": ("rung", "class", "measure", "threshold", "null_share"),
         "shortcut_collapse": ("reference", "shift", "class"),
         "gap_difference": ("reference", "shift", "class", "versus"),
         "auc_difference": ("rungs", "classes", "better", "worse"),
         "gap_change": ("reference", "shift", "class"),
         "gap_positive_temperature_scaled": ("rung", "class"),
         "information_vs_confidence": ("rung", "classes", "measure")}
MEASURES = ("snr_oracle", "snr_linear", "snr_refit", "snr_prior", "snr_prior_los_infl")


@dataclass(frozen=True)
class Rows:
    """Per-row values (probabilities (n, 3) or information values (n,)) with the sealed lens id of every row."""
    values: np.ndarray
    lens: np.ndarray


def rows_from_rung(values, rung_data: dict) -> Rows:
    """Values computed on the images of `load_sealed_rung(...)`, in the same row order."""
    v = np.asarray(values)
    if len(v) != len(rung_data["lens"]):
        raise ValueError("values and rung rows differ in length")
    return Rows(v, np.asarray(rung_data["lens"]))


def _unwrap(store: dict | None, lens: np.ndarray, what: str) -> dict:
    out = {}
    for k, v in (store or {}).items():
        if not isinstance(v, Rows):
            raise ValueError(f"{what}[{k}]: must be a Rows (values with lens ids), got {type(v).__name__}")
        if not np.array_equal(np.asarray(v.lens), lens):
            raise ValueError(f"{what}[{k}]: rows are not the sealed lenses in the canonical order")
        out[k] = np.asarray(v.values)
    return out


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


def load_sealed_rung(set_dir, cfg: dict, opened: dict, meta_keys: tuple[str, ...] = ()) -> dict:
    """Images, labels and lens ids of a sealed rung, in the canonical order: classes in CLASSES order, blocks by start
    index. Labels come from the block file names, lens ids from the sidecar parameters (class, index). With
    `meta_keys`, also "meta": {key: array} of those recorded per-image parameters (e.g. theta_E for the worst-group
    table, D-107), read from the same hash-checked sidecar files.

    `opened` must be what lenser.seal.open_sealed_set returned for THIS folder: the folder's SEAL.json must equal the
    seal that was verified against the tags, and every file read is hashed again and must match it (code QA
    2026-11-21, Q1: before, the loader read any folder with no seal or tag check)."""
    from lenser import ladder as L
    from lenser.hashing import file_sha256

    d = Path(set_dir)
    if not isinstance(opened, dict) or "seal" not in opened or "frozen_models" not in opened:
        raise ValueError("pass the result of lenser.seal.open_sealed_set(set_dir, repo_root)")
    seal = json.loads((d / "SEAL.json").read_text())
    if seal != opened["seal"]:
        raise ValueError(f"{d}: SEAL.json is not the seal that was opened (wrong folder?)")
    files = seal["files"]

    def _read(name: str) -> Path:
        p = d / name
        if name not in files or file_sha256(p) != files[name]:
            raise ValueError(f"{d}: {name} is missing from the seal or differs from it")
        return p

    X, labels, lens = [], [], []
    extra = {k: [] for k in meta_keys}
    for c, start, stop in L.blocks(int(cfg["n_per_class"]), int(cfg["block"]), len(CLASSES)):
        x = np.load(_read(f"images_{CLASSES[c]}_{start:06d}.npy"), allow_pickle=False)
        meta = json.loads(_read(f"block_{CLASSES[c]}_{start:06d}.json").read_text())["meta"]
        if len(meta) != len(x) or [m["index"] for m in meta] != list(range(start, stop)):
            raise ValueError(f"{d}: block {CLASSES[c]} {start} is not in canonical order")
        X.append(x)
        labels += [c] * len(x)
        lens += [c * 10**9 + m["index"] for m in meta]
        for k in meta_keys:
            if any(k not in m for m in meta):
                raise ValueError(f"{d}: block {CLASSES[c]} {start} does not record {k!r} for every image")
            extra[k] += [m[k] for m in meta]
    out = {"images": np.concatenate(X), "labels": np.asarray(labels), "lens": np.asarray(lens)}
    if meta_keys:
        out["meta"] = {k: np.asarray(v) for k, v in extra.items()}
    return out


# ------------------------------------------------------------------ information values per row (code QA Q3)


def _defined(x: float) -> float | None:
    """A descriptive value that is undefined (an AUC of a group with no errors or no successes) is written as None:
    results files refuse NaN (D-085 check L-5)."""
    return None if not np.isfinite(x) else float(x)


def lens_ids(n_per_class: int) -> np.ndarray:
    """Canonical lens ids of a sealed rung (class c, index i) -> c * 10**9 + i, rows in CLASSES order."""
    return np.concatenate([c * 10**9 + np.arange(n_per_class) for c in range(len(CLASSES))])


def _class_files_identical(seal: dict, seal_r0: dict, cls: str) -> bool:
    keys = sorted(k for k in seal_r0["files"] if k.startswith(f"images_{cls}_"))
    return bool(keys) and all(seal["files"].get(k) == seal_r0["files"][k] for k in keys)


def information_vectors(info_docs: list[dict], seals: dict, rungs: list[str], measures: list[str],
                        n_per_class: int, base_seed: int, split_id: int,
                        ladder_rungs: list[str] | None = None) -> tuple[dict, dict]:
    """Per-row information values for every (rung, measure), as Rows in the canonical sealed order.

    info_docs: results of scripts/p3_information.py on the sealed lenses (configs/p4_info_sealed_v1_*.yaml); each
    variant name is a ladder rung, and its config's base_seed and split_id must be the ladder's, so image i of class c
    in the information run is sealed image i of class c. Values of the first k images of a class fill rows
    c * n + 0..k-1; images not computed stay NaN (the pre-stated subsets of §4).
    seals: rung -> SEAL.json content. A class that no information run covers on a rung takes R0's values ONLY if its
    sealed image files on that rung are byte-identical to R0's (the pre-registration's rule, checked from the seal
    hashes, not assumed); otherwise its rows stay NaN. no_sub rows are always NaN.
    ladder_rungs: every rung name an information run may contain (default: `rungs`). Vectors are built for `rungs`
    only, so a run that also covers rungs no test uses is accepted (QA 2026-11-21 H-1); seals are needed for `rungs`.
    Returns (info, report): info[(rung, measure)] = Rows; report lists, per rung and class, where values came from.
    """
    from lenser.oracle import SUBSTRUCTURE_CLASSES

    found: dict[tuple[str, str], dict] = {}
    for doc in info_docs:
        cfg = doc["provenance"]["config"]
        if int(cfg["base_seed"]) != int(base_seed) or int(cfg["split_id"]) != int(split_id):
            raise ValueError(f"information run {cfg.get('name')}: base_seed/split_id differ from the ladder's")
        if int(cfg["n_per_class"]) > n_per_class:
            raise ValueError(f"information run {cfg.get('name')}: more images per class than the sealed rung")
        for rung, v in doc["results"]["variants"].items():
            if rung not in (ladder_rungs if ladder_rungs is not None else rungs):
                raise ValueError(f"information run {cfg.get('name')}: variant {rung!r} is not a rung of the ladder")
            for cls, c in v["classes"].items():
                for meas, vals in c["per_image"].items():
                    if len(vals) != int(cfg["n_per_class"]):
                        raise ValueError(f"information run {cfg.get('name')}: {rung}/{cls}/{meas} has {len(vals)} "
                                         f"values, expected {cfg['n_per_class']}")
                if (rung, cls) in found:
                    raise ValueError(f"information values for ({rung}, {cls}) appear in two runs")
                found[(rung, cls)] = c
    if "R0" not in rungs or any(("R0", c) not in found for c in SUBSTRUCTURE_CLASSES):
        raise ValueError("R0 information values for every substructure class are required")
    ids = lens_ids(n_per_class)
    info, report = {}, {}
    for rung in rungs:
        for cls in SUBSTRUCTURE_CLASSES:
            if (rung, cls) in found:
                report[(rung, cls)] = "computed"
            elif _class_files_identical(seals[rung], seals["R0"], cls):
                report[(rung, cls)] = "R0 (sealed images byte-identical)"
            else:
                report[(rung, cls)] = "missing"
        for m in measures:
            vec = np.full(len(ids), np.nan)
            for cls in SUBSTRUCTURE_CLASSES:
                src = report[(rung, cls)]
                if src == "missing":
                    continue
                c = found[(rung, cls)] if src == "computed" else found[("R0", cls)]
                vals = np.array([np.nan if x is None else x for x in c["per_image"][m]], dtype=np.float64)
                k = CLASSES.index(cls)
                vec[k * n_per_class: k * n_per_class + len(vals)] = vals
            info[(rung, m)] = Rows(vec, ids)
    return info, {f"{r}/{c}": s for (r, c), s in report.items()}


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
    if kind == "information_vs_confidence":
        # P-6 (D-083): on one rung, over images of the given true classes with a computed information value, does the
        # per-image information limit predict the ensemble's correctness better than the ensemble's own confidence?
        classes = [class_index(c) for c in t["classes"]]
        p = probs[(m, t["rung"])]
        v = np.asarray(info[(t["rung"], t["measure"])], dtype=np.float64)
        in_cls = np.isin(y, classes)
        keep = in_cls & np.isfinite(v)
        conf, correct = p.max(axis=1), p.argmax(axis=1) == y
        r = C.auc_difference_test(v[keep], conf[keep], correct[keep], y[keep], lens[keep], n_boot, seed)
        return {**{k: r[k] for k in ("estimate", "lo", "hi", "p_value", "n_undefined")},
                "n_rows": int(keep.sum()), "n_missing_information": int((in_cls & ~keep).sum()),
                "auc_information": _defined(C.auc(v[keep], correct[keep])), "auc_confidence": _defined(C.auc(conf[keep], correct[keep])),
                # descriptive, per true class: is a positive result driven by one class only? (re-check 2026-11-21)
                "per_class": {CLASSES[c]: {"auc_information": _defined(C.auc(v[keep & (y == c)], correct[keep & (y == c)])),
                                           "auc_confidence": _defined(C.auc(conf[keep & (y == c)], correct[keep & (y == c)])),
                                           "n": int((keep & (y == c)).sum())} for c in classes}}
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
               probs_seeds: dict | None = None, probs_ts_seeds: dict | None = None,
               allow_fewer_resamples: bool = False) -> dict:
    """All tests, Holm-adjusted over the whole family, plus the robustness rule when per-seed probabilities are given
    (pre-registration §6: a supported model hypothesis is called ROBUST only if its effect has the hypothesised
    direction in at least `robustness.share_of_seeds` of the members; with 5 seeds that is 4 of 5, with 3 seeds 3 of
    3; C2 involves no model and is not subject to it)."""
    from lenser.stats import holm

    registered = int(family["bootstrap_resamples"])
    B = int(n_boot if n_boot is not None else registered)
    if B < registered and not allow_fewer_resamples:
        raise ValueError(f"n_boot={B} is below the registered {registered} (allow_fewer_resamples is for tests only)")
    rungs = family_rungs(family)
    missing = sorted(rungs - set(rung_index))
    if missing:
        raise ValueError(f"no rung index for {missing}")
    lens = np.asarray(rung_index[sorted(rungs)[0]]["lens"])
    probs, probs_ts, info = (_unwrap(probs, lens, "probs"), _unwrap(probs_ts, lens, "probs_ts"),
                             _unwrap(info, lens, "info"))
    probs_seeds, probs_ts_seeds = _unwrap(probs_seeds, lens, "probs_seeds"), _unwrap(probs_ts_seeds, lens, "probs_ts_seeds")
    y = validate_inputs(family, probs, probs_ts, rung_index, info)
    tests = expand_family(family)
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
        if t["model"] is not None and probs_seeds:
            seeds = sorted({s for (m, s, _) in probs_seeds if m == t["model"]})
            holds, per_seed = [], []
            for s in seeds:
                ps = {(t["model"], rr): probs_seeds[(t["model"], s, rr)] for (m, ss, rr) in probs_seeds
                      if m == t["model"] and ss == s}
                pts = {(t["model"], rr): (probs_ts_seeds or {})[(t["model"], s, rr)] for (m, ss, rr) in
                       (probs_ts_seeds or {}) if m == t["model"] and ss == s}
                try:      # point estimates only (n_boot=0): no resample can turn a seed's effect into "no effect" (Q4)
                    rs = run_test(t, ps, pts, y, lens, info, 0)
                    holds.append(effect_holds(t, rs))
                    per_seed.append({"seed": int(s), "estimate": rs.get("estimate"), "effect": holds[-1],
                                     **({"accuracy_change": rs["accuracy_part"]["accuracy_shift"]
                                         - rs["accuracy_part"]["accuracy_ref"]} if "accuracy_part" in rs else {})})
                except C.UndefinedStatistic as e:
                    holds.append(False)
                    per_seed.append({"seed": int(s), "estimate": None, "effect": False, "undefined": str(e)})
            r["per_seed"] = per_seed      # §6: every result for the ensemble AND for each seed (QA 2026-11-21 L-3)
            r["seeds_with_effect"] = int(sum(holds))
            r["n_seeds"] = len(seeds)
            r["robust"] = bool(r["supported"] and len(seeds) > 0 and sum(holds) >= share * len(seeds) - 1e-9)
    return {"family": family["name"], "alpha": alpha, "n_tests": len(rows), "bootstrap_resamples": B,
            "holm_levels": holm_levels(len(rows), alpha), "tests": rows}
