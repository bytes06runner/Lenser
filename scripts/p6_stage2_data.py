#!/usr/bin/env python3
"""Stage 2 training, validation and fit data (configs/p6_stage2_v1.yaml `data`; D-137): render each registered set,
record every image's content hash (the record that must be committed BEFORE the prereg-v2 tag) and, with --store,
keep the images for training elsewhere.

Sets (names used in the record):
- m5_train, m5_val: the domain-randomised simulator (per-image PSF, noise and source amplitude from the image's own
  `augment` stream; wide lens population), through lenser.data (the same path the GPU job re-renders through).
- val_shift__<condition>: the fresh val_shift lenses at the 7 stage-1 conditions (ladder render path).
- k1_<family>_train / k1_<family>_val: each K1 family at its most severe rung (ladder render path; the instrument
  family on its own grid, resampled).
- k2_train / k2_val / k2_test: the realistic-CDM (pyHalo) setting (ladder render path).

Every set's registry entry is checked first. Ladder-path sets are saved block by block, so a stopped run resumes.
Hashes are of the image as the models see it before min-max scaling, the hash space of the sealed ladders.
--store writes data/cache/p6_stage2/<set>.npz (images float16, labels, hashes, source_galaxy). Without it only hashes
are kept (for sets the GPU job re-renders itself).

Usage: python scripts/p6_stage2_data.py configs/p6_stage2_v1.yaml results/p6/stage2_data_<part>.json \
         --sets m5_train m5_val [--store] [--workers 4]
"""

from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import yaml

OUT_DIR = Path("data/cache/p6_stage2")


def set_specs(cfg: dict) -> dict:
    """set name -> {kind, registry, split, split_id, n, settings / rung}."""
    d, out = cfg["data"], {}
    for split, sp in d["m5"]["splits"].items():
        out[f"m5_{split}"] = {"kind": "conditions", "registry": d["m5"]["registry"], "split": split,
                              "split_id": int(sp["split_id"]), "n": int(sp["n_per_class"]),
                              "overrides": d["m5"]["overrides"], "conditions": d["m5"]["conditions"]}
    vs = d["val_shift"]
    for cond, over in vs["conditions"].items():
        out[f"val_shift__{cond}"] = {"kind": "ladder", "registry": vs["registry"], "split": vs["split"],
                                     "split_id": int(vs["split_id"]), "n": int(vs["n_per_class"]), "rung": dict(over or {})}
    sz = d["k1_sizes"]
    for fam, f in d["k1"].items():
        for split, key, n in (("train", "train_split_id", sz["train_n_per_class"]), ("val", "val_split_id", sz["val_n_per_class"])):
            out[f"k1_{fam}_{split}"] = {"kind": "ladder", "registry": f["registry"], "split": split,
                                        "split_id": int(f[key]), "n": int(n), "rung": dict(f["rung"])}
    for split, sp in d["k2"]["splits"].items():
        out[f"k2_{split}"] = {"kind": "ladder", "registry": d["k2"]["registry"], "split": split,
                              "split_id": int(sp["split_id"]), "n": int(sp["n_per_class"]), "rung": dict(d["k2"]["rung"])}
    return out


def check_registered(cfg: dict, spec: dict) -> None:
    from lenser.registry import check_config_against_registry, load_registry

    check_config_against_registry({"name": spec["registry"], "base_seed": cfg["base_seed"],
                                   "splits": {spec["split"]: {"split_id": spec["split_id"]}}}, load_registry())


def render_conditions(cfg: dict, spec: dict, workers: int, keep: bool = True, log=print):
    from lenser.data import iter_sim_split_blocks
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    settings = SimSettings.from_dict(spec["overrides"], base=PRESETS[cfg["preset"]]).to_dict()
    X, y, h = [], [], []
    for c, _start, x, hs in iter_sim_split_blocks(settings, int(cfg["base_seed"]), spec["split_id"], spec["n"],
                                                  workers=workers, conditions=spec["conditions"]):
        if keep:
            X.append(x)
        h += list(hs); y.append(np.full(len(x), c, np.int64))
    return {"images": np.concatenate(X) if keep else None, "labels": np.concatenate(y), "hashes": h,
            "source_galaxy": np.full(len(h), -1, np.int64)}


def render_ladder(cfg: dict, name: str, spec: dict, workers: int, block: int = 250, keep: bool = True, log=print):
    from lenser import ladder as L
    from lenser.sim.deeplense_like import CLASSES

    lcfg = {"preset": cfg["preset"], "overrides": {}, "base_seed": int(cfg["base_seed"]), "rungs": {name: spec["rung"]}}
    jobs = [(spec["split_id"], c, s, min(s + block, spec["n"])) for c in range(len(CLASSES)) for s in range(0, spec["n"], block)]
    parts = OUT_DIR / ("parts" if keep else "parts_hashes") / name        # hash-only runs keep no images
    parts.mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs if not (parts / f"{j[1]}_{j[2]:06d}.npz").exists()]
    log(f"  {name}: {len(jobs) - len(todo)} of {len(jobs)} blocks already saved")
    if todo:
        from lenser.parallel import prewarm_caches

        prewarm_caches()
        with ProcessPoolExecutor(max_workers=workers, initializer=L.worker_init, initargs=(lcfg, name)) as ex:
            for r in ex.map(L.render_block, todo):
                np.savez(parts / f"{r['class_id']}_{r['start']:06d}.npz", hashes=np.array(r["hashes"]),
                         **({"images": r["images"]} if keep else {}),
                         source_galaxy=np.array([int(m.get("source_galaxy", -1)) for m in r["meta"]], np.int64))
    X, y, h, g = [], [], [], []
    for _, c, s, _ in sorted(jobs, key=lambda j: (j[1], j[2])):
        with np.load(parts / f"{c}_{s:06d}.npz") as z:
            if keep:
                X.append(z["images"])
            h += [str(v) for v in z["hashes"]]; g.append(z["source_galaxy"])
            y.append(np.full(len(z["hashes"]), c, np.int64))
    return {"images": np.concatenate(X) if keep else None, "labels": np.concatenate(y), "hashes": h,
            "source_galaxy": np.concatenate(g)}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.data import digest
    from lenser.hashing import assert_disjoint, file_sha256
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--store", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists: results are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    specs = set_specs(cfg)
    unknown = sorted(set(args.sets) - set(specs))
    if unknown:
        raise SystemExit(f"unknown sets {unknown}; choose from {sorted(specs)}")
    for s in args.sets:
        check_registered(cfg, specs[s])
    prov = provenance.collect(seed=int(cfg["base_seed"]), config={"stage2": cfg, "sets": args.sets, "store": args.store},
                              dataset_version=f"{cfg['name']} data", entry_point=__file__,
                              packages=(*provenance.DEFAULT_PACKAGES, "astropy", "scipy"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out, all_h = {}, {}
    for name in args.sets:
        spec = specs[name]
        r = (render_conditions(cfg, spec, args.workers, keep=args.store) if spec["kind"] == "conditions"
             else render_ladder(cfg, name, spec, args.workers, keep=args.store))
        rec = {"registry": spec["registry"], "split": spec["split"], "split_id": spec["split_id"], "n_per_class": spec["n"],
               "n": len(r["hashes"]), "n_distinct": len(set(r["hashes"])), "digest": digest(r["hashes"]), "hashes": r["hashes"],
               "galaxies": sorted({int(v) for v in r["source_galaxy"] if v >= 0})}
        if args.store:
            f = OUT_DIR / f"{name}.npz"
            np.savez(f, images=r["images"], labels=r["labels"], hashes=np.array(r["hashes"]), source_galaxy=r["source_galaxy"])
            rec["file"] = {"path": str(f), "sha256": file_sha256(f)}
        out[name] = rec
        all_h[name] = r["hashes"]
        print(f"{name}: {rec['n']} images, {rec['n_distinct']} distinct, digest {rec['digest'][:16]}", flush=True)
    # sets that share a split id (val_shift conditions) are the same lenses re-rendered: compare across splits only
    groups = {}
    for name in all_h:
        groups.setdefault(specs[name]["split_id"], set()).update(all_h[name])
    if len(groups) > 1:
        assert_disjoint({str(k): v for k, v in groups.items()})
    write_results(args.out, results={"sets": out}, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"p6_stage2_data: wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
