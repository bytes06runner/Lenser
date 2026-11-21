#!/usr/bin/env python3
"""Oracle signal-to-noise of the substructure for every image of a registered simulated test split (D-034).

Config: preset + overrides (must equal the generating config's), base_seed, split_id, n_per_class,
and the registry name it pairs with. The split must be registered as a pairing with a TEST split
(configs/split_registry.yaml): the same lenses are rendered again without noise, nothing new is drawn.
Image i of class c here is image i of class c in the paired test split (same seed).

Usage: python scripts/p3_oracle_snr.py configs/p3_oracle_snr_v1.yaml results/p3/oracle_snr_v1.json
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import yaml

from lenser import oracle, provenance
from lenser.registry import check_config_against_registry, load_registry, require_prereg_tag_for_sealed
from lenser.results_io import write_results
from lenser.sim.deeplense_like import CLASSES, PRESETS, SimSettings, image_seed

THRESHOLDS = (1.0, 3.0, 5.0)


def run(cfg: dict) -> dict:
    check_config_against_registry({"name": cfg["name"], "base_seed": cfg["base_seed"],
                                   "splits": {cfg["split"]: {"split_id": cfg["split_id"]}}}, load_registry())
    settings = SimSettings.from_dict(cfg.get("overrides") or {}, base=PRESETS[cfg["preset"]])
    sim = oracle.clean_simulator(settings)
    out, t0 = {}, time.time()
    for label in oracle.SUBSTRUCTURE_CLASSES:
        cid = CLASSES.index(label)
        rows = [oracle.oracle_snr(sim, label, image_seed(cfg["base_seed"], cfg["split_id"], cid, i))
                for i in range(int(cfg["n_per_class"]))]
        snr = np.array([r["snr"] for r in rows])
        out[label] = {"class_id": cid, "n": len(rows), "snr": [float(x) for x in snr],
                      "peak_pixel_sigma": [r["peak_pixel_sigma"] for r in rows],
                      "quantiles": oracle.quantiles(snr),
                      "share_below": {str(t): float((snr < t).mean()) for t in THRESHOLDS}}
    return {"settings": settings.to_dict(), "pairs_with": cfg["pairs_with"], "classes": out,
            "seconds": time.time() - t0}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(args.config).read_text())
    require_prereg_tag_for_sealed(cfg, Path(__file__).resolve().parents[1])  # D-085 check L-7
    prov = provenance.collect(seed=int(cfg["base_seed"]), config=cfg,
                              dataset_version=f"lenser.sim:{cfg['preset']}:paired with {cfg['pairs_with']}",
                              entry_point=__file__, packages=(*provenance.DEFAULT_PACKAGES, "astropy"))
    results = run(cfg)
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty)
    for label, c in results["classes"].items():
        print(f"{label}: n={c['n']} quantiles={ {k: round(v, 2) for k, v in c['quantiles'].items()} } "
              f"share below {c['share_below']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
