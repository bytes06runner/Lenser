#!/usr/bin/env python3
"""Stage 2 design numbers (docs/preregistration_v2_draft.md §1, §2; D-135), from the registered DESIGN split only
(p6_stage2_design, base seed 20261301, split 5; never a test lens).

The contrast statistic: render images as the models see them (lenser.ladder.to_model_input, then per-image min-max
scaling) and take the median over images of each image's median pixel. A darker background relative to the arcs
(higher S/N, brighter source) lowers it.

1. `a_hi`: the R0-grid source amplitude at which the statistic equals HALF of its value on F7_hst_f160w (the most
   contrasty instrument rung). It is the upper end of M5's source-amplitude randomisation.
2. `c2_extra_noise_rms`: the Gaussian rms added after resampling (control rung C2) at which F7_euclid_vis's statistic
   equals R0's.

Both by bisection in log space (the statistic is monotone in each, checked at the brackets).

Usage: python scripts/p6_stage2_design.py configs/p6_ladder_v2.yaml results/p6/stage2_design_v1.json [--n 100]
"""

from __future__ import annotations

import argparse
import dataclasses
import math
import sys
from pathlib import Path

import numpy as np
import yaml


def contrast_statistic(images: list[np.ndarray]) -> float:
    from lenser.data import minmax

    return float(np.median([np.median(minmax(np.asarray(x, np.float64))) for x in images]))


def render(cfg: dict, rung_name: str, split_id: int, n: int, rung_override=None) -> list[np.ndarray]:
    """n images per class of the design split on a rung, as the models see them (before min-max scaling)."""
    from lenser import ladder as L
    from lenser.sim.deeplense_like import CLASSES, DeepLenseLikeSimulator, image_seed

    r = rung_override or L.rung(cfg, rung_name)
    sim = DeepLenseLikeSimulator(r.settings)
    out = []
    for c in range(len(CLASSES)):
        for i in range(n):
            seed = image_seed(int(cfg["base_seed"]), split_id, c, i)
            img, _ = sim.simulate(CLASSES[c], seed)
            out.append(L.to_model_input(img, r, seed))
    return out


def bisect_log(f, lo: float, hi: float, target: float, iters: int = 30) -> dict:
    """x in [lo, hi] (log scale) with f(x) = target, for f monotone on the bracket."""
    flo, fhi = f(lo), f(hi)
    if not (min(flo, fhi) <= target <= max(flo, fhi)):
        raise SystemExit(f"target {target} not bracketed: f({lo})={flo}, f({hi})={fhi}")
    inc = fhi > flo
    a, b = math.log(lo), math.log(hi)
    for _ in range(iters):
        m = 0.5 * (a + b)
        fm = f(math.exp(m))
        if (fm < target) == inc:
            a = m
        else:
            b = m
    x = math.exp(0.5 * (a + b))
    return {"value": x, "f_at_value": f(x), "target": target, "bracket": [lo, hi], "f_at_bracket": [flo, fhi]}


def run(cfg: dict, n: int, log=print) -> dict:
    from lenser import ladder as L

    split_id = int(cfg["design"]["split_id"])
    r0 = render(cfg, "R0", split_id, n)
    s_r0 = contrast_statistic(r0)
    s_hst = contrast_statistic(render(cfg, "F7_hst_f160w", split_id, n))
    log(f"contrast statistic: R0 {s_r0:.5f}, F7_hst_f160w {s_hst:.5f}")
    base = L.rung(cfg, "R0")

    def amp_stat(a):
        rr = dataclasses.replace(base, settings=dataclasses.replace(base.settings, source_amp=float(a)))
        return contrast_statistic(render(cfg, "R0", split_id, n, rr))

    a_hi = bisect_log(amp_stat, 20.0, 20000.0, 0.5 * s_hst)
    log(f"a_hi = {a_hi['value']:.2f}")
    f7 = L.rung(cfg, "F7_euclid_vis")
    imgs_f7 = render(cfg, "F7_euclid_vis", split_id, n)

    def noise_stat(rms):
        from lenser.sim.deeplense_like import CLASSES, image_seed

        rr = dataclasses.replace(f7, control={"extra_noise_rms": float(rms)})
        seeds = [image_seed(int(cfg["base_seed"]), split_id, c, i) for c in range(len(CLASSES)) for i in range(n)]
        return contrast_statistic([L.to_model_input(x, dataclasses.replace(rr, instrument=None), s)
                                   for x, s in zip(imgs_f7, seeds)])

    c2 = bisect_log(noise_stat, 1e-2, 1e3, s_r0)          # images are in counts (an F7 image peaks near 10^3-10^4)
    log(f"c2 extra noise rms = {c2['value']:.5f}")
    return {"design_split_id": split_id, "n_per_class": n, "contrast_R0": s_r0, "contrast_F7_hst_f160w": s_hst,
            "a_hi": a_hi, "c2_extra_noise_rms": c2}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.registry import check_config_against_registry, load_registry
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ladder")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists: results are never overwritten")
    cfg = yaml.safe_load(Path(args.ladder).read_text())
    d = cfg["design"]
    check_config_against_registry({"name": d["dataset"], "base_seed": cfg["base_seed"],
                                   "splits": {d["split"]: {"split_id": d["split_id"]}}}, load_registry())
    prov = provenance.collect(seed=int(cfg["base_seed"]), config={"ladder": cfg, "n": args.n},
                              dataset_version=f"{d['dataset']} design split", entry_point=__file__,
                              packages=(*provenance.DEFAULT_PACKAGES, "astropy", "scipy"))
    res = run(cfg, args.n)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"p6_stage2_design: wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
