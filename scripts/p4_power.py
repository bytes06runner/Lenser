#!/usr/bin/env python3
"""Sample-size calculations for the P4 pre-registration (rule 1: the numbers in the plan come from here).

For each candidate test-set size n (images per class per rung) it computes, by seeded Monte Carlo:

1. accuracy: the half-width of the 95% interval of an accuracy p (binomial, exact quantiles of the simulated
   estimates), for the configured true accuracies;
2. calibration: the 95% spread of the binned ECE (15 equal-mass bins, `lenser.uncertainty.ece`) of a PERFECTLY
   calibrated model with the configured confidence distribution, i.e. how large an ECE can appear by chance alone
   (the noise floor below which no miscalibration claim can be made);
3. paired comparisons: the power of the exact McNemar test (`lenser.stats.mcnemar_exact`) at level alpha to
   detect a given accuracy difference between two models (or a model before/after a fix) on the same images,
   for configured discordance rates, including a Holm correction for the configured number of comparisons.

Usage: python scripts/p4_power.py configs/p4_power_v1.yaml results/p4/power_v1.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import yaml


def accuracy_halfwidth(n: int, p: float, n_sim: int, rng: np.random.Generator) -> float:
    est = rng.binomial(n, p, n_sim) / n
    lo, hi = np.quantile(est, [0.025, 0.975])
    return float((hi - lo) / 2.0)


def ece_noise_floor(n: int, conf_beta: tuple[float, float], n_sim: int, rng: np.random.Generator, n_classes: int = 3) -> dict:
    """ECE of a perfectly calibrated model: confidence c ~ Beta (scaled to [1/K, 1]), correct ~ Bernoulli(c)."""
    from lenser.uncertainty import ece

    vals = np.empty(n_sim)
    for s in range(n_sim):
        c = 1.0 / n_classes + (1.0 - 1.0 / n_classes) * rng.beta(*conf_beta, n)
        correct = rng.random(n) < c
        probs = np.empty((n, n_classes))
        probs[:, 0] = c
        probs[:, 1:] = ((1.0 - c) / (n_classes - 1))[:, None]
        labels = np.where(correct, 0, 1)
        vals[s] = ece(probs, labels, n_bins=15, binning="equal_mass")
    return {"median": float(np.median(vals)), "q95": float(np.quantile(vals, 0.95))}


def mcnemar_power(n: int, discordant: float, delta: float, alpha: float, n_sim: int, rng: np.random.Generator) -> float:
    """P(reject) when a share `discordant` of images is answered differently and model B is better by `delta`.

    Discordant pairs split into b (A right, B wrong) and c (A wrong, B right) with c - b = delta * n on average.
    """
    from lenser.stats import mcnemar_exact

    if delta > discordant:
        return float("nan")
    p_c = (discordant + delta) / 2.0
    p_b = (discordant - delta) / 2.0
    hits = 0
    for _ in range(n_sim):
        u = rng.random(n)
        a = np.ones(n, dtype=bool)
        b = np.ones(n, dtype=bool)
        a[u < p_c] = False                   # c: A wrong, B right
        b[(u >= p_c) & (u < p_c + p_b)] = False   # b: A right, B wrong
        hits += mcnemar_exact(a, b)["p_value"] < alpha
    return hits / n_sim


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    rng = np.random.default_rng(int(cfg["seed"]))
    alpha_holm = float(cfg["alpha"]) / int(cfg["n_comparisons"])   # Holm's most demanding step = Bonferroni level
    units = cfg.get("units", ["pooled"])
    if units == ["pooled"]:
        out = compute(cfg, rng, alpha_holm, "pooled")
    else:  # v2 (audit P3 M1): per-class comparisons use n images, pooled ones n x n_classes
        out = {"alpha_holm_first_step": alpha_holm, "units": {u: compute(cfg, rng, alpha_holm, u) for u in units}}
    prov = provenance.collect(seed=int(cfg["seed"]), config=cfg, dataset_version="none (Monte Carlo)", entry_point=__file__)
    write_results(args.out, results=out, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"p4_power: wrote {args.out}")
    return 0


def compute(cfg: dict, rng: np.random.Generator, alpha_holm: float, unit: str) -> dict:
    """unit = "pooled": n_per_class x n_classes images; "per_class": n_per_class images."""
    out = {"accuracy_halfwidth": {}, "ece_noise_floor": {}, "mcnemar_power": {}, "alpha_holm_first_step": alpha_holm}
    for n in cfg["n_per_class"]:
        n_tot = int(n) * int(cfg["n_classes"]) if unit == "pooled" else int(n)
        out["accuracy_halfwidth"][str(n)] = {str(p): accuracy_halfwidth(n_tot, float(p), int(cfg["n_sim"]), rng)
                                             for p in cfg["true_accuracies"]}
        out["ece_noise_floor"][str(n)] = {f"beta_{a}_{b}": ece_noise_floor(n_tot, (float(a), float(b)), int(cfg["n_sim_ece"]), rng)
                                          for a, b in cfg["confidence_beta"]}
        out["mcnemar_power"][str(n)] = {
            f"disc_{d}_delta_{dl}": {"alpha": mcnemar_power(n_tot, float(d), float(dl), float(cfg["alpha"]), int(cfg["n_sim_power"]), rng),
                                     "alpha_holm": mcnemar_power(n_tot, float(d), float(dl), alpha_holm, int(cfg["n_sim_power"]), rng)}
            for d, dl in cfg["discordance_delta"]}
    return out


if __name__ == "__main__":
    sys.exit(main())
