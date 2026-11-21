#!/usr/bin/env python3
"""U11 step 1: turn every real sample of amendment A3 into model inputs, before any frozen model is used (D-101).

Usage: python scripts/u11_prepare.py configs/u11_protocol_v1.yaml results/u11/prepared_v1.json --out-dir data/u11/prepared

Reads the downloads recorded in results/u11/fetch_hst_slacs_v1.json and results/u11/fetch_euclid_q1_v1.json (each
archive is re-hashed against its record first), applies A3's automatic exclusions, lens-light subtraction,
crop/resample and scaling, and writes one .npz per sample with three variants of every image:
  primary    lens light subtracted, min-max (controls without a lens light model: as observed)
  raw        lens light kept, min-max
  clip       lens light subtracted, 0.1/99.9-percentile clip, then min-max
plus ids, exclusion reasons and lens-light fit summaries. The results file lists every .npz with its SHA-256: the
inference step refuses anything else. Choices fixed here, from A3: Euclid Einstein radius = the posterior median
column `einstein_radius_effective_median_pdf` of modeling_lens_mass.csv; HST radius = SLACS SIE bSIE, the H1 median
where missing.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import yaml

from lenser import provenance
from lenser import u11 as U
from lenser.results_io import read_results, write_results

HST_SCALE, EUCLID_SCALE = 0.04, 0.1


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _variants(img: np.ndarray, light: np.ndarray | None, scale: float, n_field: int) -> dict:
    sub = img if light is None else img - np.nan_to_num(light, nan=0.0)
    return {"primary": U.to_model_input(sub, scale, n_field), "raw": U.to_model_input(img, scale, n_field),
            "clip": U.to_model_input(sub, scale, n_field, normalise="clip")}


def prepare_hst(cfg: dict, repo: Path, sample: str, log=print) -> dict:
    s = cfg["samples"][sample]
    doc = read_results(repo / s["source"])
    rows = [r for r in doc["results"]["targets"].values() if r["Lens"] == s["status"]]
    lens_radii = [float(r["bSIE"]) for r in doc["results"]["targets"].values() if r["Lens"] == "A" and r["bSIE"]]
    median_radius = float(np.median(lens_radii))
    n_field = int(cfg["preprocessing"]["hst_pixels"])
    out = {"ids": [], "primary": [], "raw": [], "clip": [], "excluded": {}, "fits": {}}
    for r in rows:
        path = repo / doc["provenance"]["config"]["dest"] / f"{r['Name']}.zip"
        if not path.exists() or _sha(path) != r["zip_sha256"]:
            raise SystemExit(f"{path}: missing or differs from the download record")
        got = U.hst_from_zip(path, s["member_suffix"])
        if got is None:
            out["excluded"][r["Name"]] = "band missing"
            continue
        sci, wht = got
        if sci.shape != (n_field, n_field):
            out["excluded"][r["Name"]] = f"cutout shape {sci.shape}"
            continue
        why = U.excluded(sci, wht, HST_SCALE)
        if why:
            out["excluded"][r["Name"]] = why
            continue
        theta = float(r["bSIE"]) if r["bSIE"] else median_radius
        light, info = U.fit_sersic_light(sci, wht, HST_SCALE, theta)
        for k, v in _variants(sci, light, HST_SCALE, n_field).items():
            out[k].append(v)
        out["ids"].append(r["Name"])
        out["fits"][r["Name"]] = {**info, "theta_e_used": theta}
    log(f"{sample}: {len(out['ids'])} kept, {len(out['excluded'])} excluded")
    return out


def prepare_euclid(cfg: dict, repo: Path, log=print) -> dict:
    doc = read_results(repo / cfg["samples"]["E1"]["source"])
    files = doc["results"]["files"]
    for name in ("lens.zip", "q1_discovery_engine_lens_catalog.csv", "modeling_lens_mass.csv"):
        if _sha(repo / files[name]["path"]) != files[name]["sha256"]:
            raise SystemExit(f"{name}: differs from the download record")
    with open(repo / files["q1_discovery_engine_lens_catalog.csv"]["path"], newline="") as f:
        cat = [r for r in csv.DictReader(f) if r["subset"] == "discovery_engine" and r["grade"] == "A"]
    with open(repo / files["modeling_lens_mass.csv"]["path"], newline="") as f:
        # a blank radius is unknown: the lens stays in E1 and is outside the radius-matched subset E1m (D-104)
        theta = {r["id_str"]: (float(r["einstein_radius_effective_median_pdf"])
                               if r["einstein_radius_effective_median_pdf"].strip() else None) for r in csv.DictReader(f)}
    n_field = int(cfg["preprocessing"]["euclid_pixels"])
    E1 = {"ids": [], "primary": [], "raw": [], "clip": [], "excluded": {}, "theta_e": {}}
    E0 = {"ids": [], "primary": [], "raw": [], "clip": [], "excluded": {}}
    with zipfile.ZipFile(repo / files["lens.zip"]["path"]) as z:
        for r in cat:
            got = U.euclid_from_zip(z, r["id_str"])
            if got is None:
                continue                                    # not modelled: outside lens.zip, so outside E1 by A3
            vis, rms = got["vis"], got["rms"]
            why = U.excluded(vis, rms, EUCLID_SCALE, weight_is_rms=True)
            if why is None and got["lens_light"] is None:
                why = "lens-light model missing"
            if why:
                E1["excluded"][r["id_str"]] = why
            else:
                for k, v in _variants(vis, got["lens_light"], EUCLID_SCALE, n_field).items():
                    E1[k].append(v)
                E1["ids"].append(r["id_str"])
                E1["theta_e"][r["id_str"]] = theta.get(r["id_str"])
            patch = vis[:n_field, :n_field]                 # E0: the top-left 76 x 76 pixels (A3)
            if not np.all(np.isfinite(patch)):
                E0["excluded"][r["id_str"]] = "non-finite pixel in the patch"
                continue
            for k, v in _variants(patch, None, EUCLID_SCALE, n_field).items():
                E0[k].append(v)
            E0["ids"].append(r["id_str"])
    log(f"E1: {len(E1['ids'])} kept, {len(E1['excluded'])} excluded; E0: {len(E0['ids'])} kept")
    return {"E1": E1, "E0": E0}


def save(sample: dict, path: Path) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    arrays = {k: np.stack(sample[k]).astype(np.float32) if sample[k] else np.zeros((0, 150, 150), np.float32)
              for k in ("primary", "raw", "clip")}
    np.savez_compressed(path, ids=np.array(sample["ids"]), **arrays)
    return {"path": str(path), "sha256": _sha(path), "n": len(sample["ids"]), "excluded": sample["excluded"],
            **{k: sample[k] for k in ("fits", "theta_e") if k in sample}}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--out-dir", default="data/u11/prepared")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load(Path(args.config).read_text())
    prov = provenance.collect(seed=0, config=cfg, dataset_version="U11 real images (A3)", entry_point=__file__)
    out_dir = repo / args.out_dir
    res = {}
    for name in ("H1", "H0", "H1n"):
        res[name] = save(prepare_hst(cfg, repo, name), out_dir / f"{name}.npz")
    eu = prepare_euclid(cfg, repo)
    for name in ("E1", "E0"):
        res[name] = save(eu[name], out_dir / f"{name}.npz")
    lo, hi = 1.0, 1.6
    res["E1m_ids"] = [i for i, th in eu["E1"]["theta_e"].items() if th is not None and lo <= th <= hi]
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    print(json.dumps({k: v["n"] if isinstance(v, dict) else len(v) for k, v in res.items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
