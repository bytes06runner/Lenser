#!/usr/bin/env python3
"""P6 POST HOC (D-127): measures that the stage-1 fixes must be read with. Nothing here is a registered test.

From the existing frozen-model logits only (results/p5/predict_v1.json, every file re-hashed and in the sealed row
order), for each model unit's 5-seed ensemble on every rung:

- `summary`    accuracy, Brier score, NLL computed exactly in log space and NLL as `lenser.metrics.nll` clips it
               (probability floor 1e-12), the share of images whose true-class probability is below that floor,
               top-label ECE (15 equal-mass bins, as S5), predicted-class shares and mean confidence; beside the
               uniform predictor (NLL ln 3, Brier 2/3).
- `collapse`   per member: the largest predicted-class share and the mean confidence (a member that gives almost
               every image one class with confidence near 1 has collapsed; ECE is then at its ceiling).
- `fix1`       the registered order (pool the members, then one temperature fitted on the pooled R0-validation
               probabilities) and the other order (each member scaled by its own R0-validation temperature, then
               pooled), each against the uncorrected ensemble: change of Brier and exact NLL.
- `fix2`       ensemble minus mean of members, Brier and exact NLL (the NLL change can never be positive: -log is
               convex, so -log(mean p) <= mean(-log p) for every image).
- `fix5`       the registered condition-aware temperature at the rung's own (psf, sigma), on its 17 rungs.
- `seed_bootstrap` for each change above: a 95% interval from resampling BOTH the seeds (with replacement) and the
               images (stratified by true class), 1,000 resamples, temperatures and fit held fixed (stated).

Usage: python scripts/p6_posthoc.py --predict results/p5/predict_v1.json --s5 results/p6/s5_fix1_fix2_v1.json \
         --fix5 results/p6/fix5_fit_v1.json --out results/p6/posthoc_v1.json
"""

from __future__ import annotations

import argparse
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import yaml

UNIT_OF_MODEL = {"resnet18": "resnet18_scratch", "resnet18_pt": "resnet18_pt", "vit_tiny": "vit_tiny"}
UNITS = ("resnet18_scratch", "resnet18_pt", "vit_tiny")
SEEDS = (0, 1, 2, 3, 4)
CLIP = 1e-12
B_SEED = 1000


def _module(name: str):
    spec = spec_from_file_location(f"{name}_posthoc6", Path(__file__).resolve().parent / f"{name}.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------ log-space helpers


def log_softmax(z: np.ndarray) -> np.ndarray:
    z = np.asarray(z, np.float64)
    m = z.max(axis=1, keepdims=True)
    return z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))


def pooled_logp(logits: list[np.ndarray], temps: list[float] | None = None) -> np.ndarray:
    """log of the mean of the members' softmax(z / T), computed in log space (exact, no clip)."""
    ls = np.stack([log_softmax(z / (1.0 if temps is None else t)) for z, t in
                   zip(logits, temps or [1.0] * len(logits))])
    m = ls.max(axis=0)
    return m + np.log(np.exp(ls - m).sum(axis=0)) - np.log(len(logits))


def rescale(logp: np.ndarray, log_t: float) -> np.ndarray:
    """softmax(log p / T) in log space (an ensemble scaled after pooling)."""
    return log_softmax(logp * np.exp(-log_t))


def scores(logp: np.ndarray, y: np.ndarray) -> dict:
    from lenser import uncertainty as U

    p = np.exp(logp)
    idx = np.arange(len(y))
    pt = p[idx, y]
    onehot = np.zeros_like(p)
    onehot[idx, y] = 1.0
    pred = p.argmax(axis=1)
    return {"accuracy": float(np.mean(pred == y)), "brier": float(np.mean(((p - onehot) ** 2).sum(axis=1))),
            "nll_exact": float(-np.mean(logp[idx, y])),
            "nll_clipped": float(-np.mean(np.log(np.clip(pt, CLIP, 1.0)))),
            "share_at_clip": float(np.mean(pt < CLIP)),
            "ece_15_equal_mass": float(U.ece(p, y, n_bins=15, binning="equal_mass")),
            "predicted_shares": np.bincount(pred, minlength=p.shape[1]).astype(float).__truediv__(len(y)).tolist(),
            "mean_confidence": float(p.max(axis=1).mean())}


def bs_rows(y: np.ndarray, rng) -> np.ndarray:
    return np.concatenate([np.flatnonzero(y == c)[rng.integers(0, int(np.sum(y == c)), int(np.sum(y == c)))]
                           for c in np.unique(y)])


def _brier_nll(logp, y):
    p = np.exp(logp)
    idx = np.arange(len(y))
    onehot = np.zeros_like(p)
    onehot[idx, y] = 1.0
    return np.mean(((p - onehot) ** 2).sum(axis=1)), -np.mean(logp[idx, y])


def seed_bootstrap(change, logits: list[np.ndarray], y: np.ndarray, seed: int, n: int = B_SEED) -> dict:
    """95% interval of change(member logits subset, rows) -> (d_brier, d_nll), resampling seeds and images."""
    rng = np.random.default_rng(seed)
    vals = np.empty((n, 2))
    for k in range(n):
        s = rng.integers(0, len(logits), len(logits))
        rows = bs_rows(y, rng)
        vals[k] = change([logits[i][rows] for i in s], y[rows])
    lo, hi = np.percentile(vals, [2.5, 97.5], axis=0)
    return {"brier": [float(lo[0]), float(hi[0])], "nll_exact": [float(lo[1]), float(hi[1])], "n_resamples": n,
            "note": "seeds and images resampled; temperatures and the fix-5 fit held fixed"}


# ------------------------------------------------------------------ inputs


def load_logits(pred: dict, repo: Path, lens_order: np.ndarray | None = None) -> tuple[dict, dict, dict]:
    """{(unit, seed, rung): logits}, {rung: labels}, {rung: lens}; every file re-hashed; within a rung every model
    has the same labels and lens ids in the same order (and, if given, the sealed canonical order)."""
    from lenser.hashing import file_sha256

    L, Y, LENS = {}, {}, {}
    for key, f in sorted(pred["files"].items()):
        p = repo / f["path"]
        if file_sha256(p) != f["sha256"]:
            raise SystemExit(f"{p}: differs from the prediction record")
        rung, ms = key.split("/")
        model, seed = ms.rsplit("__s", 1)
        with np.load(p) as z:
            L[(UNIT_OF_MODEL[model], int(seed), rung)] = z["logits"].astype(np.float64)
            y, lens = z["labels"].astype(int), np.asarray(z["lens"])
        if rung in Y and not (np.array_equal(Y[rung], y) and np.array_equal(LENS[rung], lens)):
            raise SystemExit(f"{key}: rows differ from the other models on {rung}")
        Y[rung], LENS[rung] = y, lens
        if lens_order is not None and not np.array_equal(lens, lens_order):
            raise SystemExit(f"{key}: rows are not the sealed lenses in the canonical order")
    return L, Y, LENS


def run(L: dict, Y: dict, temps: dict, fix5: dict | None, ladder: dict | None, fixes_cfg: dict | None,
        log=print) -> dict:
    from lenser import confirmatory as C

    rungs = sorted(Y)
    f5 = _module("p6_fix5") if fix5 is not None else None
    rc = f5.rung_conditions(ladder, list(fixes_cfg["condition_temperature"]["applies_to"])) if f5 else {}
    out = {"reference": {"uniform": {"nll": float(np.log(3)), "brier": 2.0 / 3.0}, "clip": CLIP},
           "summary": {}, "collapse": {}, "fix1": {}, "fix2": {}, "fix5": {}}
    for u in UNITS:
        t_ens = float(temps[u]["ensemble"])
        t_mem = [float(temps[u]["members"][str(s)]) for s in SEEDS]
        for r in rungs:
            y = Y[r]
            zs = [L[(u, s, r)] for s in SEEDS]
            base = pooled_logp(zs)
            k = f"{u}/{r}"
            out["summary"][k] = scores(base, y)
            out["collapse"][k] = [{"seed": s, "max_predicted_share": float(np.bincount(z.argmax(1), minlength=3).max() / len(y)),
                                   "mean_confidence": float(np.exp(log_softmax(z)).max(1).mean())}
                                  for s, z in zip(SEEDS, zs)]
            b0, n0 = _brier_nll(base, y)
            seed = C.derive_seed("P6posthoc", u, r)

            reg, mem = rescale(base, np.log(t_ens)), pooled_logp(zs, t_mem)
            out["fix1"][k] = {"pool_then_scale": scores(reg, y), "scale_then_pool": scores(mem, y),
                              "change_pool_then_scale": dict(zip(("brier", "nll_exact"), np.subtract(_brier_nll(reg, y), (b0, n0)).tolist())),
                              "change_scale_then_pool": dict(zip(("brier", "nll_exact"), np.subtract(_brier_nll(mem, y), (b0, n0)).tolist())),
                              "seed_bootstrap_pool_then_scale": seed_bootstrap(
                                  lambda z, yy: np.subtract(_brier_nll(rescale(pooled_logp(z), np.log(t_ens)), yy),
                                                            _brier_nll(pooled_logp(z), yy)), zs, y, seed)}

            def ch2(z, yy):
                e = _brier_nll(pooled_logp(z), yy)
                m = np.mean([_brier_nll(log_softmax(zi), yy) for zi in z], axis=0)
                return np.subtract(e, m)

            out["fix2"][k] = {"change": dict(zip(("brier", "nll_exact"), ch2(zs, y).tolist())),
                              "seed_bootstrap": seed_bootstrap(ch2, zs, y, seed + 1)}
            if f5 and r in rc:
                lt = f5.log_temperature(fix5[u]["ensemble"]["theta"], *rc[r], fixes_cfg["condition_temperature"]["form"])
                fx = rescale(base, lt)
                out["fix5"][k] = {"temperature": float(np.exp(lt)), "scores": scores(fx, y),
                                  "change": dict(zip(("brier", "nll_exact"), np.subtract(_brier_nll(fx, y), (b0, n0)).tolist())),
                                  "seed_bootstrap": seed_bootstrap(
                                      lambda z, yy: np.subtract(_brier_nll(rescale(pooled_logp(z), lt), yy),
                                                                _brier_nll(pooled_logp(z), yy)), zs, y, seed + 2)}
        log(f"{u}: done")
    return out


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--predict", required=True)
    ap.add_argument("--s5", required=True, help="results/p6/s5_fix1_fix2_v1.json (its R0-validation temperatures)")
    ap.add_argument("--fix5", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    docs = {k: read_results(Path(v)) for k, v in (("predict", args.predict), ("s5", args.s5), ("fix5", args.fix5))}
    for k, d in docs.items():
        if d["provenance"].get("git_dirty"):
            raise SystemExit(f"{k}: input is marked dirty")
    prov = provenance.collect(seed=0, config={"name": "p6_posthoc_v1", "post_hoc": True, "decision": "D-127",
                                              "clip": CLIP, "seed_resamples": B_SEED},
                              dataset_version="sealed ladder p4_ladder_v1 (prereg-v1), frozen-model logits",
                              entry_point=__file__, repo_root=repo)
    code_at_start = provenance.code_fingerprint(repo)
    L, Y, _ = load_logits(docs["predict"]["results"], repo)
    ladder = yaml.safe_load((repo / "configs/p4_ladder_v1.yaml").read_text())
    fixes_cfg = yaml.safe_load((repo / "configs/p6_fixes_v1.yaml").read_text())
    res = {"post_hoc": True, "inputs": {"predict": args.predict, "s5": args.s5, "fix5": args.fix5},
           **run(L, Y, docs["s5"]["results"]["temperatures"], docs["fix5"]["results"]["units"], ladder, fixes_cfg)}
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    print(f"p6_posthoc: wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
