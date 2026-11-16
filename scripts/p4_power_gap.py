#!/usr/bin/env python3
"""Power of the confidence-gap test at the pre-registered sample size (WP5; D-060).

For each sample size, model sharpness (logit scale) and planted gap increase delta: simulate calibrated R0
probabilities, sharpen the same images until the gap on the tested class's predictions rises by delta, estimate the
standard error of the paired gap-change statistic by bootstrap (lenser.confirmatory.gap_change_test, same
resampling as the confirmatory test), and report the one-sided power at the smallest Holm level of the family,
Phi(delta / SE - z), z the (1 - alpha / m) normal quantile. Normal approximation; stated in the results.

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


def simulate(n: int, scale: float, rng: np.random.Generator):
    """Calibrated three-class probabilities (labels drawn from them) and their logits."""
    z = rng.normal(size=(3 * n, 3)) * scale
    p = _softmax(z)
    y = (rng.random(3 * n)[:, None] >= np.cumsum(p, axis=1)).sum(axis=1)
    return z, p, y


def sharpen_to(z, y, cls, delta, gap0):
    """Sharpening factor s >= 1 with gap(softmax(s z)) - gap0 = delta, by bisection (the gap grows with s)."""
    from lenser.confirmatory import confidence_gap

    lo, hi = 1.0, 2.0
    while confidence_gap(_softmax(hi * z), y, cls) - gap0 < delta:
        hi *= 2.0
        if hi > 1e3:
            raise RuntimeError("cannot reach the requested gap increase")
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if confidence_gap(_softmax(mid * z), y, cls) - gap0 < delta else (lo, mid)
    return 0.5 * (lo + hi)


def power_table(cfg: dict) -> dict:
    from scipy.stats import norm

    from lenser.confirmatory import confidence_gap, derive_seed, gap_change_test

    z_crit = float(norm.ppf(1.0 - float(cfg["alpha"]) / int(cfg["family_size"])))
    rng = np.random.default_rng(derive_seed(*cfg["seed_names"]))
    cls = int(cfg["tested_class"])
    out = {}
    for n in cfg["n_per_class"]:
        for scale in cfg["logit_scales"]:
            for delta in cfg["deltas"]:
                ses, achieved = [], []
                for rep in range(int(cfg["reps"])):
                    z, p0, y = simulate(int(n), float(scale), rng)
                    g0 = confidence_gap(p0, y, cls)
                    s = sharpen_to(z, y, cls, float(delta), g0)
                    p1 = _softmax(s * z)
                    r = gap_change_test(p0, p1, y, cls, int(cfg["n_boot_se"]), derive_seed(n, scale, delta, rep))
                    ses.append((r["hi"] - r["lo"]) / (2 * 1.959963984540054))
                    achieved.append(r["estimate"])
                se = float(np.mean(ses))
                out[f"n{n}_scale{scale}_delta{delta}"] = {
                    "n_per_class": int(n), "logit_scale": float(scale), "delta": float(delta),
                    "achieved_delta_mean": float(np.mean(achieved)), "bootstrap_se": se,
                    "power_at_smallest_holm_level": float(norm.cdf(float(delta) / se - z_crit))}
    return {"z_critical": z_crit, "smallest_holm_level": float(cfg["alpha"]) / int(cfg["family_size"]),
            "method": "normal approximation with the bootstrap standard error of gap_change_test", "table": out}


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
        print(f"  {k}: SE {v['bootstrap_se']:.4f}, power {v['power_at_smallest_holm_level']:.2f}")
    prov = provenance.collect(seed=0, config=cfg, dataset_version="simulated predictions", entry_point=__file__)
    write_results(args.out, results=res, provenance=prov)
    return 0


if __name__ == "__main__":
    sys.exit(main())
