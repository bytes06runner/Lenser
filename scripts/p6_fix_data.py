#!/usr/bin/env python3
"""Render the registered training-side images of fixes 4 and 5 once, keep them, and check them against the hashes
recorded before the tag (configs/p4_fix_data_v1.yaml, results/p4/fix_data_hashes_v1.json; D-078, D-119).

Sets: `dann_target` (fix 4's unlabelled target, 11,000 per class; the GPU job uses indices 0-9,999, never a label; its real-galaxy ids
are checked against every sealed rung, config leakage check dann_galaxies_vs_sealed_galaxies)
and the seven `val_shift__<condition>` sets (fix 5's fit data, 3,000 per class). Same render path as the hashes
(`lenser.ladder.render_block`, the ladder's instrument-grid path), so each set's digest must equal the recorded one;
a set that differs is refused and nothing of it is written. Blocks are saved as they finish, so a stopped run
resumes. Images are stored as the models see them (min-max, float16), with labels and hashes, in
data/cache/p6_fix_data/<set>.npz (gitignored); the results file lists each file's SHA-256.

Usage: python scripts/p6_fix_data.py configs/p4_fix_data_v1.yaml results/p6/fix_data_render_v1.json \
         [--sets dann_target val_shift] [--workers 4]
"""

from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import yaml

OUT_DIR = Path("data/cache/p6_fix_data")
HASHES = Path("results/p4/fix_data_hashes_v1.json")


def _hash_module():
    spec = spec_from_file_location("p4_fix_data_hashes_mod", Path(__file__).resolve().parent / "p4_fix_data_hashes.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def set_specs(cfg: dict, which: list[str]) -> dict:
    """set name -> (split_id, n_per_class) for the requested groups."""
    out = {}
    if "dann_target" in which:
        out["dann_target"] = (int(cfg["dann_target"]["split_id"]), int(cfg["dann_target"]["n_per_class"]))
    if "val_shift" in which:
        vs = cfg["val_shift"]
        for cond in vs["conditions"]:
            out[f"val_shift__{cond}"] = (int(vs["split_id"]), int(vs["n_per_class"]))
    return out


def render_set(lcfg: dict, name: str, split_id: int, n: int, block: int, workers: int, part_dir: Path, log=print) -> dict:
    """Render (resuming saved blocks) and return images, labels, hashes in canonical order (class, index)."""
    from lenser import ladder as L
    from lenser.sim.deeplense_like import CLASSES

    hm = _hash_module()
    jobs = hm._blocks(n, block, len(CLASSES), split_id)
    part_dir.mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs if not (part_dir / f"{j[1]}_{j[2]:06d}.npz").exists()]
    log(f"  {name}: {len(jobs) - len(todo)} of {len(jobs)} blocks already saved")
    if todo:
        from lenser.parallel import prewarm_caches

        prewarm_caches()
        with ProcessPoolExecutor(max_workers=workers, initializer=L.worker_init, initargs=(lcfg, name)) as ex:
            for r in ex.map(L.render_block, todo):
                np.savez(part_dir / f"{r['class_id']}_{r['start']:06d}.npz", images=r["images"],
                         hashes=np.array(r["hashes"]), source_galaxy=galaxy_ids(r["meta"]))
    X, y, h, g = [], [], [], []
    for _, c, s, _ in sorted(jobs, key=lambda j: (j[1], j[2])):
        with np.load(part_dir / f"{c}_{s:06d}.npz") as z:
            X.append(z["images"]); h += [str(x) for x in z["hashes"]]; g.append(z["source_galaxy"])
            y.append(np.full(len(z["images"]), c, dtype=np.int64))
    return {"images": np.concatenate(X), "labels": np.concatenate(y), "hashes": h, "source_galaxy": np.concatenate(g)}


def galaxy_ids(meta: list[dict]) -> np.ndarray:
    """Each image's real-galaxy id, -1 for an analytic (non-COSMOS) source."""
    return np.array([int(m.get("source_galaxy", -1)) for m in meta], dtype=np.int64)


def sealed_galaxies(repo: Path, sealed_root: Path = Path("data/sealed")) -> dict[str, set[int]]:
    """Every sealed rung's COSMOS source_galaxy ids, each set opened through the seal check first (rule 3)."""
    import json

    from lenser.seal import open_sealed_set

    out = {}
    for d in sorted((repo / sealed_root).iterdir()):
        if not (d / "SEAL.json").exists():
            continue
        open_sealed_set(d, repo)
        ids = set()
        for b in sorted(d.glob("block_*.json")):
            ids |= {int(m["source_galaxy"]) for m in json.loads(b.read_text())["meta"] if "source_galaxy" in m}
        out[d.name] = ids
    return out


def check_galaxies(target_ids: np.ndarray, sealed: dict[str, set[int]]) -> dict:
    """Config leakage check dann_galaxies_vs_sealed_galaxies: no real galaxy of the target is in any sealed rung.
    The sealed rungs share one test-galaxy pool with each other by design, so the target is compared with their
    union, not each pair of sets."""
    from lenser.hashing import assert_disjoint

    t = {str(int(i)) for i in target_ids if i >= 0}
    union = {str(i) for v in sealed.values() for i in v}
    assert_disjoint({"dann_target": t, "sealed_rungs": union})
    return {"n_target_galaxies": len(t), "n_sealed_galaxies": len(union),
            "sealed_sets_with_galaxies": {k: len(v) for k, v in sealed.items() if v}, "disjoint": True}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.data import digest
    from lenser.hashing import file_sha256
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--sets", nargs="+", default=["dann_target", "val_shift"], choices=["dann_target", "val_shift"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists: results are never overwritten")
    if args.workers > 4:
        raise SystemExit("at most 4 workers on the Mac (CLAUDE.md)")
    cfg = yaml.safe_load(Path(args.config).read_text())
    recorded = read_results(HASHES)["results"]["splits"]
    prov = provenance.collect(seed=int(cfg["base_seed"]), config=cfg, dataset_version=f"{cfg['name']} fix data (rendered)",
                              entry_point=__file__, packages=(*provenance.DEFAULT_PACKAGES, "astropy", "scipy"))
    lcfg = _hash_module().ladder_like(cfg)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, (split_id, n) in set_specs(cfg, args.sets).items():
        r = render_set(lcfg, name, split_id, n, int(cfg["block"]), args.workers, OUT_DIR / "parts" / name)
        dg = digest(r["hashes"])
        if dg != recorded[name]["digest"] or r["hashes"] != recorded[name]["hashes"]:
            raise SystemExit(f"{name}: rendered digest {dg[:16]} differs from the recorded {recorded[name]['digest'][:16]}")
        f = OUT_DIR / f"{name}.npz"
        leak = None
        if name == "dann_target":
            leak = check_galaxies(r["source_galaxy"], sealed_galaxies(Path(".")))
            print(f"dann_target: {leak['n_target_galaxies']} real galaxies, none in any sealed rung")
        np.savez(f, images=r["images"], labels=r["labels"], hashes=np.array(r["hashes"]),
                 source_galaxy=r["source_galaxy"])
        out[name] = {"leakage_dann_galaxies_vs_sealed_galaxies": leak, "path": str(f), "sha256": file_sha256(f), "n": int(len(r["labels"])), "digest": dg,
                     "matches_recorded_hashes": True}
        print(f"{name}: {len(r['labels'])} images, digest {dg[:16]} matches the record")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    write_results(args.out, results={"sets": out, "recorded": str(HASHES)}, provenance=prov, allow_dirty=args.allow_dirty)
    return 0


if __name__ == "__main__":
    sys.exit(main())
