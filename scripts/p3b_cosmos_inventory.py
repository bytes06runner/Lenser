#!/usr/bin/env python3
"""Inventory of the GalSim COSMOS real-galaxy sample (U6, D-042; rule 11 and data cards).

Records: SHA-256 and size of the downloaded archive; SHA-256 of every extracted file (manifest committed under
data/manifests/); catalogue size; and, for the configured selection, how many galaxies pass and how they fall
into the hash-bucket pools that keep training, validation and test sources disjoint (lenser.sim.sources).
Optionally loads a few prepared stamps per pool as a smoke check (no pickle; FITS only).

Usage (run with -I: third-party data):
  python -I scripts/p3b_cosmos_inventory.py configs/p3b_cosmos_inventory_v1.yaml results/p3b/cosmos_inventory_v1.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import yaml


def build_manifest(root: Path) -> list[tuple[str, int, str]]:
    from lenser.hashing import file_sha256

    rows = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.name != ".DS_Store":
            rows.append((file_sha256(p), p.stat().st_size, p.relative_to(root).as_posix()))
    return rows


def pool_counts(root: Path, selection: dict, pools: dict[str, list[int]], denoise: float, n_check: int) -> dict:
    from lenser.sim.sources import CosmosPool, Selection

    out = {}
    for name, buckets in pools.items():
        pool = CosmosPool(root, buckets=buckets, selection=Selection(**selection), denoise_nsigma=denoise)
        sizes = [pool.stamp(k).shape[0] for k in range(min(n_check, len(pool)))]
        out[name] = {"buckets": buckets, "n_galaxies": len(pool),
                     "stamp_side_pixels_checked": sizes, "first_idents": [int(i) for i in pool.ident[:5]]}
    return out


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.hashing import file_sha256
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    root = Path(cfg["root"])
    rows = build_manifest(root)
    man = Path(cfg["manifest"])
    man.parent.mkdir(parents=True, exist_ok=True)
    man.write_text("".join(f"{h}  {n}  {p}\n" for h, n, p in rows), encoding="utf-8")
    from astropy.io import fits

    from lenser.sim.sources import CATALOG

    n_cat = len(fits.getdata(root / CATALOG, 1))
    archive = Path(cfg["archive"])
    results = {
        "source": cfg["source"],
        "archive": {"name": archive.name, "bytes": archive.stat().st_size, "sha256": file_sha256(archive)},
        "manifest": {"path": man.as_posix(), "n_files": len(rows), "sha256": file_sha256(man),
                     "total_bytes": int(sum(n for _, n, _ in rows))},
        "catalogue_galaxies": int(n_cat),
        "selection": cfg["selection"],
        "pools": pool_counts(root, cfg["selection"], {k: [int(b) for b in v] for k, v in cfg["pools"].items()},
                             float(cfg["denoise_nsigma"]), int(cfg["n_check"])),
    }
    disjoint = set()
    for p in results["pools"].values():
        b = set(p["buckets"])
        if disjoint & b:
            raise SystemExit("pool buckets overlap")
        disjoint |= b
    prov = provenance.collect(seed=0, config=cfg, dataset_version=f"cosmos_23.5:{results['manifest']['sha256'][:16]}",
                              entry_point=__file__, packages=(*provenance.DEFAULT_PACKAGES, "astropy"))
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"p3b_cosmos_inventory: {len(rows)} files, {n_cat} catalogue galaxies, pools "
          + ", ".join(f"{k}={v['n_galaxies']}" for k, v in results["pools"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
