#!/usr/bin/env python3
"""The sealed shift ladder: cost estimate, generation, sealing and the leakage check (WP3; D-059, D-060).

  estimate <ladder.yaml> <out.json> [--rungs ...]
        Times images of every rung on the ladder's separate TIMING split (never the sealed lenses), after a warm-up
        image, and the information limit on `timing.information_n` images per class; finds which classes a rung
        actually changes (first timing image of each class compared with R0's), so unchanged classes are not
        counted twice; projects CPU hours, disk = upload size, and compares with the config's budget.
        Over budget = STOP AND REPORT (rule 8); nothing is shrunk silently.
  generate <ladder.yaml> --rung NAME [...] [--workers N] [--out-root DIR] [--results-dir DIR] [--allow-dirty]
        Renders a rung's sealed set block by block into <out-root>/<ladder>__<rung>/ (resumable; blocks are saved as
        each finishes). Refuses a dirty tree unless --allow-dirty (such sets can never be sealed).
  seal <ladder.yaml> --rung NAME [...] [--out-root DIR] [--results-dir DIR]
        Seals only if: the folder holds exactly the planned files, every block is complete and valid, all blocks
        carry one stamp whose sealed settings equal the CURRENT config's, and the rung's generate results file exists,
        is clean, and lists exactly these files with these hashes. Writes SEAL.json (lenser.seal.write_seal).
  disjoint <ladder.yaml> --train-hashes FILE [...] [--out-root DIR] [--rungs ...]
        Checks by content hash that no sealed image equals a training/validation image (lenser.hashing).

Images: noisy, on the R0 grid, min-max scaled per image, float16 (lenser.ladder).
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

DEFAULT_OUT_ROOT = Path("data/sealed")
DEFAULT_RESULTS = Path("results/p4/ladder")
# the code a sealed block depends on: the package and this script (not unrelated configs or scripts; D-060)
RENDER_CODE = ("src/lenser", "scripts/p4_ladder.py")
STAMP_PACKAGES = ("numpy", "scipy", "astropy", "lenstronomy", "pyHalo", "colossus", "mcfit", "numba")


# ------------------------------------------------------------------ stamps


def sealed_settings(cfg: dict, rung_name: str) -> dict:
    """Exactly what determines a rung's images (and nothing else: information, budget and timing settings may change
    without invalidating sealed blocks; QA of WP3)."""
    from lenser import ladder as L

    r = L.rung(cfg, rung_name)
    keys = ("name", "preset", "base_seed", "split", "split_id", "n_per_class", "block")
    settings = dict(L.rung_record(r)["settings"])
    settings.pop("cosmos_root", None)      # where the files are mounted is not part of the images; their hashes are
    return {**{k: cfg[k] for k in keys}, "overrides": cfg.get("overrides") or {}, "rung": rung_name,
            "rung_overrides": r.overrides, "instrument": r.instrument, "settings": settings}


def _cosmos_files(cfg: dict, rung_name: str) -> dict:
    """SHA-256 of the COSMOS catalogue files a real-galaxy rung reads (empty for other rungs)."""
    from lenser import ladder as L
    from lenser.hashing import file_sha256

    s = L.rung(cfg, rung_name).settings
    if s.source_model == "sersic":
        return {}
    root = Path(s.cosmos_root)
    return {p.name: file_sha256(p) for p in sorted(root.glob("*.fits"))}


def make_stamp(cfg: dict, rung_name: str) -> dict:
    from lenser import provenance

    return {"sealed_sha256": provenance.config_sha256(sealed_settings(cfg, rung_name)), "rung": rung_name,
            "code": provenance.code_fingerprint(paths=RENDER_CODE),
            "packages": provenance.package_versions(STAMP_PACKAGES),
            "platform": {"system": platform.system(), "machine": platform.machine(),
                         "python": platform.python_version()},
            "cosmos": _cosmos_files(cfg, rung_name)}


# ------------------------------------------------------------------ blocks


def _block_paths(d: Path, label: str, start: int) -> tuple[Path, Path]:
    return d / f"images_{label}_{start:06d}.npy", d / f"block_{label}_{start:06d}.json"


def planned_files(cfg: dict) -> set[str]:
    from lenser import ladder as L
    from lenser.sim.deeplense_like import CLASSES

    out = set()
    for c, start, _ in L.blocks(int(cfg["n_per_class"]), int(cfg["block"]), len(CLASSES)):
        npy, side = _block_paths(Path("."), CLASSES[c], start)
        out |= {npy.name, side.name}
    return out


def _block_done(npy: Path, side: Path, stamp: dict | None, n: int, num_pix: int) -> bool:
    """A block is done if both files exist, the sidecar lists n hashes and n parameter rows, the array file matches
    its recorded hash and has shape (n, num_pix, num_pix) and dtype float16. With a stamp, a block made with other
    sealed settings, code, packages or platform stops the run (never mixed into one set)."""
    from lenser.hashing import file_sha256

    if not (npy.exists() and side.exists()):
        return False
    meta = json.loads(side.read_text())
    if stamp is not None and meta.get("stamp") != stamp:
        raise SystemExit(f"{side} was made with other settings/code/packages/platform; use a fresh output folder")
    if not (meta.get("n") == n and len(meta.get("hashes", [])) == n and len(meta.get("meta", [])) == n
            and meta.get("npy_sha256") == file_sha256(npy)):
        return False
    arr = np.load(npy, mmap_mode="r", allow_pickle=False)
    return arr.shape == (n, num_pix, num_pix) and arr.dtype == np.float16


def _atomic_write(path: Path, write) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    write(tmp)
    os.replace(tmp, path)


def _save_block(d: Path, out: dict, stamp: dict) -> None:
    from lenser.hashing import file_sha256
    from lenser.sim.deeplense_like import CLASSES

    npy, side = _block_paths(d, CLASSES[out["class_id"]], out["start"])

    def save_npy(p):
        with open(p, "wb") as fh:
            np.save(fh, out["images"], allow_pickle=False)
    _atomic_write(npy, save_npy)
    doc = {"stamp": stamp, "n": int(len(out["hashes"])), "npy_sha256": file_sha256(npy), "hashes": out["hashes"],
           "meta": out["meta"]}
    _atomic_write(side, lambda p: p.write_text(json.dumps(doc, sort_keys=True, allow_nan=False)))


def results_path(cfg: dict, rung_name: str, results_dir: Path) -> Path:
    from lenser import ladder as L

    return results_dir / f"{L.set_name(cfg, rung_name)}.json"


# ------------------------------------------------------------------ generate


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
    out_path = results_path(cfg, rung_name, results_dir)
    if out_path.exists():
        raise SystemExit(f"{out_path} exists; results files are never overwritten")
    prov = provenance.collect(seed=int(cfg["base_seed"]), config=sealed_settings(cfg, rung_name),
                              dataset_version=L.set_name(cfg, rung_name), entry_point=__file__)
    if prov["git_dirty"] and not allow_dirty:
        raise SystemExit("the code is not committed (rule 7); commit first, or pass --allow-dirty for a throw-away set")
    d.mkdir(parents=True, exist_ok=True)
    code_at_start = provenance.code_fingerprint(paths=RENDER_CODE)
    stamp = make_stamp(cfg, rung_name)
    num_pix = L.rung(cfg, rung_name).target_num_pix
    plan = L.blocks(int(cfg["n_per_class"]), int(cfg["block"]), len(CLASSES))
    todo = [(int(cfg["split_id"]), c, s, e) for c, s, e in plan
            if not _block_done(*_block_paths(d, CLASSES[c], s), stamp, e - s, num_pix)]
    t0 = time.time()
    if todo:
        prewarm_caches()
        with ProcessPoolExecutor(max_workers=workers, initializer=L.worker_init, initargs=(cfg, rung_name)) as ex:
            futures = [ex.submit(L.render_block, job) for job in todo]
            for f in as_completed(futures):           # each block saved as soon as it finishes (QA of WP3)
                out = f.result()
                _save_block(d, out, stamp)
                print(f"  {CLASSES[out['class_id']]} {out['start']}: {len(out['hashes'])} images", flush=True)
    files, per_class = {}, {}
    for c, label in enumerate(CLASSES):
        hashes = []
        for _, start, stop in [b for b in plan if b[0] == c]:
            npy, side = _block_paths(d, label, start)
            if not _block_done(npy, side, stamp, stop - start, num_pix):
                raise SystemExit(f"block {npy.name} is missing or damaged")
            hashes += json.loads(side.read_text())["hashes"]
            files[npy.name] = file_sha256(npy)
            files[side.name] = file_sha256(side)
        per_class[label] = {"n": len(hashes), "content_hash_digest": digest(hashes),
                            "n_distinct_images": len(set(hashes))}
    if provenance.code_fingerprint(paths=RENDER_CODE) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is marked dirty and the set cannot be sealed")
    results = {"set": L.set_name(cfg, rung_name), "folder": str(d), **L.rung_record(L.rung(cfg, rung_name)),
               "stamp": stamp, "classes": per_class, "files": files, "seconds_this_run": time.time() - t0}
    results_dir.mkdir(parents=True, exist_ok=True)
    write_results(out_path, results=results, provenance=prov, allow_dirty=allow_dirty or prov["git_dirty"])
    return out_path


# ------------------------------------------------------------------ seal


def seal(cfg: dict, rung_name: str, out_root: Path, results_dir: Path) -> Path:
    from lenser import ladder as L
    from lenser import provenance
    from lenser.hashing import file_sha256
    from lenser.results_io import read_results
    from lenser.seal import write_seal
    from lenser.sim.deeplense_like import CLASSES

    d = out_root / L.set_name(cfg, rung_name)
    present = {p.name for p in d.iterdir()} if d.exists() else set()
    if any((d / n).is_dir() for n in present):
        raise SystemExit(f"cannot seal {d}: it contains a folder")
    if present != planned_files(cfg):
        raise SystemExit(f"cannot seal {d}: unexpected files {sorted(present - planned_files(cfg))}, "
                         f"missing {sorted(planned_files(cfg) - present)}")
    num_pix = L.rung(cfg, rung_name).target_num_pix
    stamps = set()
    for c, start, stop in L.blocks(int(cfg["n_per_class"]), int(cfg["block"]), len(CLASSES)):
        npy, side = _block_paths(d, CLASSES[c], start)
        if not _block_done(npy, side, None, stop - start, num_pix):
            raise SystemExit(f"cannot seal {d}: block {npy.name} is incomplete or damaged")
        stamps.add(json.dumps(json.loads(side.read_text())["stamp"], sort_keys=True))
    if len(stamps) != 1:
        raise SystemExit(f"cannot seal {d}: its blocks were made with different settings/code/packages/platform")
    stamp = json.loads(next(iter(stamps)))
    if stamp["rung"] != rung_name or stamp["sealed_sha256"] != provenance.config_sha256(sealed_settings(cfg, rung_name)):
        raise SystemExit(f"cannot seal {d}: it was generated with other sealed settings than the current config")
    rp = results_path(cfg, rung_name, results_dir)
    if not rp.exists():
        raise SystemExit(f"cannot seal {d}: no generate results file {rp}")
    doc = read_results(rp)
    if doc["provenance"]["git_dirty"]:
        raise SystemExit(f"cannot seal {d}: it was generated from uncommitted code (rule 7)")
    if doc["results"]["files"] != {n: file_sha256(d / n) for n in sorted(present)}:
        raise SystemExit(f"cannot seal {d}: its files differ from those recorded in {rp}")
    return write_seal(d, L.set_name(cfg, rung_name))


# ------------------------------------------------------------------ leakage check


def _train_hash_sets(f: Path) -> dict:
    """Hash lists from a training-hash results file (scripts/p4_training_hashes.py: results.splits.<name>.hashes),
    a plain JSON list, or {"hashes": [...]}."""
    doc = json.loads(Path(f).read_text())
    if isinstance(doc, dict) and "results" in doc:
        return {f"{Path(f).name}:{k}": v["hashes"] for k, v in doc["results"]["splits"].items()}
    return {f"train:{Path(f).name}": doc["hashes"] if isinstance(doc, dict) else doc}


def disjoint(cfg: dict, train_hash_files: list[Path], out_root: Path, rungs: list[str]) -> dict:
    """No sealed image equals a training or validation image (content hash). Each sealed folder is verified against
    its SEAL.json first, so the sidecar hashes are the sealed ones. Seed disjointness is guaranteed by the registry;
    the final training data use Sersic sources only. The DANN target split (fix 4) does use COSMOS galaxies,
    but only from buckets 0-7, never the sealed bucket 9 (checked in tests/test_fix_data.py)."""
    from lenser import ladder as L
    from lenser.hashing import assert_disjoint
    from lenser.seal import verify_seal
    from lenser.sim.deeplense_like import CLASSES

    sets = {}
    for f in train_hash_files:
        sets.update(_train_hash_sets(Path(f)))
    sealed = []
    for r in rungs:
        d = out_root / L.set_name(cfg, r)
        verify_seal(d)
        for c, start, _ in L.blocks(int(cfg["n_per_class"]), int(cfg["block"]), len(CLASSES)):
            sealed += json.loads(_block_paths(d, CLASSES[c], start)[1].read_text())["hashes"]
    # sealed against EACH training-side set (D-079). Training-side sets may share images among themselves by design
    # (the augmented copy keeps R0 conditions for about a quarter of the training lenses); their own disjointness
    # (train vs validation) is checked where they are built (lenser.baselines.prepare_sim).
    for name, hashes in sets.items():
        assert_disjoint({"sealed": sealed, name: hashes})
    return {"n_sealed": len(sealed), "n_train": {k: len(v) for k, v in sets.items()},
            "checked": "sealed vs each training-side set"}


# ------------------------------------------------------------------ cost estimate


def _render_seconds(cfg: dict, rung_name: str, n: int, split_id: int) -> tuple[dict, dict]:
    """Seconds per image per class (after a warm-up image) and the first image's content hash per class."""
    from lenser import ladder as L
    from lenser.sim.deeplense_like import CLASSES

    L.worker_init(cfg, rung_name)
    secs, first = {}, {}
    for c, label in enumerate(CLASSES):
        first[label] = L.render_block((split_id, c, 0, 1))["hashes"][0]       # warm-up (pools, caches) + hash
        t = time.perf_counter()
        L.render_block((split_id, c, 1, 1 + n))
        secs[label] = (time.perf_counter() - t) / n
    return secs, first


def _information_seconds(cfg: dict, rung_name: str, split_id: int, n: int, classes: list[str]) -> dict:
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
    for label in classes:
        times = []
        for i in range(n):
            seed = image_seed(int(cfg["base_seed"]), split_id, CLASSES.index(label), i)
            t = time.perf_counter()
            I.image_information(sim, label, seed, nuisance=nuisance, prior_variance=pv, los_samples=los)
            I.refit_snr(sim, label, seed, nuisance=nuisance, max_nfev=int(info.get("refit_max_nfev", 100)))
            times.append(time.perf_counter() - t)
        out[label] = float(np.mean(times))
    return out


def project(per_rung: dict, budget: dict) -> dict:
    """Totals and the budget verdict from per-rung projections (pure arithmetic, tested)."""
    tot = {k: float(sum(v[k] for v in per_rung.values())) for k in ("generation_cpu_hours", "information_cpu_hours",
                                                                       "disk_gb")}
    over = {k: v for k, v in tot.items() if v > float(budget[k])}
    return {"total": {**tot, "upload_gb": tot["disk_gb"]}, "over_budget": over,
            "verdict": "STOP AND REPORT" if over else "within budget"}


def estimate(cfg: dict, rungs: list[str]) -> dict:
    from lenser import ladder as L
    from lenser.sim.deeplense_like import CLASSES

    t, info = cfg["timing"], cfg["information"]
    n = int(cfg["n_per_class"])
    _, r0_first = _render_seconds(cfg, "R0", 1, int(t["split_id"]))
    per_rung = {}
    for name in rungs:
        secs, first = _render_seconds(cfg, name, int(t["n_per_class"]), int(t["split_id"]))
        changed = [c for c in CLASSES if name == "R0" or first[c] != r0_first[c]]
        info_classes = [c for c in ("cdm", "axion") if c in changed]
        n_info = n if name in info["all_images"] else min(n, int(info["first_n_per_class"]))
        isec = _information_seconds(cfg, name, int(t["split_id"]), int(t["information_n"]), info_classes)
        npix = L.rung(cfg, name).target_num_pix
        per_rung[name] = {"render_seconds_per_image": secs, "classes_changed_vs_R0": changed,
                          "information_classes": info_classes, "information_seconds_per_image": isec,
                          "information_images_per_class": n_info,
                          "generation_cpu_hours": sum(secs.values()) * n / 3600.0,
                          "information_cpu_hours": sum(isec.values()) * n_info / 3600.0,
                          "disk_gb": n * len(CLASSES) * npix * npix * 2 / 1e9}
        v = per_rung[name]
        print(f"  {name}: changed {changed}; generation {v['generation_cpu_hours']:.2f} CPU-h, information "
              f"{v['information_cpu_hours']:.2f} CPU-h, {v['disk_gb']:.2f} GB", flush=True)
    return {"per_rung": per_rung, **project(per_rung, cfg["budget"]), "budget": cfg["budget"],
            "note": "single-process timings after a warm-up image, on the machine in provenance; CPU hours divide "
                    "by the cores used; classes a rung does not change reuse R0's information values"}


def _require_committed(path: Path) -> None:
    """Sealing from the command line uses only a tracked, unmodified ladder config (QA of WP5)."""
    import subprocess

    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", str(path)], capture_output=True).returncode == 0
    clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", str(path)]).returncode == 0
    if not (tracked and clean):
        raise SystemExit(f"{path} must be committed and unmodified before sealing")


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
    s.add_argument("--results-dir", default=str(DEFAULT_RESULTS))
    dj = sub.add_parser("disjoint")
    dj.add_argument("config")
    dj.add_argument("--train-hashes", nargs="+", required=True)
    dj.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    dj.add_argument("--rungs", nargs="*", default=None)
    dj.add_argument("--out", required=True, help="results file of the check")
    args = ap.parse_args(argv)
    cfg = L.load_ladder(args.config)
    if args.cmd == "estimate":
        from lenser import provenance
        from lenser.results_io import write_results

        if Path(args.out).exists():
            raise SystemExit(f"{args.out} exists; results files are never overwritten")
        prov = provenance.collect(seed=int(cfg["base_seed"]), config=cfg,
                                  dataset_version=f"{cfg['name']} timing split", entry_point=__file__,
                                  packages=STAMP_PACKAGES)
        res = estimate(cfg, args.rungs or list(cfg["rungs"]))
        res["machine"] = {"cpu_count": os.cpu_count(), "platform": platform.platform()}
        write_results(args.out, results=res, provenance=prov)
        print(f"p4_ladder estimate: {res['verdict']}; totals {res['total']}")
        return 0
    if args.cmd == "generate":
        for r in args.rung:
            print(f"p4_ladder: wrote {generate(cfg, r, args.workers, Path(args.out_root), Path(args.results_dir), args.allow_dirty)}")
        return 0
    if args.cmd == "seal":
        _require_committed(Path(args.config))
        for r in args.rung:
            print(f"p4_ladder: sealed {seal(cfg, r, Path(args.out_root), Path(args.results_dir))}")
        return 0
    from lenser import provenance
    from lenser.results_io import write_results

    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    rungs = args.rungs or list(cfg["rungs"])
    res = disjoint(cfg, [Path(f) for f in args.train_hashes], Path(args.out_root), rungs)
    prov = provenance.collect(seed=int(cfg["base_seed"]), config={"ladder": args.config, "rungs": rungs,
                              "train_hashes": args.train_hashes}, dataset_version=cfg["name"], entry_point=__file__)
    write_results(args.out, results={**res, "rungs": rungs, "train_hash_files": args.train_hashes}, provenance=prov)
    print(f"p4_ladder: disjoint OK {res}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
