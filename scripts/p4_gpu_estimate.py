#!/usr/bin/env python3
"""GPU-hour estimate for a planned training run, from the epoch times recorded in committed results (rule 9).

For each planned model the script takes the mean seconds per epoch of that model in the reference results file(s)
(per chunk: train_seconds / number of epochs run), scales by the planned epochs, seeds and training-set size
relative to the reference, adds a fixed per-run overhead, and prints the total.

Usage: python scripts/p4_gpu_estimate.py configs/p4_gpu_estimate_v1.yaml results/p4/gpu_estimate_v1.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import yaml


def seconds_per_epoch(results: dict, model: str) -> float:
    vals = [c["train_seconds"] / len(c["history"]) for c in results["chunks"] if c["model"] == model and c["history"]]
    if not vals:
        raise ValueError(f"no chunks of model {model!r} in the reference results")
    return float(np.mean(vals))


def estimate(plan: dict, refs: dict[str, dict]) -> dict:
    out, total = {}, 0.0
    for m in plan["models"]:
        ref = refs[m["reference"]]
        spe = seconds_per_epoch(ref["results"], m["reference_model"])
        ref_n = sum(ref["results"]["data"]["counts"]["train"])
        scale = float(plan["train_images"]) / ref_n
        secs = spe * scale * int(m["epochs"]) * int(plan["seeds"]) + float(plan["overhead_seconds_per_run"]) * int(plan["seeds"])
        out[m["name"]] = {"seconds_per_epoch_reference": spe, "size_scale": scale, "epochs": int(m["epochs"]),
                          "seeds": int(plan["seeds"]), "gpu_hours": secs / 3600.0}
        total += secs
    return {"models": out, "total_gpu_hours": total / 3600.0}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    refs = {k: read_results(Path(v)) for k, v in cfg["references"].items()}
    res = estimate(cfg["plan"], refs)
    prov = provenance.collect(seed=0, config=cfg, dataset_version="estimate", entry_point=__file__)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    print("p4_gpu_estimate: " + ", ".join(f"{k} {v['gpu_hours']:.1f} h" for k, v in res["models"].items())
          + f"; total {res['total_gpu_hours']:.1f} GPU-hours")
    return 0


if __name__ == "__main__":
    sys.exit(main())
