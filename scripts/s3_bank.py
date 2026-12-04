"""Build (or resume) a stage-3 ray-map bank from a committed config, or time a small sample of it (D-159).

  python scripts/s3_bank.py --config configs/p6_s3_bank_v1.yaml --part train --out data/cache/s3bank/train_v1
  python scripts/s3_bank.py --config configs/p6_s3_bank_v1.yaml --part train --time 6 --out results/p6/s3_bank_timing_v1.json

Config layout: `settings` (lenser.sim.deeplense_like.SimSettings fields, or `preset`), `world` (draw_world rule),
`base_seed`, `shard_size`, `smooth`, and `parts: {name: {split_id, n_per_class}}`.

Build mode writes the bank folder (lenser.sim.bank; resumable; SHA-256 manifest). Time mode builds the first
`--time` entries per class into a temporary folder and writes measured seconds per entry and class with provenance,
so the CPU projection for the full bank comes from a committed script and a results file (rule 9).
"""
from __future__ import annotations

import argparse
import sys
import tempfile
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def spec_from_config(cfg: dict, part: str) -> dict:
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    base = PRESETS[cfg["preset"]] if "preset" in cfg else SimSettings()
    settings = SimSettings.from_dict(cfg.get("settings", {}), base=base).to_dict()
    p = cfg["parts"][part]
    return {"settings": settings, "world": cfg.get("world", {}), "base_seed": int(cfg["base_seed"]),
            "split_id": int(p["split_id"]), "n_per_class": int(p["n_per_class"]),
            "shard_size": int(cfg.get("shard_size", 100)), "smooth": bool(cfg.get("smooth", False)),
            "r0_share": float(cfg.get("r0_share", 0.0))}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--part", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--time", type=int, default=0, help="time this many entries per class instead of building")
    args = ap.parse_args(argv)
    if args.workers > 4:
        raise SystemExit("at most 4 workers on the Mac (working rule)")
    cfg = yaml.safe_load(Path(args.config).read_text())
    spec = spec_from_config(cfg, args.part)

    from lenser.sim import bank

    if not args.time:
        man = bank.build(spec, args.out, workers=args.workers)
        print(f"s3_bank: {man['n_shards']} shards in {args.out}")
        return 0

    from lenser import provenance
    from lenser.results_io import write_results
    from lenser.sim import deeplense_like as dl

    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    bank._init(spec)
    sim = bank._W["sim"]
    per_class = {}
    worlds = {}
    for c, label in enumerate(dl.CLASSES):
        secs = []
        for i in range(args.time):
            t = time.perf_counter()
            _, _, meta = bank.entry(sim, spec["world"], spec["base_seed"], spec["split_id"], c, i, spec["smooth"],
                                   spec["r0_share"])
            secs.append(time.perf_counter() - t)
            worlds.setdefault(label, []).append(meta["world"])
        per_class[label] = {"seconds": secs, "mean_seconds": sum(secs) / len(secs)}
    n = spec["n_per_class"]
    total = sum(v["mean_seconds"] for v in per_class.values()) * n
    res = {"part": args.part, "n_timed_per_class": args.time, "per_class": per_class,
           "projected_cpu_seconds_one_core": total, "projected_hours_4_workers": total / 4 / 3600,
           "worlds_timed": worlds, "note": "single core of the machine that ran it; a projection, not a guarantee"}
    prov = provenance.collect(seed=spec["base_seed"], config={"config": str(args.config), "spec": spec},
                              dataset_version="stage-3 bank timing", entry_point=__file__, repo_root=ROOT)
    write_results(out, results=res, provenance=prov)
    print(f"s3_bank: projected {total / 3600:.1f} CPU-hours ({total / 4 / 3600:.1f} h on 4 workers); wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
