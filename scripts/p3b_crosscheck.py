#!/usr/bin/env python3
"""Compare two runs of the same information-limit configuration image by image (reproducibility check).

Both files must be committed results written by scripts/p3_information.py with the same config (same images). For
every variant, class and per-image measure it reports the number of images, how many agree exactly, and the largest
and median relative difference, plus each run's commit, Python and key package versions.

Usage: python scripts/p3b_crosscheck.py <run A results.json> <run B results.json> <out.json>
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

PACKAGES = ("numpy", "scipy", "astropy", "lenstronomy", "pyHalo")


def compare(a: dict, b: dict) -> dict:
    ra, rb = a["results"], b["results"]
    if set(ra["variants"]) != set(rb["variants"]):
        raise SystemExit("the two runs have different variants")
    out = {}
    for vname, va in ra["variants"].items():
        vb = rb["variants"][vname]
        if va["overrides"] != vb["overrides"]:
            raise SystemExit(f"variant {vname}: different settings")
        out[vname] = {}
        for cls, ca in va["classes"].items():
            cb = vb["classes"][cls]
            out[vname][cls] = {}
            for key in sorted(set(ca["per_image"]) & set(cb["per_image"])):
                x = np.array(ca["per_image"][key], dtype=np.float64)
                y = np.array(cb["per_image"][key], dtype=np.float64)
                if x.shape != y.shape:
                    raise SystemExit(f"{vname}/{cls}/{key}: different numbers of images")
                ok = np.isfinite(x) & np.isfinite(y)
                rel = np.abs(x[ok] - y[ok]) / np.maximum(np.abs(y[ok]), 1e-300)
                out[vname][cls][key] = {"n": int(len(x)), "n_compared": int(ok.sum()),
                                        "n_identical": int(np.sum(x[ok] == y[ok])),
                                        "max_rel_diff": float(rel.max()) if len(rel) else None,
                                        "median_rel_diff": float(np.median(rel)) if len(rel) else None}
    return out


def run_info(doc: dict, path: str) -> dict:
    p = doc["provenance"]
    return {"path": path, "git_commit": p["git_commit"], "git_dirty": p["git_dirty"],
            "python": p["python_version"], "packages": {k: p["packages"].get(k) for k in PACKAGES},
            "seconds": doc["results"].get("seconds")}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_a")
    ap.add_argument("run_b")
    ap.add_argument("out")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    a, b = read_results(args.run_a), read_results(args.run_b)
    if a["provenance"]["git_dirty"] or b["provenance"]["git_dirty"]:
        raise SystemExit("both runs must be clean")
    results = {"run_a": run_info(a, args.run_a), "run_b": run_info(b, args.run_b), "comparison": compare(a, b)}
    prov = provenance.collect(seed=0, config={"run_a": args.run_a, "run_b": args.run_b},
                              dataset_version="results comparison", entry_point=__file__)
    write_results(args.out, results=results, provenance=prov)
    print(f"p3b_crosscheck: wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
