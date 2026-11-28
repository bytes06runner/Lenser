#!/usr/bin/env python3
"""Stage-2 checks K1 and K2 (docs/preregistration_v2_draft.md §1; configs/p6_stage2_v1.yaml; D-143). Run only after
`models-frozen-v2` (lenser.seal.require_stage2), with every model loaded through lenser.seal.stage2_model_path.

- K2 (realistic-CDM separability): the 3 K2 models on the registered fresh K2 test split (k2_test, stored, its file
  and image hashes checked against the committed record). Statistic: the AUROC of the pooled probability of cdm for
  telling true cdm from true no_sub images, with a 95% interval from resampling the seeds (with replacement) and the
  images (stratified by class) together, 20,000 resamples. Reading (registered): "separated by this network" if the
  lower bound is above 0.65, "not separated by this network" if the upper bound is below 0.55, "inconclusive"
  otherwise.
- K1 (achieved in-domain reference, descriptive): each K1 model on its family's most severe v2 rung (opened through
  lenser.seal.open_sealed_set_stage2): worst-class Brier, overall Brier and accuracy, beside M0 resnet18_pt's (from the
  confirm-stage methods file).

Usage: python scripts/p6_stage2_checks.py --methods results/p6/stage2_confirm_v1.json --out results/p6/stage2_checks_v1.json
"""

from __future__ import annotations

import argparse
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import yaml

STAGE2 = Path("configs/p6_stage2_v1.yaml")
K1_RUNG = {"F1": "F1_psf_0.6", "F2": "F2_noise_x8", "F3": "F3_lens_large", "F4": "F4_cosmos", "R4a": "R4a"}


def _module(name: str):
    spec = spec_from_file_location(f"{name}_checks", Path(__file__).resolve().parent / f"{name}.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def k2_auc_interval(member_probs: list[np.ndarray], y: np.ndarray, n_boot: int, seed: int,
                    cdm: int = 1, no_sub: int = 0) -> dict:
    """AUROC of pooled p(cdm) for cdm vs no_sub, with a seed-and-image bootstrap interval."""
    from lenser.confirmatory import auc

    keep = np.isin(y, [cdm, no_sub])
    yy = y[keep]
    P = np.stack([p[keep, cdm] for p in member_probs])
    est = float(auc(P.mean(0), yy == cdm))
    rng = np.random.default_rng(seed)
    idx = {c: np.flatnonzero(yy == c) for c in (cdm, no_sub)}
    vals = np.empty(n_boot)
    for k in range(n_boot):
        s = rng.integers(0, len(member_probs), len(member_probs))
        rows = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in idx.values()])
        vals[k] = auc(P[s][:, rows].mean(0), yy[rows] == cdm)
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return {"auc": est, "ci95": [float(lo), float(hi)], "n_boot": int(n_boot)}


def k2_reading(ci, cfg) -> str:
    r = cfg["statistics"]["k2_reading"]
    if ci[0] > r["separated_lower_above"]:
        return "separated by this network"
    if ci[1] < r["not_separated_upper_below"]:
        return "not separated by this network"
    return "inconclusive"


def cut_level(repo: Path) -> str | None:
    """The GPU cut level recorded in models/FROZEN_MANIFEST_v2.json at `models-frozen-v2` (None, "k1" or "k1+k2")."""
    import json
    import subprocess

    from lenser.seal import FROZEN_V2_MANIFEST, FROZEN_V2_TAG

    shown = subprocess.run(["git", "-C", str(repo), "show", f"refs/tags/{FROZEN_V2_TAG}:{FROZEN_V2_MANIFEST}"],
                           capture_output=True, text=True, check=True)
    return json.loads(shown.stdout).get("gpu_cut_level")


def expected_runs(cfg: dict, level: str | None) -> tuple[list[str], list]:
    """K1 families and K2 seeds the freeze must hold under the registered cut rule (plan §7; D-148)."""
    cut = cfg["gpu_cut_rule"]
    fams = [f for f in K1_RUNG if level is None or f in cut["k1_keep"]]
    seeds = cut["k2_seeds_if_cut"] if level == "k1+k2" else cfg["k2_seeds"]
    return fams, list(seeds)


def run(repo: Path, methods: dict, device_name: str = "auto", log=print) -> dict:
    from lenser import evaluate as E
    from lenser import ladder as L
    from lenser import stage2 as S
    from lenser.baselines import prepare_npz
    from lenser.confirmatory import derive_seed
    from lenser.seal import open_sealed_set_stage2, require_stage2, stage2_model_path
    from lenser.train import pick_device, predict_logits

    pm = _module("p5_predict")
    cfg = yaml.safe_load((repo / STAGE2).read_text())
    ladder = yaml.safe_load((repo / cfg["ladder"]).read_text())
    device = pick_device(device_name)
    models = require_stage2(repo)["stage2"]
    opened = {"stage2_models": models}
    out = {"k2": {}, "k1": {}}
    k2cfg = yaml.safe_load((repo / "configs/p6_k2_v1.yaml").read_text())
    rec = k2cfg["npz"]["splits"]["train"]["record"]
    data, _ = prepare_npz({"name": "k2_test", "npz": {"splits": {"test": {"set": "k2_test", "record": rec}}}}, repo,
                          [repo / "data/cache/p6_stage2", "/kaggle/input"], log=log)
    Xt, yt = data["test"]
    probs = []
    for rel in sorted(k for k in models if "/p6_k2_v1/" in k):
        m, mean, std, _ = pm.load_frozen(stage2_model_path(rel, opened, repo), device)
        probs.append(S.softmax(predict_logits(m, Xt, mean, std, device)))
    level = cut_level(repo)
    fams, k2_seeds = expected_runs(cfg, level)
    out["gpu_cut_level"] = level
    if len(probs) != len(k2_seeds):
        raise SystemExit(f"expected {len(k2_seeds)} K2 models, found {len(probs)}")
    iv = k2_auc_interval(probs, yt.astype(int), int(cfg["statistics"]["bootstrap_resamples"]), derive_seed("stage2-K2"))
    reading = k2_reading(iv["ci95"], cfg) if len(probs) > 1 else "inconclusive (1 seed after the GPU cut)"
    out["k2"] = {**iv, "reading": reading, "worst_class_brier": S.worst_class_brier(np.mean(probs, 0), yt)}
    log(f"K2: AUC {iv['auc']:.3f} [{iv['ci95'][0]:.3f}, {iv['ci95'][1]:.3f}] -> {out['k2']['reading']}")
    m0 = methods["rungs"]
    for fam, rung in ((f, K1_RUNG[f]) for f in fams):
        rel = [k for k in models if f"/p6_k1_{fam}_v1/" in k]
        if len(rel) != 1:
            raise SystemExit(f"K1 {fam}: expected one model, found {rel}")
        d = repo / "data/sealed" / L.set_name(ladder, rung)
        op = open_sealed_set_stage2(d, repo)
        rd = E.load_sealed_rung(d, ladder, op)
        m, mean, std, _ = pm.load_frozen(stage2_model_path(rel[0], op, repo), device)
        p = S.softmax(predict_logits(m, rd["images"], mean, std, device))
        y = rd["labels"].astype(int)
        out["k1"][fam] = {"rung": rung, "worst_class_brier": S.worst_class_brier(p, y),
                          "brier": float(S.brier_per_image(p, y).mean()), "accuracy": float(np.mean(p.argmax(1) == y)),
                          "m0_resnet18_pt": {k: m0[rung]["resnet18_pt"]["M0"][k] for k in ("worst_class_brier", "brier", "accuracy")}}
        log(f"K1 {fam} on {rung}: worst-class Brier {out['k1'][fam]['worst_class_brier']:.3f}")
    return out


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--methods", required=True, help="the confirm-stage methods results (M0 on v2)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    doc = read_results(Path(args.methods))
    if doc["provenance"].get("git_dirty") or doc["results"]["stage"] != "confirm":
        raise SystemExit("--methods must be a clean confirm-stage results file")
    prov = provenance.collect(seed=0, config={"name": "p6_stage2_checks_v1", "methods": args.methods},
                              dataset_version="v2 ladder + K2 test split", entry_point=__file__, repo_root=repo,
                              packages=(*provenance.DEFAULT_PACKAGES, "torchvision"))
    code_at_start = provenance.code_fingerprint(repo)
    res = run(repo, doc["results"], args.device)
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    print(f"p6_stage2_checks: wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
