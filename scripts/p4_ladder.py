#!/usr/bin/env python3
"""The sealed shift ladder: cost estimate, generation and sealing (WP3 of docs/P4_build_plan.md; D-059).

  estimate <ladder.yaml> <out.json> [--rungs ...]
        Times a few images of every rung on the ladder's separate TIMING split (never the sealed lenses), and the
        information limit on one image per class for the rungs that get it, then projects CPU hours, disk and the
        information-limit cost for the full ladder and compares them with the config's budget. Over budget = the
        result says STOP AND REPORT (rule 8); nothing is shrunk silently.
  generate <ladder.yaml> --rung NAME [--rung ...] [--workers N] [--out-root DIR] [--results-dir DIR]
        Renders the rung's sealed set block by block into <out-root>/<ladder>__<rung>/ (resumable: a finished block
        whose stamp and file hash match is skipped) and writes a results file with provenance.
  seal <ladder.yaml> --rung NAME [...] [--out-root DIR]
        Verifies every block of the rung and writes SEAL.json (lenser.seal.write_seal). Refuses if incomplete.

Images: noisy, on the R0 grid, min-max scaled per image, float16 (lenser.ladder).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

DEFAULT_OUT_ROOT = Path("data/sealed")
DEFAULT_RESULTS = Path("results/p4/ladder")


# ------------------------------------------------------------------ generation


def _stamp(cfg: dict, rung_name: str) -> dict:
    """Everything that, if changed, makes a finished block invalid."""
    from lenser import provenance

    prov_packages = provenance.package_versions((*provenance.DEFAULT_PACKAGES, "astropy", "scipy", "lenstronomy",
                                                 "pyHalo", "colossus"))
    return {"config_sha256": provenance.config_sha256(cfg), "rung": rung_name,
            "code": provenance.code_fingerprint(), "packages": prov_packages}


def _block_paths(d: Path, label: str, start: int) -> tuple[Path, Path]:
    return d / f"images_{label}_{start:06d}.npy", d / f"block_{label}_{start:06d}.json"


def _block_done(npy: Path, side: Path, stamp: dict | None, n: int) -> bool:
    """A block is done if both files exist, it holds n images and the array file matches its recorded hash.
    With a stamp, a block made with other code, config or packages stops the run (never mixed into one set)."""
    from lenser.hashing import file_sha256

    if not (npy.exists() and side.exists()):
        return False
    meta = json.loads(side.read_text())
    if stamp is not None and meta.get("stamp") != stamp:
        raise SystemExit(f"{side} was made with other code/config/packages; use a fresh output folder")
    return meta.get("n") == n and meta.get("npy_sha256") == file_sha256(npy)


def _atomic_write_bytes(path: Path, write) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    write(tmp)
    os.replace(tmp, path)


def generate(cfg: dict, rung_name: str, workers: int, out_root: Path, results_dir: Path,
             allow_dirty: bool = False) -> Path:
    from lenser import ladder as L
    from lenser import provenance
    from lenser.data import digest
    from lenser.hashing import file_sha256
    from lenser.parallel import prewarm_caches
    from lenser.results_io import write_results
    from lenser.sim.deeplense_like import CLASSES

    d = out_root / L.set_name(cfg, rung_name)
    if (d / "SEAL.json").exists():
        raise SystemExit(f"{d} is already sealed")
    d.mkdir(parents=True, exist_ok=True)
    prov = provenance.collect(seed=int(cfg["base_seed"]), config=cfg, dataset_version=L.set_name(cfg, rung_name),
                              entry_point=__file__)
    code_at_start = provenance.code_fingerprint()
    stamp = _stamp(cfg, rung_name)
    todo = []
    for c, start, stop in L.blocks(int(cfg["n_per_class"]), int(cfg["block"]), len(CLASSES)):
        npy, side = _block_paths(d, CLASSES[c], start)
        if not _block_done(npy, side, stamp, stop - start):
            todo.append((int(cfg["split_id"]), c, start, stop))
    t0 = time.time()
    if todo:
        prewarm_caches()
        with ProcessPoolExecutor(max_workers=workers, initializer=L.worker_init, initargs=(cfg, rung_name)) as ex:
            for out in ex.map(L.render_block, todo):
                label = CLASSES[out["class_id"]]
                npy, side = _block_paths(d, label, out["start"])
                def _save(p, arr=out["images"]):
                    with open(p, "wb") as fh:
                        np.save(fh, arr, allow_pickle=False)
                _atomic_write_bytes(npy, _save)
                side_doc = {"stamp": stamp, "n": int(len(out["hashes"])), "npy_sha256": file_sha256(npy),
                            "hashes": out["hashes"], "meta": out["meta"]}
                _atomic_write_bytes(side, lambda p: p.write_text(json.dumps(side_doc, sort_keys=True,
                                                                             allow_nan=False)))
                print(f"  {npy.name}: {side_doc['n']} images", flush=True)
    files, per_class = {}, {}
    for c, label in enumerate(CLASSES):
        hashes = []
        for _, start, stop in [b for b in L.blocks(int(cfg["n_per_class"]), int(cfg["block"]), len(CLASSES))
                               if b[0] == c]:
            npy, side = _block_paths(d, label, start)
            if not _block_done(npy, side, stamp, stop - start):
                raise SystemExit(f"block {npy.name} is missing or damaged")
            hashes += json.loads(side.read_text())["hashes"]
            files[npy.name] = file_sha256(npy)
            files[side.name] = file_sha256(side)
        per_class[label] = {"n": len(hashes), "content_hash_digest": digest(hashes),
                            "n_distinct_images": len(set(hashes))}
    if provenance.code_fingerprint() != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    results = {"set": L.set_name(cfg, rung_name), "folder": str(d), **L.rung_record(L.rung(cfg, rung_name)),
               "classes": per_class, "files": files, "seconds_this_run": time.time() - t0}
    results_dir.mkdir(parents=True, exist_ok=True)
    out_path = results_dir / f"{L.set_name(cfg, rung_name)}.json"
    if out_path.exists():
        raise SystemExit(f"{out_path} exists; results files are never overwritten")
    write_results(out_path, results=results, provenance=prov, allow_dirty=allow_dirty or prov["git_dirty"])
    return out_path


def seal(cfg: dict, rung_name: str, out_root: Path) -> Path:
    from lenser import ladder as L
    from lenser.seal import write_seal
    from lenser.sim.deeplense_like import CLASSES

    d = out_root / L.set_name(cfg, rung_name)
    stamps = set()
    for c, start, stop in L.blocks(int(cfg["n_per_class"]), int(cfg["block"]), len(CLASSES)):
        npy, side = _block_paths(d, CLASSES[c], start)
        if not _block_done(npy, side, None, stop - start):
            raise SystemExit(f"cannot seal {d}: block {npy.name} is missing or damaged")
        stamps.add(json.dumps(json.loads(side.read_text())["stamp"], sort_keys=True))
    # all blocks from one code state, config and package set (sealing may happen later, on another machine)
    if len(stamps) != 1 or json.loads(next(iter(stamps)))["rung"] != rung_name:
        raise SystemExit(f"cannot seal {d}: its blocks were made with different code/config/packages or rung")
    extra = sorted(p.name for p in d.iterdir() if p.suffix == ".tmp")
    if extra:
        raise SystemExit(f"cannot seal {d}: unfinished temporary files {extra}")
    return write_seal(d, L.set_name(cfg, rung_name))


# ------------------------------------------------------------------ cost estimate


def _time_render(cfg: dict, rung_name: str, n: int, split_id: int) -> dict:
    from lenser import ladder as L
    from lenser.sim.deeplense_like import CLASSES

    L.worker_init(cfg, rung_name)
    out = {}
    for c, label in enumerate(CLASSES):
        t = time.perf_counter()
        L.render_block((split_id, c, 0, n))
        out[label] = (time.perf_counter() - t) / n
    return out


def _time_information(cfg: dict, rung_name: str, split_id: int) -> dict:
    from lenser import information as I
    from lenser import ladder as L
    from lenser.oracle import clean_simulator
    from lenser.sim.deeplense_like import CLASSES, image_seed

    r = L.rung(cfg, rung_name)
    sim = clean_simulator(r.settings)
    info = cfg["information"]
    nuisance = I.IMAGE_SOURCE_NUISANCE if rung_name in info.get("nuisance_image_source", []) else I.DEFAULT_NUISANCE
    pv = I.nuisance_prior_from_settings(sim, nuisance)
    los = int(info.get("los_samples", 0)) if r.settings.pyhalo_los_normalization > 0 else 0
    out = {}
    for label in ("cdm", "axion"):
        seed = image_seed(int(cfg["base_seed"]), split_id, CLASSES.index(label), 0)
        t = time.perf_counter()
        I.image_information(sim, label, seed, nuisance=nuisance, prior_variance=pv, los_samples=los)
        I.refit_snr(sim, label, seed, nuisance=nuisance, max_nfev=int(info.get("refit_max_nfev", 100)))
        out[label] = time.perf_counter() - t
    return out


def estimate(cfg: dict, rungs: list[str]) -> dict:
    from lenser.sim.deeplense_like import CLASSES

    t = cfg["timing"]
    info = cfg["information"]
    n, n_classes = int(cfg["n_per_class"]), len(CLASSES)
    per_rung, gen_h, info_h, disk = {}, 0.0, 0.0, 0.0
    for name in rungs:
        render = _time_render(cfg, name, int(t["n_per_class"]), int(t["split_id"]))
        g = sum(render.values()) * n / 3600.0
        n_info = n if name in info["all_images"] else min(n, int(info["first_n_per_class"]))
        it = _time_information(cfg, name, int(t["split_id"]))
        ih = sum(it.values()) * n_info / 3600.0
        from lenser import ladder as L

        npix = L.rung(cfg, name).target_num_pix
        dgb = n * n_classes * npix * npix * 2 / 1e9
        per_rung[name] = {"render_seconds_per_image": render, "generation_cpu_hours": g,
                          "information_seconds_per_image": it, "information_images_per_class": n_info,
                          "information_cpu_hours": ih, "disk_gb": dgb}
        gen_h, info_h, disk = gen_h + g, info_h + ih, disk + dgb
        print(f"  {name}: generation {g:.2f} CPU-h, information {ih:.2f} CPU-h, {dgb:.2f} GB", flush=True)
    b = cfg["budget"]
    over = {k: v for k, v in (("generation_cpu_hours", gen_h), ("information_cpu_hours", info_h), ("disk_gb", disk))
            if v > float(b[k])}
    return {"per_rung": per_rung, "total": {"generation_cpu_hours": gen_h, "information_cpu_hours": info_h,
                                            "disk_gb": disk}, "budget": b, "over_budget": over,
            "verdict": "STOP AND REPORT" if over else "within budget",
            "note": "single-process timings on the machine named in provenance; CPU hours divide by the cores used"}


# ------------------------------------------------------------------ main


def main(argv: list[str] | None = None) -> int:
    from lenser import ladder as L

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("estimate")
    e.add_argument("config")
    e.add_argument("out")
    e.add_argument("--rungs", nargs="*", default=None)
    g = sub.add_parser("generate")
    g.add_argument("config")
    g.add_argument("--rung", action="append", required=True)
    g.add_argument("--workers", type=int, default=2)
    g.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    g.add_argument("--results-dir", default=str(DEFAULT_RESULTS))
    g.add_argument("--allow-dirty", action="store_true")
    s = sub.add_parser("seal")
    s.add_argument("config")
    s.add_argument("--rung", action="append", required=True)
    s.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    args = ap.parse_args(argv)
    cfg = L.load_ladder(args.config)
    if args.cmd == "estimate":
        from lenser import provenance
        from lenser.results_io import write_results

        if Path(args.out).exists():
            raise SystemExit(f"{args.out} exists; results files are never overwritten")
        prov = provenance.collect(seed=int(cfg["base_seed"]), config=cfg, dataset_version=f"{cfg['name']} timing split",
                                  entry_point=__file__, packages=(*provenance.DEFAULT_PACKAGES, "astropy", "scipy",
                                                                  "lenstronomy", "pyHalo"))
        res = estimate(cfg, args.rungs or list(cfg["rungs"]))
        res["machine"] = {"cpu_count": os.cpu_count()}
        write_results(args.out, results=res, provenance=prov)
        print(f"p4_ladder estimate: {res['verdict']}; totals {res['total']}")
        return 0
    if args.cmd == "generate":
        for r in args.rung:
            print(f"p4_ladder: wrote {generate(cfg, r, args.workers, Path(args.out_root), Path(args.results_dir), args.allow_dirty)}")
        return 0
    for r in args.rung:
        print(f"p4_ladder: sealed {seal(cfg, r, Path(args.out_root))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
