#!/usr/bin/env python3
"""P6 POST HOC (D-127 items 7-8, D-129): feature-space and pixel diagnostics of the frozen models on the v1 ladder.
Nothing here is a registered test. The v1 sealed sets are, for stage 2, a declared development set (D-127).

Reference data: the final R0 VALIDATION split (p4_final_v1 split 1, 3,000 per class), re-rendered and checked
against results/p4/final_data_hashes_v1.json. For every frozen model (lenser.seal.frozen_model_path):

- penultimate features (ResNet: the 512-d pooled features before `fc`; ViT: timm's pre-logits token, 192-d);
- class-conditional Gaussians with one shared covariance fitted on the reference features, and one background
  Gaussian over all reference features (Lee et al. 2018; relative Mahalanobis, Ren et al. 2021: leads, see
  docs/research/P6_stage2_research.md);
- on every sealed rung (lenser.seal.open_sealed_set + lenser.evaluate.load_sealed_rung):
  * `shift_auroc`: AUROC of the relative Mahalanobis score for telling the rung's images from R0's (0.5 = the
    features cannot tell this rung from clean images);
  * `failure_auroc`: AUROC for ranking the model's own errors above its correct answers, for the softmax confidence
    (higher = more trusted) and for the relative Mahalanobis score (lower = more trusted);
  * `nearest_class_shares`: for each true class, the share of images whose nearest class mean (in feature space)
    is each class; on the realistic-subhalo rungs this shows whether true cdm images sit in the no_sub cluster.
- pixel statistics of every rung's images as the models see them (min-max scaled): per-image mean, standard
  deviation, median (background level) and 99th percentile, summarised by their medians per class.

Usage: python scripts/p6_features.py results/p6/features_v1.json [--device auto]
"""

from __future__ import annotations

import argparse
import sys
import time
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import yaml

LADDER = Path("configs/p4_ladder_v1.yaml")
FINAL = Path("configs/p4_final_models_v1.yaml")
CACHE = Path("data/cache/p6_features")
UNIT_OF_MODEL = {"resnet18": "resnet18_scratch", "resnet18_pt": "resnet18_pt", "vit_tiny": "vit_tiny"}


def _predict_module():
    spec = spec_from_file_location("p5_predict_feat", Path(__file__).resolve().parent / "p5_predict.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def penultimate(model, x):
    """Features before the classifier, and the logits computed from them."""
    import torch.nn.functional as F

    if hasattr(model, "vit"):
        if x.shape[-1] != 224 or x.shape[-2] != 224:
            x = F.interpolate(x, size=(224, 224), mode="bilinear", align_corners=False)
        f = model.vit.forward_head(model.vit.forward_features(x), pre_logits=True)
        return f, model.vit.get_classifier()(f)
    from lenser.dann import resnet_features

    f = resnet_features(model, x)
    return f, model.fc(f)


def features(model, X, mean, std, device, batch=512):
    import torch

    from lenser.train import _batches, _to_tensor

    model.eval()
    F_, Z = [], []
    with torch.no_grad():
        for idx in _batches(len(X), batch):
            f, z = penultimate(model, _to_tensor(X, idx, mean, std, device))
            F_.append(f.float().cpu().numpy())
            Z.append(z.float().cpu().numpy())
    return np.concatenate(F_).astype(np.float64), np.concatenate(Z).astype(np.float64)


class Gaussians:
    """Class means with one shared covariance, plus one background Gaussian (relative Mahalanobis)."""

    def __init__(self, F, y, ridge: float = 1e-6):
        self.classes = np.unique(y)
        self.means = np.stack([F[y == c].mean(axis=0) for c in self.classes])
        R = F - self.means[np.searchsorted(self.classes, y)]
        cov = R.T @ R / len(F)
        self.prec = np.linalg.inv(cov + ridge * np.trace(cov) / len(cov) * np.eye(len(cov)))
        self.mu0 = F.mean(axis=0)
        C0 = np.cov(F, rowvar=False, bias=True)
        self.prec0 = np.linalg.inv(C0 + ridge * np.trace(C0) / len(C0) * np.eye(len(C0)))

    def class_distances(self, F):
        d = F[:, None, :] - self.means[None]
        return np.einsum("nkd,de,nke->nk", d, self.prec, d)

    def relative(self, F):
        """min over classes of the class Mahalanobis distance minus the background distance (higher = less familiar)."""
        d0 = F - self.mu0
        return self.class_distances(F).min(axis=1) - np.einsum("nd,de,ne->n", d0, self.prec0, d0)


def pixel_stats(X, y) -> dict:
    X = np.asarray(X, np.float32).reshape(len(X), -1)
    per = {"mean": X.mean(1), "std": X.std(1), "median": np.median(X, axis=1), "p99": np.percentile(X, 99, axis=1)}
    return {k: {int(c): float(np.median(v[y == c])) for c in np.unique(y)} for k, v in per.items()}


def reference_val(repo: Path, log=print):
    """The final validation split (split 1), checked against the hashes recorded before the tag."""
    from lenser.baselines import prepare_sim

    cfg = yaml.safe_load((repo / FINAL).read_text())
    sc = {**cfg["sim"], "splits": {"val": cfg["sim"]["splits"]["val"]},
          "expected_hashes": str(repo / cfg["sim"]["expected_hashes"])}
    from lenser.results_io import read_results

    rec = read_results(Path(sc["expected_hashes"]))["results"]["splits"]["val"]
    data, info = prepare_sim({"name": cfg["name"], "sim": {**sc, "expected_hashes": None}}, log=log, keep_hashes=True)
    from lenser.data import digest

    if digest(info["hashes"]["val"]) != rec["digest"] or info["hashes"]["val"] != rec["hashes"]:
        raise SystemExit("the re-rendered validation split differs from the recorded hashes")
    return data["val"]


def run(repo: Path, device_name: str = "auto", log=print) -> dict:
    from lenser import evaluate as E
    from lenser import ladder as L
    from lenser.confirmatory import auc
    from lenser.hashing import file_sha256
    from lenser.seal import frozen_model_path, open_sealed_set
    from lenser.train import pick_device

    pm = _predict_module()
    device = pick_device(device_name)
    ladder = yaml.safe_load((repo / LADDER).read_text())
    Xv, yv = reference_val(repo, log=log)
    rungs = list(ladder["rungs"])
    first = repo / "data" / "sealed" / L.set_name(ladder, rungs[0])
    manifest = open_sealed_set(first, repo_root=repo)["frozen_models"]
    models, t0 = {}, time.time()
    for rel in sorted(manifest):                       # every model loaded once, its reference Gaussians fitted once
        name, seed = pm.parse_model_file(rel)
        opened0 = open_sealed_set(first, repo_root=repo)
        model, mean, std, recorded = pm.load_frozen(frozen_model_path(rel, opened0, repo), device)
        if recorded != name:
            raise ValueError(f"{rel}: checkpoint says {recorded!r}")
        Fv, _ = features(model, Xv, mean, std, device)
        models[f"{UNIT_OF_MODEL[name]}__s{seed}"] = {"model": model, "mean": mean, "std": std, "G": Gaussians(Fv, yv),
                                                     "rel": rel, "arrays": {}, "res": {}}
    out = {"pixel_stats": {"R0_validation": pixel_stats(Xv, yv)}, "models": {}, "files": {}}
    del Xv
    s_r0 = {}
    for r in ["R0"] + [x for x in rungs if x != "R0"]:     # R0 first: the shift AUROC compares every rung with it
        d = repo / "data" / "sealed" / L.set_name(ladder, r)
        opened = open_sealed_set(d, repo_root=repo)
        data = E.load_sealed_rung(d, ladder, opened)
        y = data["labels"]
        out["pixel_stats"][r] = pixel_stats(data["images"], y)
        for key, m in models.items():
            frozen_model_path(m["rel"], opened, repo)            # still the frozen file, re-hashed for this rung
            Fr, Zr = features(m["model"], data["images"], m["mean"], m["std"], device)
            G = m["G"]
            rel_m = G.relative(Fr)
            near = G.classes[G.class_distances(Fr).argmin(axis=1)]
            z = Zr - Zr.max(axis=1, keepdims=True)
            p = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)
            correct = p.argmax(axis=1) == y
            if r == "R0":
                s_r0[key] = rel_m
            pos = np.r_[np.zeros(len(s_r0[key])), np.ones(len(rel_m))].astype(bool)
            m["res"][r] = {"shift_auroc": None if r == "R0" else float(auc(np.r_[s_r0[key], rel_m], pos)),
                           "failure_auroc_confidence": float(auc(-p.max(axis=1), ~correct)),
                           "failure_auroc_relative_mahalanobis": float(auc(rel_m, ~correct)),
                           "accuracy": float(correct.mean()),
                           "median_relative_mahalanobis": float(np.median(rel_m)),
                           "nearest_class_shares": {int(c): (np.bincount(near[y == c], minlength=3) / int(np.sum(y == c))).tolist()
                                                    for c in np.unique(y)}}
            m["arrays"][f"{r}__relative_mahalanobis"] = rel_m.astype(np.float32)
            m["arrays"][f"{r}__nearest_class"] = near.astype(np.int8)
            if r == "R0":
                m["arrays"]["lens_R0"] = data["lens"]
        log(f"{r}: {len(models)} models, {time.time() - t0:.0f} s so far")
        del data
    CACHE.mkdir(parents=True, exist_ok=True)
    for key, m in models.items():
        path = CACHE / f"{key}.npz"
        np.savez_compressed(path, **m["arrays"])
        out["models"][key] = m["res"]
        out["files"][key] = {"path": path.as_posix(), "sha256": file_sha256(path), "model_sha256": manifest[m["rel"]]}
    out["device"] = str(device)
    return out


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    prov = provenance.collect(seed=0, config={"name": "p6_features_v1", "post_hoc": True, "decision": "D-129"},
                              dataset_version="sealed ladder p4_ladder_v1 (prereg-v1) + final validation split",
                              entry_point=__file__, repo_root=repo,
                              packages=(*provenance.DEFAULT_PACKAGES, "torchvision", "timm", "astropy", "scipy"))
    code_at_start = provenance.code_fingerprint(repo)
    res = {"post_hoc": True, **run(repo, args.device)}
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    print(f"p6_features: wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
