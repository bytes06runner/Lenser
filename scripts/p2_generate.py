#!/usr/bin/env python3
"""Generate a DeepLense-like dataset with lenser.sim (P2, decision D-024).

Usage (needs the `sim` extra):
  python scripts/p2_generate.py configs/p2_generate_<name>.yaml results/p2/generate_<name>.json

Config keys:
  name             folder name under out_root
  out_root         where images go (default data/generated; gitignored)
  preset           a key of lenser.sim.deeplense_like.PRESETS
  overrides        optional SimSettings fields that replace preset values
  base_seed        int; with (split_id, class_id, index) it fixes every image
  splits           {split name: {split_id: int, n_per_class: int}}; split_ids must differ
  shard_size       images per .npy file (default 1000)
  estimate_for_images  optional int: also report the CPU time this many images would take

Writes, per split and class: images_<k>.npy (float32, N x H x W) and params.jsonl (one line per image,
all drawn parameters and the image's seed). The results file records file SHA-256s, per-image content
hashes digest, the cross-split overlap check (lenser.hashing.assert_disjoint), pixel statistics and timing.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import yaml

from lenser import provenance
from lenser.hashing import array_sha256, assert_disjoint, file_sha256
from lenser.results_io import write_results
from lenser.sim.deeplense_like import CLASSES, PRESETS, DeepLenseLikeSimulator, SimSettings, image_seed


def settings_from_config(cfg: dict) -> SimSettings:
    if cfg["preset"] not in PRESETS:
        raise SystemExit(f"unknown preset {cfg['preset']!r}; choose from {sorted(PRESETS)}")
    return SimSettings.from_dict(cfg.get("overrides") or {}, base=PRESETS[cfg["preset"]])


def validate_splits(splits: dict) -> None:
    ids = [s["split_id"] for s in splits.values()]
    if len(set(ids)) != len(ids):
        raise SystemExit(f"split_ids must be distinct, got {ids}")


from lenser.registry import (  # noqa: E402  (kept importable from this script for tests)
    REGISTRY, ROLES, check_config_against_registry, check_registry, load_registry)


def generate(cfg: dict, out_dir: Path, registry: list[dict] | None = None) -> dict:
    """Generate the images. The registry check always runs (pass `registry` to use a test registry)."""
    settings = settings_from_config(cfg)
    validate_splits(cfg["splits"])
    check_config_against_registry(cfg, load_registry() if registry is None else registry)
    sim = DeepLenseLikeSimulator(settings)
    shard_size = int(cfg.get("shard_size", 1000))
    files, hashes, stats = {}, {}, {}
    n_total, t0 = 0, time.perf_counter()
    for split, spec in cfg["splits"].items():
        hashes[split] = []
        for class_id, label in enumerate(CLASSES):
            folder = out_dir / split / label
            folder.mkdir(parents=True, exist_ok=True)
            buf, sums = [], {"min": np.inf, "max": -np.inf, "sum": 0.0, "n_pix": 0}
            with open(folder / "params.jsonl", "w", encoding="utf-8") as fp:
                for i in range(int(spec["n_per_class"])):
                    img, params = sim.simulate(label, image_seed(int(cfg["base_seed"]), int(spec["split_id"]), class_id, i))
                    fp.write(json.dumps({"index": i, **params}) + "\n")
                    hashes[split].append(array_sha256(img))
                    sums["min"] = min(sums["min"], float(img.min()))
                    sums["max"] = max(sums["max"], float(img.max()))
                    sums["sum"] += float(img.sum())
                    sums["n_pix"] += img.size
                    buf.append(img)
                    if len(buf) == shard_size:
                        np.save(folder / f"images_{(i // shard_size):05d}.npy", np.stack(buf))
                        buf = []
                if buf:
                    np.save(folder / f"images_{((int(spec['n_per_class']) - 1) // shard_size):05d}.npy", np.stack(buf))
            n_total += int(spec["n_per_class"])
            stats[f"{split}/{label}"] = {"n": int(spec["n_per_class"]), "min": sums["min"], "max": sums["max"],
                                         "mean": sums["sum"] / max(sums["n_pix"], 1)}
    seconds = time.perf_counter() - t0
    assert_disjoint(hashes)  # raises if any image appears in two splits
    for path in sorted(out_dir.rglob("*")):
        if path.is_file():
            files[path.relative_to(out_dir).as_posix()] = {"bytes": path.stat().st_size, "sha256": file_sha256(path)}
    digest = hashlib.sha256("\n".join(f"{k}:{h}" for k in sorted(hashes) for h in hashes[k]).encode()).hexdigest()
    out = {
        "settings": settings.to_dict(),
        "n_images": n_total,
        "image_shape": [settings.num_pix, settings.num_pix],
        "dtype": "float32",
        "seconds_total": seconds,
        "seconds_per_image": seconds / max(n_total, 1),
        "splits_disjoint_by_content_hash": True,
        "image_hash_digest": digest,
        "pixel_stats": stats,
        "files": files,
    }
    if cfg.get("estimate_for_images"):
        n = int(cfg["estimate_for_images"])
        out["estimate"] = {"n_images": n, "cpu_hours_single_core": out["seconds_per_image"] * n / 3600.0}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(args.config).read_text())
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten (use a new name)")
    out_dir = Path(cfg.get("out_root", "data/generated")) / cfg["name"]
    if out_dir.exists() and any(out_dir.iterdir()):
        raise SystemExit(f"{out_dir} is not empty; generated data are never overwritten (new name instead)")
    results = generate(cfg, out_dir)
    prov = provenance.collect(seed=int(cfg["base_seed"]), config=cfg,
                              dataset_version=f"lenser.sim:{cfg['preset']}:{cfg['name']}:{results['image_hash_digest'][:16]}",
                              entry_point=__file__, packages=(*provenance.DEFAULT_PACKAGES, "astropy"))
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty)
    msg = f"p2_generate: {results['n_images']} images in {results['seconds_total']:.1f} s ({results['seconds_per_image'] * 1000:.1f} ms/image)"
    if "estimate" in results:
        msg += f"; {results['estimate']['n_images']} images ~ {results['estimate']['cpu_hours_single_core']:.2f} CPU-hours"
    print(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
