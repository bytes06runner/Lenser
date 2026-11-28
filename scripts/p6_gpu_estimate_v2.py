#!/usr/bin/env python3
"""GPU-hour projection for the stage-2 training runs (docs/preregistration_v2.md §7; rule 9; D-148), from committed
measurements only.

In plain words: stage-1 fix 3 trained the same network (resnet18_pt) with the same recipe (50 epochs, batch 128) on
the same amount of data (30,000 + 3,000 images per class) on a Kaggle T4. Its measured seconds per model are therefore
the best available estimate of one stage-2 model. Each stage-2 job (M5, the five K1 families, K2) needs
(models x seeds) such models. Jobs that simulate their images on the GPU machine (`dataset: sim`) also pay fix 3's
measured rendering time once per session; jobs that read pre-rendered files (`dataset: npz`) do not. A session is
limited to the job's `max_seconds`.

Assumption (stated, not measured): the stage-2 simulators render at fix 3's speed. M5's wider lens population and
source-amplitude draw do not change the image size or the simulator calls per image.

Usage: python scripts/p6_gpu_estimate_v2.py results/p6/gpu_estimate_v2.json
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import yaml

FIX3 = Path("results/kaggle/p6_fix3_aug_v1/v1/results.json")
JOBS = {"p6_m5_v1": "configs/p6_m5_v1.yaml", "p6_k1_F1_v1": "configs/p6_k1_F1_v1.yaml",
        "p6_k1_F2_v1": "configs/p6_k1_F2_v1.yaml", "p6_k1_F3_v1": "configs/p6_k1_F3_v1.yaml",
        "p6_k1_F4_v1": "configs/p6_k1_F4_v1.yaml", "p6_k1_R4a_v1": "configs/p6_k1_R4a_v1.yaml",
        "p6_k2_v1": "configs/p6_k2_v1.yaml"}


def estimate(fix3: dict, jobs: dict[str, dict]) -> dict:
    per_model = float(np.mean([c["train_seconds"] for c in fix3["chunks"]]))
    render = float(fix3["data"]["seconds_to_generate"])
    rows, total = {}, 0.0
    for name, cfg in jobs.items():
        n = len(cfg["models"]) * len(cfg["seeds"])
        setup = render if cfg["dataset"] == "sim" else 0.0
        per_session = max(1, int((float(cfg["max_seconds"]) - setup) // per_model))
        sessions = math.ceil(n / per_session)
        sec = n * per_model + sessions * setup
        rows[name] = {"models": n, "dataset": cfg["dataset"], "sessions": sessions, "gpu_hours": sec / 3600}
        total += sec
    return {"seconds_per_model_fix3": per_model, "render_seconds_fix3": render, "jobs": rows,
            "total_gpu_hours": total / 3600, "source": str(FIX3)}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    fix3 = read_results(repo / FIX3)["results"]
    jobs = {k: yaml.safe_load((repo / v).read_text()) for k, v in JOBS.items()}
    res = estimate(fix3, jobs)
    prov = provenance.collect(seed=0, config={"name": "p6_gpu_estimate_v2", "jobs": JOBS, "fix3": str(FIX3)},
                              dataset_version="fix-3 Kaggle timings", entry_point=__file__, repo_root=repo)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    for k, v in res["jobs"].items():
        print(f"{k}: {v['models']} models, {v['sessions']} session(s), {v['gpu_hours']:.1f} T4-hours")
    print(f"total {res['total_gpu_hours']:.1f} T4-hours")
    return 0


if __name__ == "__main__":
    sys.exit(main())
