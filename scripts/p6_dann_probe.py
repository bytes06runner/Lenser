#!/usr/bin/env python3
"""P6 POST HOC (D-127 item 6, D-131): did DANN (fix 4) make source and target images look alike to the network?

On NON-SEALED images only: the final R0 validation split (source, re-rendered and checked against the recorded
hashes) and the DANN target's held-out diagnostic images (per-class indices 10,000-10,999, checked against the
render record; labels never read). For the three DANN models (weights checked against the hashes their training
run recorded; not yet frozen, so no sealed set is involved) and, for comparison, the three original frozen
resnet18_pt models with the same seeds:

- `domain_head_auc` (DANN only): AUROC of the kept domain head for telling target from source, and |AUC - 0.5|
  (a value far below 0.5 also means the domains are separable, with the sign flipped);
- `probe_auc`: a fresh logistic-regression probe on the frozen penultimate features, 5-fold cross-validated AUROC
  for source vs target (0.5 = the features carry no domain information a linear probe can use).

Usage: python scripts/p6_dann_probe.py results/p6/dann_probe_v1.json
"""

from __future__ import annotations

import argparse
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np

FIX4 = Path("results/kaggle/p6_fix4_dann_v1/v1/results.json")
FIX4_MODELS = Path("models/p6_fix4")
RENDER = Path("results/p6/fix_data_render_v1.json")


def _module(name: str):
    spec = spec_from_file_location(f"{name}_probe", Path(__file__).resolve().parent / f"{name}.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def target_diagnostic(repo: Path) -> np.ndarray:
    from lenser.dann import target_indices
    from lenser.hashing import file_sha256
    from lenser.results_io import read_results

    rec = read_results(repo / RENDER)["results"]["sets"]["dann_target"]
    path = repo / rec["path"]
    if file_sha256(path) != rec["sha256"]:
        raise SystemExit(f"{path}: differs from the render record")
    with np.load(path) as z:
        X = z["images"]
    return X[target_indices(11000, 3, 10000, 11000)]


def probe_auc(Fs: np.ndarray, Ft: np.ndarray, seed: int = 0, l2: float = 1e-3) -> float:
    """5-fold cross-validated AUROC of a logistic-regression probe (lenser.confirmatory.fit_logistic, standardised
    features, L2 penalty), target = positive; folds stratified by domain."""
    from lenser.confirmatory import auc, fit_logistic, predict_logistic

    X = np.r_[Fs, Ft]
    y = np.r_[np.zeros(len(Fs)), np.ones(len(Ft))].astype(int)
    rng = np.random.default_rng(seed)
    fold = np.empty(len(y), int)
    for c in (0, 1):
        idx = np.flatnonzero(y == c)
        fold[idx] = rng.permutation(np.arange(len(idx)) % 5)
    score = np.empty(len(y))
    for k in range(5):
        te = fold == k
        model = fit_logistic(X[~te], y[~te], l2, n_classes=2)
        score[te] = predict_logistic(model, X[te])[:, 1]
    return float(auc(score, y.astype(bool)))


def run(repo: Path, device_name: str = "auto", log=print) -> dict:
    import torch

    from lenser.confirmatory import auc
    from lenser.dann import domain_head, resnet_features
    from lenser.hashing import file_sha256
    from lenser.models import build_model
    from lenser.results_io import read_results
    from lenser.seal import frozen_model_path, require_frozen_models
    from lenser.train import pick_device

    pf, pm = _module("p6_features"), _module("p5_predict")
    device = pick_device(device_name)
    Xs, _ = pf.reference_val(repo, log=log)
    Xt = target_diagnostic(repo)
    fix4 = read_results(repo / FIX4)
    if fix4["provenance"]["git_dirty"]:
        raise SystemExit(f"{FIX4} is dirty")
    out = {"n_source": int(len(Xs)), "n_target": int(len(Xt)), "dann": {}, "original": {}}
    head_layers = tuple(fix4["provenance"]["config"]["train"]["head_layers"])
    for c in fix4["results"]["chunks"]:
        f = c["files"]["model"]
        path = repo / FIX4_MODELS / f["path"]
        if file_sha256(path) != f["sha256"]:
            raise SystemExit(f"{path}: differs from the hash its training run recorded")
        ck = torch.load(path, map_location="cpu", weights_only=False)
        m = build_model("resnet18_pt", pretrained=False)
        m.load_state_dict(ck["state_dict"])
        m = m.to(device).eval()
        h = domain_head(head_layers)
        h.load_state_dict(ck["domain_head_state_dict"])
        h = h.to(device).eval()
        Fs, _ = pf.features(m, Xs, ck["input_mean"], ck["input_std"], device)
        Ft, _ = pf.features(m, Xt, ck["input_mean"], ck["input_std"], device)
        with torch.no_grad():
            ds = h(torch.from_numpy(Fs).float().to(device)).squeeze(1).cpu().numpy()
            dt = h(torch.from_numpy(Ft).float().to(device)).squeeze(1).cpu().numpy()
        a = float(auc(np.r_[ds, dt], np.r_[np.zeros(len(ds)), np.ones(len(dt))].astype(bool)))
        out["dann"][str(c["seed"])] = {"domain_head_auc": a, "domain_head_abs_auc_minus_half": abs(a - 0.5),
                                       "probe_auc": probe_auc(Fs, Ft)}
        log(f"DANN seed {c['seed']}: head AUC {a:.3f}, probe AUC {out['dann'][str(c['seed'])]['probe_auc']:.3f}")
    models = require_frozen_models(repo)
    opened = {"frozen_models": models}
    for rel in sorted(models):
        name, seed = pm.parse_model_file(rel)
        if name != "resnet18_pt" or seed not in {int(c["seed"]) for c in fix4["results"]["chunks"]}:
            continue
        m, mean, std, _ = pm.load_frozen(frozen_model_path(rel, opened, repo), device)
        Fs, _ = pf.features(m, Xs, mean, std, device)
        Ft, _ = pf.features(m, Xt, mean, std, device)
        out["original"][str(seed)] = {"probe_auc": probe_auc(Fs, Ft)}
        log(f"original seed {seed}: probe AUC {out['original'][str(seed)]['probe_auc']:.3f}")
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
    prov = provenance.collect(seed=0, config={"name": "p6_dann_probe_v1", "post_hoc": True, "decision": "D-131"},
                              dataset_version="final validation split + DANN target diagnostic (non-sealed)",
                              entry_point=__file__, repo_root=repo,
                              packages=(*provenance.DEFAULT_PACKAGES, "torchvision", "astropy", "scipy"))
    code_at_start = provenance.code_fingerprint(repo)
    res = {"post_hoc": True, **run(repo, args.device)}
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    print(f"p6_dann_probe: wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
