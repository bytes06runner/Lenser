"""Build (or resume) a stage-3 counterfactual triplet bank from a committed config, or time a sample (D-159, D-160).

  python scripts/s3_bank.py --config configs/p6_s3_bank_v2.yaml --part train --workers 4 --out data/cache/s3bank/train_v2
  python scripts/s3_bank.py --config configs/p6_s3_bank_v2.yaml --part train --time 8 --out results/p6/s3_bank_timing_v2.json

Config layout: `preset` and `settings` (lenser.sim.deeplense_like.SimSettings fields), `world` (draw_world rule),
`base_seed`, `shard_size`, `r0_share`, and `parts: {name: {split_id, n_lenses}}`. `--only k/m` builds every m-th
shard starting at k, so several machines can share one build (merge the folders, then `--manifest`).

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
            "split_id": int(p["split_id"]), "n_lenses": int(p["n_lenses"]),
            "shard_size": int(cfg["shard_size"]), "r0_share": float(cfg["r0_share"])}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--part", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--time", type=int, default=0, help="time this many lenses instead of building")
    ap.add_argument("--only", default=None, help="k/m: build shards j with j %% m == k")
    ap.add_argument("--manifest", action="store_true", help="only rewrite BANK.json (after merging folders)")
    ap.add_argument("--kind", default="triplet", choices=["triplet", "foreground"],
                    help="foreground: the line-of-sight displacement maps (lenser.sim.bank.foreground_map)")
    args = ap.parse_args(argv)
    if args.workers > 4:
        raise SystemExit("at most 4 workers on the Mac (working rule)")
    cfg = yaml.safe_load(Path(args.config).read_text())
    spec = spec_from_config(cfg, args.part)
    if args.kind == "foreground":
        spec["kind"] = "foreground"          # absent for triplet banks, so their SPEC.json is unchanged

    from lenser.sim import bank

    if args.manifest:
        man = bank.write_manifest(args.out)
        print(f"s3_bank: {man['n_shards']} shards, complete={man['complete']}")
        return 0
    if not args.time:
        only = tuple(int(x) for x in args.only.split("/")) if args.only else None
        man = bank.build(spec, args.out, workers=args.workers, only=only)
        print(f"s3_bank: {man['n_shards']} shards in {args.out}")
        return 0

    from lenser import provenance
    from lenser.results_io import write_results
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    bank._init(spec)
    sim = bank._W["sim"]
    secs, worlds, r0 = [], [], []
    for i in range(args.time):
        t = time.perf_counter()
        if args.kind == "foreground":
            bank.foreground_map(sim, spec["world"], bank.lens_seed(spec["base_seed"], spec["split_id"], i),
                                spec["r0_share"])
            meta = {"world": None, "r0_lens": None}
        else:
            _, meta = bank.entry(sim, spec["world"], spec["base_seed"], spec["split_id"], i, spec["r0_share"])
        secs.append(time.perf_counter() - t)
        worlds.append(meta["world"])
        r0.append(meta["r0_lens"])
    mean = sum(secs) / len(secs)
    total = mean * spec["n_lenses"]
    res = {"part": args.part, "kind": args.kind, "n_timed": args.time, "seconds_per_lens": secs, "mean_seconds_per_lens": mean,
           "projected_cpu_seconds_one_core": total, "projected_hours_4_workers": total / 4 / 3600,
           "worlds_timed": worlds, "r0_lens_timed": r0,
           "note": "one lens = three ray maps (no_sub, cdm, axion); single core of the machine that ran it; a "
                   "projection from a small sample, not a guarantee"}
    prov = provenance.collect(seed=spec["base_seed"], config={"config": str(args.config), "spec": spec},
                              dataset_version="stage-3 bank timing", entry_point=__file__, repo_root=ROOT)
    write_results(out, results=res, provenance=prov)
    print(f"s3_bank: projected {total / 3600:.1f} CPU-hours ({total / 4 / 3600:.1f} h on 4 workers); wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
