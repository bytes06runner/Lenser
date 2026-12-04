"""Pack COSMOS galaxies for the stage-3 GPU painter (lenser.sim.sources.pack_stamps; D-159, D-162).

  python scripts/s3_pack_sources.py --buckets 0,1,2,3,4,5,6 --out data/cache/s3_sources/train_v1.npz \
      --record results/p6/s3_sources_train_v1.json
  python scripts/s3_pack_sources.py --buckets 7 --out data/cache/s3_sources/val_v1.npz \
      --record results/p6/s3_sources_val_v1.json

Galaxies come from the COSMOS 23.5 training sample with the simulator's standing selection (SimSettings defaults:
magnitude, half-light radius, denoising) and the existing hash buckets: 0-6 for training, 7 for training-side
validation (D-159). The npz (gitignored, large) holds the stamps; the record (committed, rule 7) holds its SHA-256, the
galaxy IDs and their count, so a GPU job can check that it trains on exactly these galaxies.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--buckets", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--record", required=True)
    ap.add_argument("--cosmos-root", default=None, help="default: the simulator's cosmos_root under the repo")
    ap.add_argument("--limit", type=int, default=None, help="first N galaxies only (tests)")
    args = ap.parse_args(argv)
    out, rec = Path(args.out), Path(args.record)
    for p in (out, rec):
        if p.exists():
            raise SystemExit(f"{p} exists: results are never overwritten")

    from lenser import provenance
    from lenser.hashing import file_sha256
    from lenser.results_io import write_results
    from lenser.sim.deeplense_like import SimSettings
    from lenser.sim.sources import CosmosPool, Selection, pack_stamps

    s = SimSettings()
    root = Path(args.cosmos_root) if args.cosmos_root else ROOT / s.cosmos_root
    buckets = [int(b) for b in args.buckets.split(",")]
    pool = CosmosPool(root, buckets=buckets, selection=Selection(mag_max=s.cosmos_mag_max,
                                                                 hlr_min_arcsec=s.cosmos_hlr_min,
                                                                 hlr_max_arcsec=s.cosmos_hlr_max),
                      denoise_nsigma=s.cosmos_denoise_nsigma)
    packed = pack_stamps(pool, limit=args.limit)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(".tmp_" + out.name)
    np.savez_compressed(tmp, **packed)
    tmp.rename(out)
    res = {"buckets": buckets, "n_pool": len(pool), "n_packed": int(len(packed["ident"])),
           "stamp_size": int(packed["stamps"].shape[1]), "npz": str(out), "npz_sha256": file_sha256(out),
           "ident": packed["ident"].tolist(),
           "selection": {"mag_max": s.cosmos_mag_max, "hlr_min_arcsec": s.cosmos_hlr_min,
                         "hlr_max_arcsec": s.cosmos_hlr_max, "denoise_nsigma": s.cosmos_denoise_nsigma}}
    prov = provenance.collect(seed=0, config={"buckets": buckets, "limit": args.limit},
                              dataset_version="COSMOS 23.5 training sample (docs/data_cards.md)",
                              entry_point=__file__, repo_root=ROOT)
    write_results(rec, results=res, provenance=prov)
    print(f"s3_pack_sources: {res['n_packed']} of {res['n_pool']} galaxies, stamp {res['stamp_size']} px; wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
