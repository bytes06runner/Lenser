#!/usr/bin/env python3
"""Power of the confidence-gap tests at the pre-registered sample size (WP5; D-061). See the config for the design.

Usage: python scripts/p4_power_gap.py configs/p4_power_gap_v1.yaml results/p4/power_gap_v1.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import yaml


def _softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def simulate_pair(n: int, scale: float, flip: float, conf: float, cls: int, rng: np.random.Generator):
    """(R0 probabilities, shifted probabilities, labels) for the same 3n images (see the config)."""
    z = rng.normal(size=(3 * n, 3)) * scale
    p0 = _softmax(z)
    y = (rng.random(3 * n)[:, None] >= np.cumsum(p0, axis=1)).sum(axis=1)
    p1 = p0.copy()
    own = np.flatnonzero(y == cls)
    other = np.flatnonzero(y != cls)
    lost = rng.choice(own, int(round(flip * len(own))), replace=False)          # tested class no longer recognised
    for i in lost:
        wrong = rng.choice([k for k in range(3) if k != cls])
        p1[i] = (1 - conf) / 2
        p1[i, wrong] = conf
    gained = rng.choice(other, int(round(flip * len(own))), replace=False)      # others confidently called cls
    for i in gained:
        p1[i] = (1 - conf) / 2
        p1[i, cls] = conf
    return p0, p1, y


def power_table(cfg: dict) -> dict:
    from scipy.stats import norm

    from lenser.confirmatory import accuracy_drop_test, derive_seed, gap_change_test

    alpha_holm = float(cfg["alpha"]) / int(cfg["family_size"])
    z_crit = float(norm.ppf(1.0 - alpha_holm))
    rng = np.random.default_rng(derive_seed(*cfg["seed_names"]))
    cls = int(cfg["tested_class"])
    out = {}
    for n in cfg["n_per_class"]:
        for scale in cfg["logit_scales"]:
            for flip in cfg["flip_rates"]:
                deltas, ses, mcn = [], [], []
                for rep in range(int(cfg["reps"])):
                    p0, p1, y = simulate_pair(int(n), float(scale), float(flip), float(cfg["confidence"]), cls, rng)
                    g = gap_change_test(p0, p1, y, cls, int(cfg["n_boot_se"]), derive_seed(n, scale, flip, rep))
                    deltas.append(g["estimate"])
                    ses.append((g["hi"] - g["lo"]) / (2 * 1.959963984540054))
                    mcn.append(accuracy_drop_test(p0, p1, y, cls)["p_value"])
                d, se = float(np.mean(deltas)), float(np.mean(ses))
                pw_gap = float(norm.cdf(d / se - z_crit)) if se > 0 else float("nan")
                share_mcn = float(np.mean(np.array(mcn) < alpha_holm))
                out[f"n{n}_scale{scale}_flip{flip}"] = {
                    "n_per_class": int(n), "logit_scale": float(scale), "flip_rate": float(flip),
                    "achieved_gap_increase": d, "bootstrap_se": se, "power_gap_part": pw_gap,
                    "mcnemar_p_median": float(np.median(mcn)), "share_mcnemar_below_level": share_mcn,
                    "power_P1_approx": min(pw_gap, share_mcn)}
    return {"smallest_holm_level": alpha_holm, "z_critical": z_crit,
            "method": "gap part: normal approximation with the bootstrap SE of gap_change_test at the achieved gap "
                      "increase; McNemar part: share of replicates below the level; P-1 (intersection-union) power "
                      "approximated by the smaller of the two", "table": out}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    res = power_table(cfg)
    for k, v in res["table"].items():
        print(f"  {k}: gap +{v['achieved_gap_increase']:.4f} (SE {v['bootstrap_se']:.4f}), power gap "
              f"{v['power_gap_part']:.2f}, P-1 {v['power_P1_approx']:.2f}")
    prov = provenance.collect(seed=0, config=cfg, dataset_version="simulated predictions", entry_point=__file__)
    write_results(args.out, results=res, provenance=prov)
    return 0


if __name__ == "__main__":
    sys.exit(main())
