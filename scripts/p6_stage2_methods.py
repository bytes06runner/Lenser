#!/usr/bin/env python3
"""Stage 2: the post-hoc methods M1, M2, M4 (and the baseline M0) on a ladder, with the settings of
configs/p6_stage2_v1.yaml (D-138). Run once on the v1 DEVELOPMENT ladder before the prereg-v2 tag (plan §9) and once
on the sealed v2 ladder after the stage-2 tags (`--stage confirm`, through lenser.seal's stage-2 checks).

Per frozen stage-1 model (loaded only through lenser.seal.frozen_model_path):
- penultimate features and logits on the final R0 TRAINING split (p4_final_v1 split 0, re-rendered and checked
  against the recorded hashes): M1's Gaussians and M2's curvature;
- the same on the final R0 VALIDATION split (split 1): M1's reference ranks and 80% threshold, M2's prior choice, and
  the member temperatures of M4 (lenser.uncertainty.fit_temperature, as stage-1 fix 1);
- the same on every rung of the ladder.

Per (architecture, rung), from the pooled 5-member ensembles: worst-class, class and overall Brier, exact NLL,
accuracy and confident-error rate for M0, M4 and M2; AUGRC for M1's unfamiliarity score and for M0's softmax
max-probability, entropy and mutual information; realised coverage and selective risk at the R0-validation 80%
threshold. Per-image arrays go to data/cache/p6_stage2_methods/<ladder name>/<unit>__s<seed>.npz (hashes recorded),
for the statistics script.

With `--models m5` (confirm stage only), the same is done for the stage-2 M5 models (loaded through
lenser.seal.stage2_model_path): M5's own probabilities (method M5) and M1's procedure on them (method M6), with the
Gaussians fitted on M5's own training split and the references on its validation split (both re-rendered and checked
against the recorded hashes). M2 and M4 are not computed for M5.

With `--models fix3` (confirm stage only; D-146): the stage-1 fix-3 models, listed again in
models/FROZEN_MANIFEST_v2.json and loaded through lenser.seal.stage2_model_path, give their softmax probabilities on
the H-M5c rungs of configs/p6_stage2_tests_v1.yaml (the comparator of hypothesis H-M5c). Nothing is fitted.

On the real-galaxy rungs each image's source galaxy id is stored as well (for the galaxy-clustered bootstrap).

Usage: python scripts/p6_stage2_methods.py --ladder configs/p4_ladder_v1.yaml --out results/p6/stage2_dev_v1.json
       python scripts/p6_stage2_methods.py --ladder configs/p6_ladder_v2.yaml --stage confirm --models fix3 \
         --out results/p6/stage2_confirm_fix3_v1.json
"""

from __future__ import annotations

import argparse
import math
import sys
import time
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import yaml

STAGE2 = Path("configs/p6_stage2_v1.yaml")
FINAL = Path("configs/p4_final_models_v1.yaml")
UNIT_OF_MODEL = {"resnet18": "resnet18_scratch", "resnet18_pt": "resnet18_pt", "vit_tiny": "vit_tiny"}


def _module(name: str):
    spec = spec_from_file_location(f"{name}_s2m", Path(__file__).resolve().parent / f"{name}.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M5_CONFIG = Path("configs/p6_m5_v1.yaml")
TESTS = Path("configs/p6_stage2_tests_v1.yaml")
GALAXY_RUNGS_KEY = "cluster_by_galaxy_on"


def final_split(repo: Path, split: str, log=print, config: Path = FINAL):
    """A training-config split (train or val), re-rendered and checked against the hashes that config records
    (stage 1: results/p4/final_data_hashes_v1.json; M5: results/p6/stage2_data_mac_hashes_v1.json)."""
    from lenser.baselines import _recorded_splits, prepare_sim
    from lenser.data import digest

    cfg = yaml.safe_load((repo / config).read_text())
    sc_full = {**cfg["sim"], "expected_hashes": str(repo / cfg["sim"]["expected_hashes"])}
    rec = _recorded_splits(sc_full, Path(sc_full["expected_hashes"]))[split]
    sc = {**cfg["sim"], "splits": {split: cfg["sim"]["splits"][split]}, "expected_hashes": None}
    if "expected_hash_names" in sc:
        sc.pop("expected_hash_names")
    data, info = prepare_sim({"name": cfg["name"], "sim": sc}, log=log, keep_hashes=True)
    if digest(info["hashes"][split]) != rec["digest"] or info["hashes"][split] != rec["hashes"]:
        raise SystemExit(f"the re-rendered {split} split differs from the recorded hashes")
    return data[split]


def entropy(p):
    return -np.sum(p * np.log(np.clip(p, 1e-300, None)), axis=1)


def ensemble_scores(member_probs: list[np.ndarray], member_ranks: list[np.ndarray], y, thr_rank: float) -> dict:
    """Metrics of the pooled members' probabilities, and abstention by M1 and by the softmax family."""
    from lenser import stage2 as S
    from lenser.stage2_stats import augrc_tied as augrc          # ties by expectation, as the statistics (D-148)

    p = np.mean(member_probs, axis=0)
    idx = np.arange(len(y))
    pred, conf = p.argmax(1), p.max(1)
    wrong = pred != y
    unf = np.mean(member_ranks, axis=0)
    mi = entropy(p) - np.mean([entropy(m) for m in member_probs], axis=0)
    answer = unf <= thr_rank
    return {"worst_class_brier": S.worst_class_brier(p, y), "class_brier": S.class_brier(p, y),
            "brier": float(S.brier_per_image(p, y).mean()),
            "nll_exact": float(-np.mean(np.log(np.clip(p[idx, y], 1e-300, None)))),
            "accuracy": float(np.mean(~wrong)), "confident_error_rate": float(np.mean(wrong & (conf > 0.9)) / max(np.mean(wrong), 1e-12)),
            "augrc_m1": float(augrc(p, y, -unf)), "augrc_msp": float(augrc(p, y, conf)),
            "augrc_entropy": float(augrc(p, y, -entropy(p))), "augrc_mutual_information": float(augrc(p, y, -mi)),
            "m1_at_threshold": S.selective_risk(p, y, answer)}


def run_fix3(repo: Path, ladder_path: Path, device_name: str = "auto", log=print) -> dict:
    """H-M5c's comparator: the fix-3 ensemble's probabilities on the H-M5c rungs of the sealed v2 ladder."""
    from lenser import evaluate as E
    from lenser import ladder as L
    from lenser import stage2 as S
    from lenser.hashing import file_sha256
    from lenser.seal import open_sealed_set_stage2, stage2_model_path
    from lenser.train import predict_logits, pick_device

    pm = _module("p5_predict")
    s2 = yaml.safe_load((repo / STAGE2).read_text())
    hm = yaml.safe_load((repo / TESTS).read_text())["h_m5c"]
    ladder = yaml.safe_load((repo / ladder_path).read_text())
    rungs = [r for r in ladder["rungs"] if r in hm["rungs"]]
    if sorted(rungs) != sorted(hm["rungs"]):
        raise SystemExit(f"the ladder lacks the H-M5c rungs {hm['rungs']}")
    device = pick_device(device_name)
    galaxy_rungs = set(s2["statistics"][GALAXY_RUNGS_KEY])
    first = repo / "data" / "sealed" / L.set_name(ladder, rungs[0])
    manifest = {k: v for k, v in open_sealed_set_stage2(first, repo)["stage2_models"].items() if hm["comparator_models"] in k}
    if len(manifest) != 5:
        raise SystemExit(f"expected the 5 fix-3 models in the stage-2 manifest, found {sorted(manifest)}")
    members = {}
    for r in rungs:
        d = repo / "data" / "sealed" / L.set_name(ladder, r)
        opened = open_sealed_set_stage2(d, repo)
        data = E.load_sealed_rung(d, ladder, opened, meta_keys=("source_galaxy",) if r in galaxy_rungs else ())
        y = np.asarray(data["labels"]).astype(int)
        for rel in sorted(manifest):
            name, seed = pm.parse_model_file(rel)
            model, mean, std, recorded = pm.load_frozen(stage2_model_path(rel, opened, repo), device)
            if recorded != name or name != "resnet18_pt":
                raise ValueError(f"{rel}: checkpoint says {recorded!r}")
            m = members.setdefault(f"fix3__s{seed}", {"rel": rel, "arrays": {"labels": y, "lens": np.asarray(data["lens"])}})
            if not np.array_equal(m["arrays"]["labels"], y) or not np.array_equal(m["arrays"]["lens"], data["lens"]):
                raise ValueError(f"{r}: labels or lens ids differ in order from {rungs[0]}")
            m["arrays"][f"{r}__p0"] = S.softmax(predict_logits(model, data["images"], mean, std, device)).astype(np.float32)
            if r in galaxy_rungs:
                m["arrays"][f"{r}__galaxy"] = np.asarray(data["meta"]["source_galaxy"]).astype(np.int64)
        log(f"{r}: fix-3 members done")
    out = {"stage": "confirm", "ladder": str(ladder_path), "models": "fix3", "rungs_evaluated": rungs, "files": {}}
    cache = repo / "data/cache/p6_stage2_methods" / (ladder["name"] + "__fix3")
    cache.mkdir(parents=True, exist_ok=True)
    for key, m in sorted(members.items()):
        f = cache / f"{key}.npz"
        np.savez_compressed(f, **m["arrays"])
        out["files"][key] = {"path": str(f.relative_to(repo)), "sha256": file_sha256(f), "model_sha256": manifest[m["rel"]]}
    out["device"] = str(device)
    return out


def run(repo: Path, ladder_path: Path, stage: str, device_name: str = "auto", log=print, models: str = "stage1") -> dict:
    import torch

    from lenser import evaluate as E
    from lenser import ladder as L
    from lenser import stage2 as S
    from lenser.hashing import file_sha256
    from lenser.train import pick_device
    from lenser.uncertainty import fit_temperature

    pf, pm = _module("p6_features"), _module("p5_predict")
    s2 = yaml.safe_load((repo / STAGE2).read_text())
    ladder = yaml.safe_load((repo / ladder_path).read_text())
    device = pick_device(device_name)
    if stage == "dev":
        from lenser.seal import frozen_model_path, open_sealed_set

        def opener(d):
            return open_sealed_set(d, repo_root=repo)
    else:
        from lenser.seal import frozen_model_path, open_sealed_set_stage2

        def opener(d):
            return open_sealed_set_stage2(d, repo_root=repo)
    if models == "m5" and stage != "confirm":
        raise SystemExit("the M5 models are evaluated only at the confirm stage")
    rungs = list(ladder["rungs"])
    first = repo / "data" / "sealed" / L.set_name(ladder, rungs[0])
    if models == "m5":
        from lenser.seal import stage2_model_path

        manifest = {k: v for k, v in opener(first)["stage2_models"].items() if "/p6_m5_v1/" in k}
        model_path = lambda rel, opened: stage2_model_path(rel, opened, repo)            # noqa: E731
        Xtr, ytr = final_split(repo, "train", log=log, config=M5_CONFIG)
        Xv, yv = final_split(repo, "val", log=log, config=M5_CONFIG)
    else:
        manifest = opener(first)["frozen_models"]
        model_path = lambda rel, opened: frozen_model_path(rel, opened, repo)            # noqa: E731
        Xtr, ytr = final_split(repo, "train", log=log)
        Xv, yv = final_split(repo, "val", log=log)
    galaxy_rungs = set(s2["statistics"][GALAXY_RUNGS_KEY])
    grid = np.logspace(s2["m2"]["prior_grid"]["log10_min"], s2["m2"]["prior_grid"]["log10_max"], s2["m2"]["prior_grid"]["n"])
    members, t0 = {}, time.time()
    for rel in sorted(manifest):
        name, seed = pm.parse_model_file(rel)
        model, mean, std, recorded = pm.load_frozen(model_path(rel, opener(first)), device)
        if recorded != name:
            raise ValueError(f"{rel}: checkpoint says {recorded!r}")
        Ftr, _ = pf.features(model, Xtr, mean, std, device)
        Fv, Zv = pf.features(model, Xv, mean, std, device)
        rmd = S.RelativeMahalanobis(Ftr, ytr, ridge_scale=float(s2["m1"]["ridge_scale"]))
        ref = rmd.score(Fv)
        head = model.vit.get_classifier() if hasattr(model, "vit") else model.fc
        W, b = head.weight.detach().float().cpu().numpy(), head.bias.detach().float().cpu().numpy()
        if models == "m5":
            la, sel = None, {"tau": None}
        else:
            la = S.LastLayerLaplace(W, b, Ftr)
            sel = la.select_prior(Fv, yv, grid=grid)
        T = fit_temperature(Zv, yv)
        key = f"{'m5' if models == 'm5' else UNIT_OF_MODEL[name]}__s{seed}"
        members[key] = {"model": model, "mean": mean, "std": std, "rmd": rmd, "ref": ref, "laplace": la,
                        "prior": sel["tau"], "T": float(T), "rel": rel, "arrays": {}}
        del Ftr
        log(f"{key}: fitted (tau {sel['tau']}, T {T:.3f}), {time.time() - t0:.0f} s")
    del Xtr
    # M1's threshold: the coverage quantile of the ENSEMBLE score (mean of member ranks) on R0 validation
    thresholds = {}
    for u in sorted({k.split("__s")[0] for k in members}):
        ks = [k for k in sorted(members) if k.startswith(u + "__")]
        val_ens = np.mean([S.rank_against(members[k]["ref"], members[k]["ref"]) for k in ks], axis=0)
        thresholds[u] = S.threshold_for_coverage(val_ens, float(s2["m1"]["coverage"]))
    out = {"stage": stage, "ladder": str(ladder_path), "m1_thresholds": thresholds, "members": {k: {"prior_precision": m["prior"], "temperature": m["T"]}
                                                                   for k, m in members.items()}, "rungs": {}, "files": {}}
    for r in rungs:
        d = repo / "data" / "sealed" / L.set_name(ladder, r)
        opened = opener(d)
        data = E.load_sealed_rung(d, ladder, opened, meta_keys=("source_galaxy",) if r in galaxy_rungs else ())
        y = np.asarray(data["labels"]).astype(int)
        per = {}
        for key, m in members.items():
            model_path(m["rel"], opened)                                  # re-hashed for this rung
            F, Z = pf.features(m["model"], data["images"], m["mean"], m["std"], device)
            p0 = S.softmax(Z)
            p4 = S.softmax(Z / m["T"])
            p2 = m["laplace"].predict(F) if m["laplace"] is not None else p0
            rk = S.rank_against(m["rmd"].score(F), m["ref"])
            per[key] = (p0, p4, p2, rk)
            m["arrays"].update({f"{r}__p0": p0.astype(np.float32), f"{r}__p4": p4.astype(np.float32),
                                f"{r}__p2": p2.astype(np.float32), f"{r}__rank": rk.astype(np.float32)})
            if r == rungs[0]:
                m["arrays"]["lens"] = np.asarray(data["lens"])
                m["arrays"]["labels"] = y
            if r in galaxy_rungs:
                m["arrays"][f"{r}__galaxy"] = np.asarray(data["meta"]["source_galaxy"]).astype(np.int64)
        res = {}
        for u in sorted({k.split("__s")[0] for k in members}):
            ks = [k for k in sorted(per) if k.startswith(u + "__")]
            thr = thresholds[u]
            ranks = [per[k][3] for k in ks]
            if models == "m5":
                res[u] = {"M5": ensemble_scores([per[k][0] for k in ks], ranks, y, thr)}
            else:
                res[u] = {"M0": ensemble_scores([per[k][0] for k in ks], ranks, y, thr),
                          "M4": ensemble_scores([per[k][1] for k in ks], ranks, y, thr),
                          "M2": ensemble_scores([per[k][2] for k in ks], ranks, y, thr)}
        out["rungs"][r] = res
        log(f"{r}: done, {time.time() - t0:.0f} s")
        del data
    cache = repo / "data/cache/p6_stage2_methods" / (ladder["name"] + ("__m5" if models == "m5" else ""))
    cache.mkdir(parents=True, exist_ok=True)
    for key, m in members.items():
        f = cache / f"{key}.npz"
        np.savez_compressed(f, **m["arrays"])
        out["files"][key] = {"path": str(f.relative_to(repo)), "sha256": file_sha256(f), "model_sha256": manifest[m["rel"]]}
    out["device"] = str(device)
    return out


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ladder", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stage", choices=["dev", "confirm"], default="dev")
    ap.add_argument("--models", choices=["stage1", "m5", "fix3"], default="stage1")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    want = {"confirm": "configs/p6_ladder_v2.yaml", "dev": "configs/p4_ladder_v1.yaml"}[args.stage]
    if Path(args.ladder).as_posix() != want:                                                       # D-151
        raise SystemExit(f"the {args.stage} stage runs on {want}, not {args.ladder}")
    s2 = yaml.safe_load((repo / STAGE2).read_text())
    prov = provenance.collect(seed=0, config={"stage2": s2, "ladder": args.ladder, "stage": args.stage, "models": args.models},
                              dataset_version=f"{args.ladder} ({args.stage})", entry_point=__file__, repo_root=repo,
                              packages=(*provenance.DEFAULT_PACKAGES, "torchvision", "timm", "astropy", "scipy"))
    code_at_start = provenance.code_fingerprint(repo)
    if args.models == "fix3":
        if args.stage != "confirm":
            raise SystemExit("the fix-3 models are evaluated on v2 only at the confirm stage")
        res = run_fix3(repo, Path(args.ladder), args.device)
    else:
        res = run(repo, Path(args.ladder), args.stage, args.device, models=args.models)
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    print(f"p6_stage2_methods: wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
