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


def _predict_module():
    from importlib.util import module_from_spec, spec_from_file_location

    spec = spec_from_file_location("p5_predict_names", Path(__file__).resolve().parent / "p5_predict.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def frozen_by_model(manifest_models: dict, model_key=None) -> dict:
    """(architecture, seed) -> SHA-256 of the frozen weights, from the manifest stored at models-frozen-v1."""
    key = model_key or (lambda rel: _predict_module().parse_model_file(rel))
    out = {}
    for rel, sha in manifest_models.items():
        k = key(rel)
        if k in out:
            raise ValueError(f"two frozen files for {k}")
        out[k] = sha
    return out


def load_validation(training_doc: dict, training_dir: Path, frozen: dict | None = None) -> tuple[dict, np.ndarray]:
    """(model, seed) -> R0 validation logits, and the common validation labels. With `frozen`, every chunk's weights
    hash must be the frozen one and the chunks must be exactly the frozen models (QA 2026-11-21 M-2)."""
    vals, labels = {}, None
    for c in training_doc["results"]["chunks"]:
        key = (c["model"], int(c["seed"]))
        if key in vals:
            raise ValueError(f"{key}: two training chunks")
        if frozen is not None and frozen.get(key) != c["files"]["model"]["sha256"]:
            raise SystemExit(f"{key}: the training run's weights are not the frozen model")
        f = c["files"]["logits"]
        with np.load(_verified(training_dir / f["path"], f["sha256"])) as z:
            lv, yv = np.asarray(z["val_logits"], dtype=np.float64), np.asarray(z["val_labels"]).astype(int)
        if lv.ndim != 2 or lv.shape != (len(yv), 3) or not np.all(np.isfinite(lv)):
            raise ValueError(f"{key}: validation logits must be a finite (n, 3) array with one label per row")
        if labels is None:
            labels = yv
        elif not np.array_equal(labels, yv):
            raise ValueError(f"{key}: validation labels differ from the other models'")
        vals[key] = lv
    if labels is None:
        raise ValueError("the training results list no chunks")
    if frozen is not None and set(vals) != set(frozen):
        raise SystemExit(f"training chunks {sorted(vals)} are not the frozen models {sorted(frozen)}")
    return vals, labels


def load_predictions(predict_doc: dict, repo: Path, rung_index: dict, frozen: dict | None = None,
                     images_sha: dict | None = None) -> dict:
    """(model, seed, rung) -> logits, after checking the file hash, the frozen weights it came from, the hash of the
    image array it was computed on (row order, QA L-1), and its labels and lens ids against the sealed rung."""
    mod = _predict_module()
    out = {}
    for key, f in predict_doc["results"]["files"].items():
        rung, tag = key.split("/", 1)
        if rung not in rung_index:
            continue
        model, seed = mod.parse_model_file(tag + ".pt")
        if (model, seed, rung) in out:
            raise ValueError(f"{key}: listed twice")
        if frozen is not None and f.get("model_sha256") != frozen.get((model, seed)):
            raise SystemExit(f"{key}: not computed with the frozen model")
        if images_sha is not None and f.get("images_sha256") != images_sha[rung]:
            raise SystemExit(f"{key}: not computed on the sealed images in the canonical order")
        path = Path(f["path"]) if Path(f["path"]).is_absolute() else repo / f["path"]
        with np.load(_verified(path, f["sha256"])) as z:
            logits, labels, lens = np.asarray(z["logits"], np.float64), np.asarray(z["labels"]), np.asarray(z["lens"])
        if not (np.array_equal(labels, rung_index[rung]["labels"]) and np.array_equal(lens, rung_index[rung]["lens"])):
            raise ValueError(f"{key}: rows are not the sealed rung's lenses in the canonical order")
        if logits.shape != (len(labels), 3) or not np.all(np.isfinite(logits)):
            raise ValueError(f"{key}: logits must be a finite (n, 3) array")
        out[(model, seed, rung)] = logits
    return out


def build_probabilities(preds: dict, vals: dict, val_labels: np.ndarray, rung_index: dict, units: list[str],
                        models: list[str], seeds: list[int]) -> dict:
    """Ensemble and per-member probabilities, raw and temperature-scaled (temperatures from R0 validation only)."""
    from lenser import evaluate as E
    from lenser.metrics import softmax
    from lenser.uncertainty import apply_temperature, ensemble_probs, fit_temperature

    probs, probs_ts, probs_seeds, probs_ts_seeds, temps = {}, {}, {}, {}, {}
    val_probs, val_probs_seeds = {}, {}        # R0 validation (the frozen abstention threshold, D-107)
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
        val_probs[unit] = p_val
        for s in seeds:
            val_probs_seeds[(unit, s)] = softmax(vals[(model, s)])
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
            "temperatures": temps, "val_probs": val_probs, "val_probs_seeds": val_probs_seeds,
            "val_labels": np.asarray(val_labels).astype(int)}


def needed_measures(family: dict) -> list[str]:
    from lenser import evaluate as E

    return sorted({t[k] for t in E.expand_family(family) for k in ("measure", "better", "worse") if k in t})


def needed_information(family: dict) -> set[tuple[str, str]]:
    """(rung, class) pairs whose information values some test uses (QA 2026-11-21 M-1)."""
    from lenser import evaluate as E

    out = set()
    for t in E.expand_family(family):
        if not any(k in t for k in ("measure", "better", "worse")):
            continue
        rungs = list(t.get("rungs", [])) + [t["rung"]] if "rung" in t else list(t.get("rungs", []))
        classes = list(t.get("classes", [])) + ([t["class"]] if "class" in t else [])
        out |= {(r, c) for r in rungs for c in classes}
    return out


def information_counts(info_docs: list[dict], rungs: list[str], measures: list[str]) -> dict:
    """Per rung/class/measure: images computed by the information run (the §4 design subset) and how many of them are
    non-finite (failed), reported apart (QA M-1)."""
    out = {}
    for d in info_docs:
        for r, v in d["results"]["variants"].items():
            if r not in rungs:
                continue
            for c, cc in v["classes"].items():
                for m in measures:
                    vals = np.array([np.nan if x is None else x for x in cc["per_image"][m]], dtype=np.float64)
                    out[f"{r}/{c}/{m}"] = {"computed": int(len(vals)), "non_finite": int((~np.isfinite(vals)).sum())}
    return out


def registered_information_docs(repo: Path, info_docs: list[tuple[Path, dict]], tag: str = "prereg-v1") -> None:
    """One results file per configs/p4_info_sealed_v1_*.yaml as committed at the tag, run by scripts/p3_information.py
    with exactly that config (QA M-1)."""
    import subprocess

    names = subprocess.run(["git", "-C", str(repo), "ls-tree", "--name-only", f"refs/tags/{tag}", "configs/"],
                           capture_output=True, text=True, check=True).stdout.split()
    wanted = {}
    for n in names:
        if Path(n).name.startswith("p4_info_sealed_v1_") and n.endswith(".yaml"):
            text = subprocess.run(["git", "-C", str(repo), "show", f"refs/tags/{tag}:{n}"], capture_output=True,
                                  text=True, check=True).stdout
            cfg = yaml.safe_load(text)
            wanted[cfg["name"]] = cfg
    got = {}
    for path, d in info_docs:
        cfg = d["provenance"]["config"]
        if not str(d["provenance"].get("entry_point", {}).get("path", "")).endswith("scripts/p3_information.py"):
            raise SystemExit(f"{path}: not written by scripts/p3_information.py")
        if cfg.get("name") in got:
            raise SystemExit(f"{path}: a second results file for {cfg.get('name')}")
        if subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", f"refs/tags/{tag}",
                           str(d["provenance"].get("git_commit", ""))], capture_output=True).returncode != 0:
            raise SystemExit(f"{path}: computed at a commit that does not descend from {tag}")      # QA D092 L-8
        if wanted.get(cfg.get("name")) != cfg:
            raise SystemExit(f"{path}: its config is not {cfg.get('name')} as committed at {tag}")
        got[cfg["name"]] = path
    if set(got) != set(wanted):
        raise SystemExit(f"information runs missing: {sorted(set(wanted) - set(got))}")


def _config_at_tag(repo: Path, rel: str, tag: str = "prereg-v1") -> dict:
    import subprocess

    return yaml.safe_load(subprocess.run(["git", "-C", str(repo), "show", f"refs/tags/{tag}:{rel}"],
                                         capture_output=True, text=True, check=True).stdout)


def prepare(repo: Path, predict_path: Path, training_path: Path, training_dir: Path, info_paths: list[Path],
            allow_dirty: bool = False, log=print, family: dict | None = None, ladder: dict | None = None,
            final: dict | None = None, model_key=None, registered_inputs: bool = True,
            extra_measures: tuple[str, ...] = (), rungs: list[str] | None = None) -> dict:
    """Every input checked and assembled (shared by this script and scripts/p5_secondary.py). family, ladder and final
    default to the committed configs. The dry-run test passes its tiny ones, a `model_key` for its toy file names and
    registered_inputs=False (its information run and training config are not the registered ones); every real run
    checks them against the tags. `rungs` defaults to the confirmatory family's; `extra_measures` adds information
    measures beyond those the family names (e.g. prior_nonlinearity_max for S3)."""
    import subprocess

    from lenser import evaluate as E
    from lenser import ladder as L
    from lenser.hashing import file_sha256
    from lenser.results_io import read_results
    from lenser.seal import open_sealed_set

    family = family or yaml.safe_load((repo / FAMILY).read_text())
    ladder = ladder or yaml.safe_load((repo / LADDER).read_text())
    final = final or yaml.safe_load((repo / FINAL).read_text())
    if registered_inputs:        # the plan's configs as committed at the tag, not the working tree (QA D092 M-4)
        for rel, cfg in ((FAMILY, family), (LADDER, ladder), (FINAL, final)):
            if cfg != _config_at_tag(repo, str(rel)):
                raise SystemExit(f"{rel} differs from its version at prereg-v1")
    array_sha256 = _predict_module().array_sha256
    rungs = sorted(rungs or E.family_rungs(family))
    rung_index, seals, images_sha, opened = {}, {}, {}, None
    for r in rungs:
        set_dir = repo / "data" / "sealed" / L.set_name(ladder, r)
        opened = open_sealed_set(set_dir, repo_root=repo)
        data = E.load_sealed_rung(set_dir, ladder, opened)
        rung_index[r] = {"labels": np.asarray(data["labels"]).astype(int), "lens": np.asarray(data["lens"])}
        images_sha[r] = array_sha256(data["images"])
        seals[r] = json.loads((set_dir / "SEAL.json").read_text())
        del data
        log(f"{r}: opened and verified ({len(rung_index[r]['labels'])} rows)")
    if "R0" not in rung_index:
        raise ValueError("the family must include R0 (information values of other rungs may come from R0)")
    frozen = frozen_by_model(opened["frozen_models"], model_key)

    predict_doc, training_doc = read_results(predict_path), read_results(training_path)
    _clean(predict_doc, predict_path, allow_dirty)
    _clean(training_doc, training_path, allow_dirty)
    if training_doc["provenance"]["config"].get("name") != final["name"]:
        raise SystemExit(f"{training_path}: not the final-model run")
    if registered_inputs:
        if training_doc["provenance"]["config"] != _config_at_tag(repo, str(FINAL)):
            raise SystemExit(f"{training_path}: its config is not {FINAL} as committed at prereg-v1")
        if not str(predict_doc["provenance"].get("entry_point", {}).get("path", "")).endswith("scripts/p5_predict.py"):
            raise SystemExit(f"{predict_path}: not written by scripts/p5_predict.py")          # QA D092 L-9
        commit = predict_doc["provenance"]["git_commit"]
        if subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", "refs/tags/models-frozen-v1",
                           commit]).returncode != 0:
            raise SystemExit(f"{predict_path}: computed at {commit[:10]}, which does not descend from models-frozen-v1")
    vals, val_labels = load_validation(training_doc, training_dir, frozen)
    preds = load_predictions(predict_doc, repo, rung_index, frozen, images_sha)
    store = build_probabilities(preds, vals, val_labels, rung_index, list(family["model_units"]),
                                list(final["models"]), [int(s) for s in final["seeds"]])

    info_docs = []
    for p in info_paths:
        d = read_results(p)
        _clean(d, p, allow_dirty)
        info_docs.append((p, d))
    if registered_inputs:
        registered_information_docs(repo, info_docs)
    n_per_class = int(ladder["n_per_class"])
    if len(rung_index["R0"]["labels"]) != 3 * n_per_class:
        raise ValueError("R0 does not hold n_per_class images of each class")
    measures = sorted(set(needed_measures(family)) | set(extra_measures))
    info, info_report = E.information_vectors([d for _, d in info_docs], seals, rungs, measures, n_per_class,
                                              int(ladder["base_seed"]), int(ladder["split_id"]),
                                              ladder_rungs=list(ladder["rungs"]))
    missing = sorted(f"{r}/{c}" for r, c in needed_information(family) if info_report[f"{r}/{c}"] == "missing")
    if missing:
        raise SystemExit(f"information values that a test needs are missing: {missing}")
    return {"family": family, "ladder": ladder, "store": store, "rung_index": rung_index, "info": info,
            "rungs": rungs, "meta": {
                "temperatures": store["temperatures"], "information_sources": info_report,
                "information_counts": information_counts([d for _, d in info_docs], rungs, measures),
                "inputs": {"predict": {"path": str(predict_path), "sha256": file_sha256(predict_path)},
                           "training": {"path": str(training_path), "sha256": file_sha256(training_path)},
                           "information": [{"path": str(p), "sha256": file_sha256(p)} for p in info_paths]},
                "rungs": rungs}}


def evaluate(repo: Path, predict_path: Path, training_path: Path, training_dir: Path, info_paths: list[Path],
             allow_dirty: bool = False, n_boot: int | None = None, log=print, family: dict | None = None,
             ladder: dict | None = None, final: dict | None = None, allow_fewer_resamples: bool = False,
             model_key=None, registered_inputs: bool = True) -> dict:
    """The 19 confirmatory tests on the prepared inputs (registered 10,000 resamples unless told otherwise)."""
    from lenser import evaluate as E

    d = prepare(repo, predict_path, training_path, training_dir, info_paths, allow_dirty=allow_dirty, log=log,
                family=family, ladder=ladder, final=final, model_key=model_key, registered_inputs=registered_inputs)
    s = d["store"]
    res = E.run_family(d["family"], s["probs"], s["probs_ts"], d["rung_index"], d["info"], n_boot=n_boot,
                       probs_seeds=s["probs_seeds"], probs_ts_seeds=s["probs_ts_seeds"],
                       allow_fewer_resamples=allow_fewer_resamples)
    return {"confirmatory": res, **d["meta"]}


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
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten (QA L-7)")
    family = yaml.safe_load((repo / FAMILY).read_text())
    # provenance and the code fingerprint are taken BEFORE the run, as in p3_information.py (QA L-7)
    prov = provenance.collect(seed=0, config=family, dataset_version="sealed ladder p4_ladder_v1 (prereg-v1)",
                              entry_point=__file__, repo_root=repo)
    code_at_start = provenance.code_fingerprint(repo)
    training = Path(args.training)
    res = evaluate(repo, Path(args.predict), training, Path(args.training_dir or training.parent),
                   [Path(p) for p in args.info], allow_dirty=args.allow_dirty)
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    for t in res["confirmatory"]["tests"]:
        print(f"{t['test_id']}: estimate={t.get('estimate')} p_holm={t['p_holm']:.4g} supported={t['supported']}"
              + (f" robust={t['robust']}" if "robust" in t else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
