#!/usr/bin/env python3
"""Content hashes of the final-model training and validation images, before the pre-registration tag (D-061).

Renders every image of the configured splits exactly as lenser.data.generate_sim_split does (same seeds, same raw
float32 image, same hash), keeps ONLY the hashes (no images are stored), and writes them per split with their digest.
The sealed ladder's `disjoint` check reads this file; the training job must reproduce the digests.

Usage: python scripts/p4_training_hashes.py configs/p4_final_data_v1.yaml results/p4/final_data_hashes_v1.json
"""

from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml


def split_hashes(settings_dict: dict, base_seed: int, split_id: int, n_per_class: int, block: int,
                 workers: int) -> list[str]:
    from lenser import data as D
    from lenser.sim.deeplense_like import CLASSES

    jobs = [(base_seed, split_id, c, s, min(s + block, n_per_class))
            for c in range(len(CLASSES)) for s in range(0, n_per_class, block)]
    if workers <= 1:
        D._init_worker(settings_dict)
        out = [D._make_block(j) for j in jobs]
    else:
        from lenser.parallel import prewarm_caches

        prewarm_caches()
        with ProcessPoolExecutor(max_workers=workers, initializer=D._init_worker, initargs=(settings_dict,)) as ex:
            out = list(ex.map(D._make_block, jobs))
    out.sort(key=lambda r: (r[0], r[1]))
    return [h for r in out for h in r[3]]


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.data import digest
    from lenser.registry import check_config_against_registry, load_registry
    from lenser.results_io import write_results
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    check_config_against_registry(cfg, load_registry())
    settings = SimSettings.from_dict(cfg.get("overrides") or {}, base=PRESETS[cfg["preset"]]).to_dict()
    prov = provenance.collect(seed=int(cfg["base_seed"]), config=cfg, dataset_version=f"{cfg['name']} (hashes only)",
                              entry_point=__file__)
    splits = {}
    for name, sp in cfg["splits"].items():
        h = split_hashes(settings, int(cfg["base_seed"]), int(sp["split_id"]), int(sp["n_per_class"]),
                         int(cfg["block"]), int(cfg["workers"]))
        splits[name] = {"split_id": int(sp["split_id"]), "n_per_class": int(sp["n_per_class"]), "n": len(h),
                        "n_distinct": len(set(h)), "digest": digest(h), "hashes": h}
        print(f"  {name}: {len(h)} images, digest {splits[name]['digest'][:16]}", flush=True)
    write_results(args.out, results={"name": cfg["name"], "splits": splits}, provenance=prov)
    print(f"p4_training_hashes: wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
