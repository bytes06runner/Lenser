#!/usr/bin/env python3
"""P5 step 2: the 19 confirmatory tests (pre-registration §5, §6; configs/prereg_family_v1.yaml; D-091).

Only after both tags. Inputs, each checked before use:
  - every rung the family needs, opened through lenser.seal.open_sealed_set (refuses without prereg-v1 and a later
    models-frozen-v1, re-hashes the set against its seal at the tag) and read with lenser.evaluate.load_sealed_rung;
    the labels and lens ids of the rows come from the sealed files;
  - the logits of every frozen model on every rung (scripts/p5_predict.py results file): each file's SHA-256 must
    match, and its labels and lens ids must equal the sealed rung's, row by row;
  - the R0 validation logits of every model from the final training run (temperature scaling is fitted on them and
    on nothing else, §8 item 1): each file's SHA-256 must match the training results file;
  - the information values on the sealed lenses (scripts/p3_information.py, configs/p4_info_sealed_v1_*.yaml),
    assembled by lenser.evaluate.information_vectors (R0 values reused only for byte-identical sealed images).
Model unit = the 5-seed deep ensemble of an architecture (mean of the members' probabilities). The ensemble's
temperature is fitted on the ensemble's own R0 validation log-probabilities (scaling AFTER pooling, §5 P-5); each
member, for the robustness rule, gets its own temperature from its own validation logits.
Results files that are dirty (rule 7) are refused unless --allow-dirty (tests only; such output cannot reach the paper).

Usage: python scripts/p5_evaluate.py --predict results/p5/predict_v1.json \
         --training results/kaggle/p4_final_v1/<run>/results.json --info results/p4/info_sealed_v1_*.json ... \
         --out results/p5/confirmatory_v1.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import yaml

FAMILY = Path("configs/prereg_family_v1.yaml")
LADDER = Path("configs/p4_ladder_v1.yaml")
FINAL = Path("configs/p4_final_models_v1.yaml")
# architecture names of the final training config -> model units of the family (pre-registration §2)
UNIT_OF_MODEL = {"resnet18": "resnet18_scratch", "resnet18_pt": "resnet18_pt", "vit_tiny": "vit_tiny"}


def _clean(doc: dict, path, allow_dirty: bool) -> None:
    if doc["provenance"].get("git_dirty") and not allow_dirty:
        raise SystemExit(f"{path}: written from a dirty tree (rule 7)")


def _verified(path: Path, sha256: str) -> Path:
    from lenser.hashing import file_sha256

    if not path.is_file() or file_sha256(path) != sha256:
        raise SystemExit(f"{path}: missing or differs from its recorded SHA-256")
    return path


def unit_of(model: str) -> str:
    if model not in UNIT_OF_MODEL:
        raise ValueError(f"unknown architecture {model!r}")
    return UNIT_OF_MODEL[model]


def load_validation(training_doc: dict, training_dir: Path) -> tuple[dict, np.ndarray]:
    """(model, seed) -> R0 validation logits, and the common validation labels."""
    vals, labels = {}, None
    for c in training_doc["results"]["chunks"]:
        f = c["files"]["logits"]
        with np.load(_verified(training_dir / f["path"], f["sha256"])) as z:
            lv, yv = np.asarray(z["val_logits"], dtype=np.float64), np.asarray(z["val_labels"]).astype(int)
        if labels is None:
            labels = yv
        elif not np.array_equal(labels, yv):
            raise ValueError(f"{c['model']} seed {c['seed']}: validation labels differ from the other models'")
        vals[(c["model"], int(c["seed"]))] = lv
    if labels is None:
        raise ValueError("the training results list no chunks")
    return vals, labels


def load_predictions(predict_doc: dict, repo: Path, rung_index: dict) -> dict:
    """(model, seed, rung) -> logits, after checking hash, labels and lens ids against the sealed rung."""
    from importlib.util import module_from_spec, spec_from_file_location

    spec = spec_from_file_location("p5_predict_names", Path(__file__).resolve().parent / "p5_predict.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = {}
    for key, f in predict_doc["results"]["files"].items():
        rung, tag = key.split("/", 1)
        if rung not in rung_index:
            continue
        model, seed = mod.parse_model_file(tag + ".pt")
        path = Path(f["path"]) if Path(f["path"]).is_absolute() else repo / f["path"]
        with np.load(_verified(path, f["sha256"])) as z:
            logits, labels, lens = np.asarray(z["logits"], np.float64), np.asarray(z["labels"]), np.asarray(z["lens"])
        if not (np.array_equal(labels, rung_index[rung]["labels"]) and np.array_equal(lens, rung_index[rung]["lens"])):
            raise ValueError(f"{key}: rows are not the sealed rung's lenses in the canonical order")
        out[(model, seed, rung)] = logits
    return out


def build_probabilities(preds: dict, vals: dict, val_labels: np.ndarray, rung_index: dict, units: list[str],
                        models: list[str], seeds: list[int]) -> dict:
    """Ensemble and per-member probabilities, raw and temperature-scaled (temperatures from R0 validation only)."""
    from lenser import evaluate as E
    from lenser.metrics import softmax
    from lenser.uncertainty import apply_temperature, ensemble_probs, fit_temperature

    probs, probs_ts, probs_seeds, probs_ts_seeds, temps = {}, {}, {}, {}, {}
    for model in models:
        unit = unit_of(model)
        if unit not in units:
            raise ValueError(f"{model} maps to {unit!r}, which is not a model unit of the family")
        missing = [s for s in seeds if (model, s) not in vals]
        if missing:
            raise ValueError(f"{model}: no validation logits for seeds {missing}")
        member_t = {s: fit_temperature(vals[(model, s)], val_labels) for s in seeds}
        p_val = ensemble_probs([vals[(model, s)] for s in seeds])
        t_ens = fit_temperature(np.log(np.clip(p_val, 1e-12, 1.0)), val_labels)
        temps[unit] = {"ensemble": t_ens, "members": {str(s): t for s, t in member_t.items()}}
        for rung, idx in rung_index.items():
            members = []
            for s in seeds:
                if (model, s, rung) not in preds:
                    raise ValueError(f"no predictions for {model} seed {s} on {rung}")
                z = preds[(model, s, rung)]
                members.append(z)
                probs_seeds[(unit, s, rung)] = E.rows_from_rung(softmax(z), idx)
                probs_ts_seeds[(unit, s, rung)] = E.rows_from_rung(apply_temperature(z, member_t[s]), idx)
            p = ensemble_probs(members)
            probs[(unit, rung)] = E.rows_from_rung(p, idx)
            probs_ts[(unit, rung)] = E.rows_from_rung(softmax(np.log(np.clip(p, 1e-12, 1.0)) / t_ens), idx)
    return {"probs": probs, "probs_ts": probs_ts, "probs_seeds": probs_seeds, "probs_ts_seeds": probs_ts_seeds,
            "temperatures": temps}


def needed_measures(family: dict) -> list[str]:
    from lenser import evaluate as E

    return sorted({t[k] for t in E.expand_family(family) for k in ("measure", "better", "worse") if k in t})


def evaluate(repo: Path, predict_path: Path, training_path: Path, training_dir: Path, info_paths: list[Path],
             allow_dirty: bool = False, n_boot: int | None = None, log=print, family: dict | None = None,
             ladder: dict | None = None, final: dict | None = None, allow_fewer_resamples: bool = False) -> dict:
    """family, ladder and final default to the committed configs; the dry-run test passes its tiny ones."""
    from lenser import evaluate as E
    from lenser import ladder as L
    from lenser.hashing import file_sha256
    from lenser.results_io import read_results
    from lenser.seal import open_sealed_set

    family = family or yaml.safe_load((repo / FAMILY).read_text())
    ladder = ladder or yaml.safe_load((repo / LADDER).read_text())
    final = final or yaml.safe_load((repo / FINAL).read_text())
    rungs = sorted(E.family_rungs(family))
    rung_index, seals = {}, {}
    for r in rungs:
        set_dir = repo / "data" / "sealed" / L.set_name(ladder, r)
        opened = open_sealed_set(set_dir, repo_root=repo)
        data = E.load_sealed_rung(set_dir, ladder, opened)
        rung_index[r] = {"labels": np.asarray(data["labels"]).astype(int), "lens": np.asarray(data["lens"])}
        seals[r] = json.loads((set_dir / "SEAL.json").read_text())
        del data
        log(f"{r}: opened and verified ({len(rung_index[r]['labels'])} rows)")
    if "R0" not in rung_index:
        raise ValueError("the family must include R0 (information values of other rungs may come from R0)")

    predict_doc, training_doc = read_results(predict_path), read_results(training_path)
    _clean(predict_doc, predict_path, allow_dirty)
    _clean(training_doc, training_path, allow_dirty)
    if training_doc["provenance"]["config"].get("name") != final["name"]:
        raise SystemExit(f"{training_path}: not the final-model run")
    vals, val_labels = load_validation(training_doc, training_dir)
    preds = load_predictions(predict_doc, repo, rung_index)
    store = build_probabilities(preds, vals, val_labels, rung_index, list(family["model_units"]),
                                list(final["models"]), [int(s) for s in final["seeds"]])

    info_docs = []
    for p in info_paths:
        d = read_results(p)
        _clean(d, p, allow_dirty)
        info_docs.append(d)
    n_per_class = int(ladder["n_per_class"])
    if len(rung_index["R0"]["labels"]) != 3 * n_per_class:
        raise ValueError("R0 does not hold n_per_class images of each class")
    info, info_report = E.information_vectors(info_docs, seals, rungs, needed_measures(family), n_per_class,
                                              int(ladder["base_seed"]), int(ladder["split_id"]))
    res = E.run_family(family, store["probs"], store["probs_ts"], rung_index, info, n_boot=n_boot,
                       probs_seeds=store["probs_seeds"], probs_ts_seeds=store["probs_ts_seeds"],
                       allow_fewer_resamples=allow_fewer_resamples)
    return {"confirmatory": res, "temperatures": store["temperatures"], "information_sources": info_report,
            "inputs": {"predict": {"path": str(predict_path), "sha256": file_sha256(predict_path)},
                       "training": {"path": str(training_path), "sha256": file_sha256(training_path)},
                       "information": [{"path": str(p), "sha256": file_sha256(p)} for p in info_paths]},
            "rungs": rungs}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--predict", required=True)
    ap.add_argument("--training", required=True)
    ap.add_argument("--training-dir", default=None, help="folder holding logits/ (default: the training file's folder)")
    ap.add_argument("--info", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    training = Path(args.training)
    res = evaluate(repo, Path(args.predict), training, Path(args.training_dir or training.parent),
                   [Path(p) for p in args.info], allow_dirty=args.allow_dirty)
    family = yaml.safe_load((repo / FAMILY).read_text())
    prov = provenance.collect(seed=0, config=family, dataset_version="sealed ladder p4_ladder_v1 (prereg-v1)",
                              entry_point=__file__, repo_root=repo)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    for t in res["confirmatory"]["tests"]:
        print(f"{t['test_id']}: estimate={t.get('estimate')} p_holm={t['p_holm']:.4g} supported={t['supported']}"
              + (f" robust={t['robust']}" if "robust" in t else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
