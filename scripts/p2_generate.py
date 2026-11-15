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


REGISTRY = Path("configs/split_registry.yaml")
ROLES = {"train", "val", "test", "sanity"}


def validate_splits(splits: dict) -> None:
    ids = [s["split_id"] for s in splits.values()]
    if len(set(ids)) != len(ids):
        raise SystemExit(f"split_ids must be distinct, got {ids}")


def check_registry(entries: list[dict]) -> None:
    """Refuse two entries sharing (base_seed, split_id), except declared pairings with a test split."""
    by_key: dict[tuple[int, int], list[dict]] = {}
    names = {(e["dataset"], e["split"]): e for e in entries}
    for e in entries:
        if e.get("role") not in ROLES:
            raise SystemExit(f"registry entry {e} has an unknown role")
        by_key.setdefault((int(e["base_seed"]), int(e["split_id"])), []).append(e)
    for key, group in by_key.items():
        if len(group) == 1:
            continue
        anchors = [e for e in group if "pairs_with" not in e]
        if len(anchors) != 1 or anchors[0]["role"] != "test":
            raise SystemExit(f"(base_seed, split_id) = {key} is reused outside a declared pairing with a test split: {group}")
        for e in group:
            if "pairs_with" in e:
                target = names.get(tuple(e["pairs_with"].split("/", 1)))
                if target is not anchors[0] or e["role"] != "test":
                    raise SystemExit(f"invalid pairing {e}: must be a test split paired with the test anchor {anchors[0]}")


def check_config_against_registry(cfg: dict, entries: list[dict]) -> None:
    check_registry(entries)
    for split, spec in cfg["splits"].items():
        match = [e for e in entries if e["dataset"] == cfg["name"] and e["split"] == split
                 and int(e["base_seed"]) == int(cfg["base_seed"]) and int(e["split_id"]) == int(spec["split_id"])]
        if not match:
            raise SystemExit(f"{cfg['name']}/{split} (base_seed {cfg['base_seed']}, split_id {spec['split_id']}) is not in "
                             f"{REGISTRY}; register it first (append-only)")


def generate(cfg: dict, out_dir: Path) -> dict:
    settings = settings_from_config(cfg)
    validate_splits(cfg["splits"])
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
    check_config_against_registry(cfg, yaml.safe_load(REGISTRY.read_text())["entries"])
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
