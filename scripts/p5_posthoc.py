#!/usr/bin/env python3
"""P5 POST HOC (D-115): decompositions the P5 audit asked for, from the same checked inputs as the confirmatory run.

Nothing here is a test of the plan, and nothing here may be reported as confirmatory. It explains what the supported
tests do and do not show (docs/audits/P5_audit.md H1-H3, M1, M3):

- p6           on F3_lens_large (P-6): the AUCs of the prior-aware S/N and of the ensemble's confidence for predicting
               correctness, pooled (as registered) and within each true class, beside the AUC of a score that knows
               only the true class (each row scored by its class's accuracy): a pooled advantage that this score also
               reaches comes from differences BETWEEN classes, not from ranking images within a class.
- p3           the same split for P-3: per (rung, true class) group, accuracy and the AUC of the refit and the oracle
               S/N within the group, and the pooled AUC of the group-accuracy score (built from the same correctness
               it is scored against, so with many groups it is an UPPER bound for any score that knows only the
               group; with two classes it equals the AUC of the class indicator).
- composition  for P-4 (R0 and F5_pyhalo_0.025): which true classes make up the images PREDICTED as each class, with
               their mean confidence, accuracy and confidence gap, and what the ensemble answers on the TRUE cdm images.
- c2_context   on F5_pyhalo_0.025, cdm images: the share below S/N 3 and the median of each information measure
               (refit, prior-aware, oracle), so C2 is read as a statement about the refit yardstick only.

Usage: python scripts/p5_posthoc.py --predict results/p5/predict_v1.json --training <final results.json> \
         --info <the six information results> --out results/p5/posthoc_v1.json
"""

from __future__ import annotations

import argparse
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np

UNITS = ("resnet18_scratch", "resnet18_pt", "vit_tiny")


def _evaluate_module():
    spec = spec_from_file_location("p5_evaluate_posthoc", Path(__file__).resolve().parent / "p5_evaluate.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _d(x) -> float | None:
    x = float(x)
    return x if np.isfinite(x) else None


def group_accuracy_score(correct, groups) -> np.ndarray:
    """Each row scored by the accuracy of its group: a score that knows the group and nothing about the image."""
    correct, groups = np.asarray(correct, float), np.asarray(groups)
    out = np.empty(len(correct))
    for g in np.unique(groups):
        m = groups == g
        out[m] = correct[m].mean()
    return out


def p6_decomposition(probs, labels, info, classes) -> dict:
    """P-6 rows (true class in `classes`, finite information): pooled and within-class AUCs of information and
    confidence for predicting correctness, and the pooled AUC of the class-only score."""
    from lenser.confirmatory import auc

    p, y, v = np.asarray(probs, float), np.asarray(labels).astype(int), np.asarray(info, float)
    keep = np.isin(y, classes) & np.isfinite(v)
    conf, correct = p.max(axis=1), p.argmax(axis=1) == y
    out = {"n_rows": int(keep.sum()),
           "pooled": {"auc_information": _d(auc(v[keep], correct[keep])),
                      "auc_confidence": _d(auc(conf[keep], correct[keep])),
                      "auc_class_only": _d(auc(group_accuracy_score(correct[keep], y[keep]), correct[keep]))},
           "per_class": {}}
    for c in classes:
        m = keep & (y == c)
        out["per_class"][int(c)] = {"n": int(m.sum()), "accuracy": _d(correct[m].mean()) if m.any() else None,
                                    "median_information": _d(np.median(v[m])) if m.any() else None,
                                    "auc_information": _d(auc(v[m], correct[m])),
                                    "auc_confidence": _d(auc(conf[m], correct[m]))}
    return out


def p3_decomposition(probs_by_rung: dict, labels, better_by_rung: dict, worse_by_rung: dict, classes) -> dict:
    """P-3 rows: per (rung, true class) group the accuracy and the within-group AUCs of the two information measures;
    over all rows, the AUC of the group-accuracy score beside the two pooled AUCs."""
    from lenser.confirmatory import auc

    y = np.asarray(labels).astype(int)
    groups, rows = {}, {"a": [], "b": [], "ok": [], "g": []}
    for r in sorted(probs_by_rung):
        a, b = np.asarray(better_by_rung[r], float), np.asarray(worse_by_rung[r], float)
        correct = np.asarray(probs_by_rung[r]).argmax(axis=1) == y
        for c in classes:
            m = (y == c) & np.isfinite(a) & np.isfinite(b)
            if not m.any():
                continue
            ab, bb = auc(a[m], correct[m]), auc(b[m], correct[m])
            groups[f"{r}/{int(c)}"] = {"n": int(m.sum()), "accuracy": _d(correct[m].mean()),
                                       "auc_better": _d(ab), "auc_worse": _d(bb),
                                       "difference": _d(ab - bb) if np.isfinite(ab) and np.isfinite(bb) else None}
            rows["a"].append(a[m]); rows["b"].append(b[m]); rows["ok"].append(correct[m])
            rows["g"].append(np.full(int(m.sum()), f"{r}/{int(c)}"))
    a, b, ok, g = (np.concatenate(rows[k]) for k in ("a", "b", "ok", "g"))
    return {"groups": groups, "pooled": {"auc_better": _d(auc(a, ok)), "auc_worse": _d(auc(b, ok)),
                                         "auc_group_accuracy": _d(auc(group_accuracy_score(ok, g), ok)),
                                         "n_rows": int(len(ok))}}


def composition(probs, labels, n_classes: int = 3) -> dict:
    """For each predicted class: how many images, their true classes, mean confidence, accuracy and gap; and for each
    true class: the share given each predicted class and the mean confidence."""
    p, y = np.asarray(probs, float), np.asarray(labels).astype(int)
    pred, conf = p.argmax(axis=1), p.max(axis=1)
    out = {"predicted": {}, "true": {}}
    for k in range(n_classes):
        m = pred == k
        out["predicted"][k] = {"n": int(m.sum()),
                               "true_class_counts": [int(np.sum(m & (y == c))) for c in range(n_classes)],
                               "mean_confidence": _d(conf[m].mean()) if m.any() else None,
                               "accuracy": _d(np.mean(y[m] == k)) if m.any() else None,
                               "gap": _d(conf[m].mean() - np.mean(y[m] == k)) if m.any() else None}
        t = y == k
        out["true"][k] = {"n": int(t.sum()),
                          "predicted_shares": [_d(np.mean(pred[t] == c)) for c in range(n_classes)],
                          "mean_confidence": _d(conf[t].mean()) if t.any() else None}
    return out


def information_summary(values: dict, labels, cls: int, threshold: float) -> dict:
    y = np.asarray(labels).astype(int)
    out = {}
    for name, v in values.items():
        v = np.asarray(v, float)[y == cls]
        ok = np.isfinite(v)
        out[name] = {"n": int(ok.sum()), "n_non_finite": int((~ok).sum()),
                     "share_below": _d(np.mean(v[ok] < threshold)) if ok.any() else None,
                     "median": _d(np.median(v[ok])) if ok.any() else None}
    return out


def run(d: dict, ev_E) -> dict:
    idx = d["rung_index"]
    lens = np.asarray(idx["R0"]["lens"])
    for r in idx:                                          # paired rows, as the confirmatory run requires
        if not np.array_equal(np.asarray(idx[r]["lens"]), lens):
            raise SystemExit(f"{r}: rows are not the sealed lenses in the canonical order")
    # the same unwrapping as lenser.evaluate.run_family: values with lens ids checked against the sealed order
    s = {"probs": ev_E._unwrap(d["store"]["probs"], lens, "probs")}
    info = ev_E._unwrap(d["info"], lens, "info")
    cdm, axion = ev_E.class_index("cdm"), ev_E.class_index("axion")
    p3_rungs = ["R0", "F2_noise_x2", "F2_noise_x4", "F2_noise_x8", "F3_lens_small", "F3_lens_medium", "F3_lens_large"]
    res = {"classes": list(ev_E.CLASSES), "p6": {}, "p3": {}, "composition": {}, "c2_context": {}}
    for u in UNITS:
        y = idx["F3_lens_large"]["labels"]
        res["p6"][u] = p6_decomposition(s["probs"][(u, "F3_lens_large")], y, info[("F3_lens_large", "snr_prior")],
                                        [cdm, axion])
        res["p3"][u] = p3_decomposition({r: s["probs"][(u, r)] for r in p3_rungs}, idx["R0"]["labels"],
                                        {r: info[(r, "snr_refit")] for r in p3_rungs},
                                        {r: info[(r, "snr_oracle")] for r in p3_rungs}, [cdm, axion])
        res["composition"][u] = {r: composition(s["probs"][(u, r)], idx[r]["labels"])
                                 for r in ("R0", "F5_pyhalo_0.025")}
    res["c2_context"] = information_summary({m: info[("F5_pyhalo_0.025", m)] for m in ("snr_refit", "snr_prior", "snr_oracle")},
                                            idx["F5_pyhalo_0.025"]["labels"], cdm, 3.0)
    return res


def main(argv: list[str] | None = None) -> int:
    from lenser import evaluate as E
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--predict", required=True)
    ap.add_argument("--training", required=True)
    ap.add_argument("--training-dir", default=None)
    ap.add_argument("--info", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    ev = _evaluate_module()
    prov = provenance.collect(seed=0, config={"name": "p5_posthoc_v1", "post_hoc": True, "decision": "D-115"},
                              dataset_version="sealed ladder p4_ladder_v1 (prereg-v1)", entry_point=__file__,
                              repo_root=repo)
    training = Path(args.training)
    d = ev.prepare(repo, Path(args.predict), training, Path(args.training_dir or training.parent),
                   [Path(p) for p in args.info], allow_dirty=args.allow_dirty,
                   extra_measures=("snr_refit", "snr_prior", "snr_oracle"))
    code_at_start = provenance.code_fingerprint(repo)
    res = {"post_hoc": True, **run(d, E), **d["meta"]}
    if provenance.code_fingerprint(repo) != code_at_start:                   # as scripts/p5_evaluate.py does
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    for u in UNITS:
        p6 = res["p6"][u]["pooled"]
        print(f"{u}: P-6 pooled AUC information {p6['auc_information']:.3f}, confidence {p6['auc_confidence']:.3f}, "
              f"class only {p6['auc_class_only']:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
