#!/usr/bin/env python3
"""Inventory of a downloaded image dataset (P2 data cards; rule 11 and rule 4).

Usage:
  python -I scripts/p2_inventory.py configs/p2_inventory_<name>.yaml results/p2/inventory_<name>.json

(`-I`: the data are third-party downloads; nothing from the data folder is ever imported or executed.)

For every *.npy file under `root` it records: SHA-256 of the file, shape, dtype, value range, and a content
hash of the array. Files are loaded with allow_pickle=False, so a file that needs pickle (object arrays,
which can execute code when loaded) is refused and listed, never loaded. It then reports:
  - counts per split and class folder (root/<split>/<class>/*.npy), shapes and dtypes found;
  - duplicate images within a split and across splits (lenser.hashing.find_overlap): leakage check;
  - background statistics from the four corner patches of each image (noise level; a value of 0 means
    perfectly flat, i.e. noiseless corners), summarised per split and class;
  - the SHA-256 of the downloaded archive, if `archive` is given.
The per-file checksum list is written to `manifest` (committed), one line per file: sha256, bytes, path.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

from lenser import provenance
from lenser.hashing import array_sha256, file_sha256, find_overlap
from lenser.results_io import write_results


def corner_std(img: np.ndarray, size: int) -> float:
    """Mean standard deviation of the four size x size corner patches (2-D image, or first channel)."""
    if img.ndim == 2:
        a = img
    elif img.ndim == 3:
        a = img[..., 0] if img.shape[-1] <= 4 else img[0]  # channels-last or channels-first
    else:
        return float("nan")
    if min(a.shape) < 2 * size:
        return float("nan")
    a = a.astype(np.float64)
    patches = [a[:size, :size], a[:size, -size:], a[-size:, :size], a[-size:, -size:]]
    return float(np.mean([p.std() for p in patches]))


def summarise(values: list[float]) -> dict:
    v = np.array([x for x in values if np.isfinite(x)], dtype=float)
    if v.size == 0:
        return {"n": 0}
    return {"n": int(v.size), "min": float(v.min()), "median": float(np.median(v)), "max": float(v.max()),
            "fraction_exactly_zero": float(np.mean(v == 0.0))}


def inventory(root: Path, corner: int) -> dict:
    per_file, refused = [], []
    counts = Counter()
    shapes, dtypes = Counter(), Counter()
    hashes_by_split: dict[str, list[str]] = defaultdict(list)
    corners: dict[str, list[float]] = defaultdict(list)
    ranges: dict[str, list[float]] = defaultdict(lambda: [np.inf, -np.inf])
    for path in sorted(root.rglob("*.npy")):
        rel = path.relative_to(root)
        split, label = (rel.parts[0], rel.parts[1]) if len(rel.parts) >= 3 else ("_", rel.parts[0] if len(rel.parts) > 1 else "_")
        rec = {"path": rel.as_posix(), "bytes": path.stat().st_size, "sha256": file_sha256(path)}
        per_file.append(rec)
        try:
            arr = np.load(path, allow_pickle=False)
        except ValueError as e:  # object arrays need pickle: refuse
            refused.append({"path": rec["path"], "reason": str(e)[:200]})
            continue
        key = f"{split}/{label}"
        counts[key] += 1
        shapes[str(tuple(arr.shape))] += 1
        dtypes[str(arr.dtype)] += 1
        hashes_by_split[split].append(array_sha256(arr))
        if np.issubdtype(arr.dtype, np.number) and arr.size:
            r = ranges[key]
            r[0], r[1] = min(r[0], float(np.nanmin(arr))), max(r[1], float(np.nanmax(arr)))
            corners[key].append(corner_std(arr, corner))
    overlaps = find_overlap(hashes_by_split)
    within = {s: len(h) - len(set(h)) for s, h in hashes_by_split.items()}
    return {
        "n_files": len(per_file),
        "n_refused_pickle": len(refused),
        "refused": refused[:50],
        "counts": dict(sorted(counts.items())),
        "shapes": dict(shapes),
        "dtypes": dict(dtypes),
        "value_range": {k: {"min": v[0], "max": v[1]} for k, v in sorted(ranges.items())},
        "duplicates_within_split": within,
        "duplicates_across_splits": {f"{a}|{b}": len(v) for (a, b), v in overlaps.items()},
        "corner_std": {k: summarise(v) for k, v in sorted(corners.items())},
        "_per_file": per_file,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten (new dated config + new results file)")
    cfg = yaml.safe_load(Path(args.config).read_text())
    root = Path(cfg["root"])
    res = inventory(root, int(cfg.get("corner_size", 10)))
    per_file = res.pop("_per_file")
    manifest = Path(cfg["manifest"])
    manifest.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"{r['sha256']}  {r['bytes']}  {r['path']}" for r in per_file]
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    res["manifest"] = {"path": manifest.as_posix(), "sha256": file_sha256(manifest), "n_lines": len(lines)}
    res["total_bytes"] = sum(r["bytes"] for r in per_file)
    if cfg.get("archive"):
        a = Path(cfg["archive"])
        res["archive"] = {"path": a.name, "bytes": a.stat().st_size, "sha256": file_sha256(a)}
    res["source"] = cfg.get("source", {})
    digest = hashlib.sha256(manifest.read_bytes()).hexdigest()[:16]
    prov = provenance.collect(seed=0, config=cfg, dataset_version=f"{cfg['name']}:manifest:{digest}", entry_point=__file__)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"p2_inventory: {res['n_files']} files, {res['n_refused_pickle']} refused (pickle), counts={res['counts']}, "
          f"shapes={res['shapes']}, dtypes={res['dtypes']}, cross-split duplicates={res['duplicates_across_splits']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
