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

Usage: python scripts/p6_stage2_methods.py --ladder configs/p4_ladder_v1.yaml --out results/p6/stage2_dev_v1.json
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


def final_split(repo: Path, split: str, log=print):
    """A final-model split (train or val), re-rendered and checked against results/p4/final_data_hashes_v1.json."""
    from lenser.baselines import prepare_sim
    from lenser.data import digest
    from lenser.results_io import read_results

    cfg = yaml.safe_load((repo / FINAL).read_text())
    rec = read_results(repo / cfg["sim"]["expected_hashes"])["results"]["splits"][split]
    sc = {**cfg["sim"], "splits": {split: cfg["sim"]["splits"][split]}, "expected_hashes": None}
    data, info = prepare_sim({"name": cfg["name"], "sim": sc}, log=log, keep_hashes=True)
    if digest(info["hashes"][split]) != rec["digest"] or info["hashes"][split] != rec["hashes"]:
        raise SystemExit(f"the re-rendered {split} split differs from the recorded hashes")
    return data[split]


def entropy(p):
    return -np.sum(p * np.log(np.clip(p, 1e-300, None)), axis=1)


def ensemble_scores(member_probs: list[np.ndarray], member_ranks: list[np.ndarray], y, thr_rank: float) -> dict:
    """Metrics of the pooled members' probabilities, and abstention by M1 and by the softmax family."""
    from lenser import stage2 as S
    from lenser.uncertainty import augrc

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
            "augrc_m1": float(augrc(p, y, confidence=-unf)), "augrc_msp": float(augrc(p, y)),
            "augrc_entropy": float(augrc(p, y, confidence=-entropy(p))), "augrc_mutual_information": float(augrc(p, y, confidence=-mi)),
            "m1_at_threshold": S.selective_risk(p, y, answer)}


def run(repo: Path, ladder_path: Path, stage: str, device_name: str = "auto", log=print) -> dict:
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
    rungs = list(ladder["rungs"])
    first = repo / "data" / "sealed" / L.set_name(ladder, rungs[0])
    manifest = opener(first)["frozen_models"]
    Xtr, ytr = final_split(repo, "train", log=log)
    Xv, yv = final_split(repo, "val", log=log)
    grid = np.logspace(s2["m2"]["prior_grid"]["log10_min"], s2["m2"]["prior_grid"]["log10_max"], s2["m2"]["prior_grid"]["n"])
    members, t0 = {}, time.time()
    for rel in sorted(manifest):
        name, seed = pm.parse_model_file(rel)
        model, mean, std, recorded = pm.load_frozen(frozen_model_path(rel, opener(first), repo), device)
        if recorded != name:
            raise ValueError(f"{rel}: checkpoint says {recorded!r}")
        Ftr, _ = pf.features(model, Xtr, mean, std, device)
        Fv, Zv = pf.features(model, Xv, mean, std, device)
        rmd = S.RelativeMahalanobis(Ftr, ytr, ridge_scale=float(s2["m1"]["ridge_scale"]))
        ref = rmd.score(Fv)
        head = model.vit.get_classifier() if hasattr(model, "vit") else model.fc
        W, b = head.weight.detach().float().cpu().numpy(), head.bias.detach().float().cpu().numpy()
        la = S.LastLayerLaplace(W, b, Ftr)
        sel = la.select_prior(Fv, yv, grid=grid)
        T = fit_temperature(Zv, yv)
        key = f"{UNIT_OF_MODEL[name]}__s{seed}"
        members[key] = {"model": model, "mean": mean, "std": std, "rmd": rmd, "ref": ref, "laplace": la,
                        "prior": sel["tau"], "T": float(T), "rel": rel, "arrays": {}}
        del Ftr
        log(f"{key}: fitted (tau {sel['tau']:.3g}, T {T:.3f}), {time.time() - t0:.0f} s")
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
        data = E.load_sealed_rung(d, ladder, opened)
        y = np.asarray(data["labels"]).astype(int)
        per = {}
        for key, m in members.items():
            frozen_model_path(m["rel"], opened, repo)
            F, Z = pf.features(m["model"], data["images"], m["mean"], m["std"], device)
            p0 = S.softmax(Z)
            p4 = S.softmax(Z / m["T"])
            p2 = m["laplace"].predict(F)
            rk = S.rank_against(m["rmd"].score(F), m["ref"])
            per[key] = (p0, p4, p2, rk)
            m["arrays"].update({f"{r}__p0": p0.astype(np.float32), f"{r}__p4": p4.astype(np.float32),
                                f"{r}__p2": p2.astype(np.float32), f"{r}__rank": rk.astype(np.float32)})
            if r == rungs[0]:
                m["arrays"]["lens"] = np.asarray(data["lens"])
                m["arrays"]["labels"] = y
        res = {}
        for u in sorted({k.split("__s")[0] for k in members}):
            ks = [k for k in sorted(per) if k.startswith(u + "__")]
            thr = thresholds[u]
            ranks = [per[k][3] for k in ks]
            res[u] = {"M0": ensemble_scores([per[k][0] for k in ks], ranks, y, thr),
                      "M4": ensemble_scores([per[k][1] for k in ks], ranks, y, thr),
                      "M2": ensemble_scores([per[k][2] for k in ks], ranks, y, thr)}
        out["rungs"][r] = res
        log(f"{r}: done, {time.time() - t0:.0f} s")
        del data
    cache = repo / "data/cache/p6_stage2_methods" / ladder["name"]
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
    ap.add_argument("--repo", default=".")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    s2 = yaml.safe_load((repo / STAGE2).read_text())
    prov = provenance.collect(seed=0, config={"stage2": s2, "ladder": args.ladder, "stage": args.stage},
                              dataset_version=f"{args.ladder} ({args.stage})", entry_point=__file__, repo_root=repo,
                              packages=(*provenance.DEFAULT_PACKAGES, "torchvision", "timm", "astropy", "scipy"))
    code_at_start = provenance.code_fingerprint(repo)
    res = run(repo, Path(args.ladder), args.stage, args.device)
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    print(f"p6_stage2_methods: wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
