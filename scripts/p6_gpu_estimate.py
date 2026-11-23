#!/usr/bin/env python3
"""GPU-hour estimate for the P6 training fixes 3 (augmentation) and 4 (DANN), from committed measurements (rule 9).

Measured inputs (committed files only):
- the final training run (results/kaggle/p4_final_v1/v1/p4_final_models_v1/results.json): the Kaggle T4 seconds of
  each resnet18_pt chunk (`train_seconds`) and the Kaggle CPU seconds to render the 99,000 training+validation
  images (`data.seconds_to_generate`);
- the Mac render times per image of the R4a rung (results/p4/ladder_cost_v1.json) and of R0, whose ratio scales the
  render time of the DANN target (Euclid VIS grid, real galaxies) relative to R0 renders.
Assumption (stated, not measured): a DANN step pushes 128 source + 128 target images through the backbone, so its
GPU time per epoch is `dann_compute_factor` (2.0) times model b's; the domain head (512-1024-1024-1) is negligible.
Rendering happens on the session's CPU before training but counts against the GPU session's wall time. The DANN
target (33,000 real-galaxy Euclid-grid images, about 32 times slower to render than R0 images) is rendered ONCE on the
Mac by scripts/p6_fix_data.py, checked against the recorded hashes and attached as a dataset (D-119), so the GPU
sessions only re-render the 99,000 source images; the estimate also reports the cost without that step.

Usage: python scripts/p6_gpu_estimate.py results/p6/gpu_estimate_v1.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import yaml

TRAINING = Path("results/kaggle/p4_final_v1/v1/p4_final_models_v1/results.json")
LADDER_COST = Path("results/p4/ladder_cost_v1.json")
FIXES = Path("configs/p6_fixes_v1.yaml")
FIX_DATA = Path("configs/p4_fix_data_v1.yaml")
DANN_COMPUTE_FACTOR = 2.0
SESSION_LIMIT_HOURS = 12.0


def estimate(training: dict, ladder_cost: dict, fixes: dict, fix_data: dict) -> dict:
    chunks = [c for c in training["chunks"] if c["model"] == fixes["augmentation"]["model"]]
    if not chunks:
        raise ValueError("no chunks of the fix model in the training results")
    train_h = float(np.mean([c["train_seconds"] for c in chunks])) / 3600.0
    n_rendered = sum(int(v) for v in training["data"]["counts"]["train"]) + sum(int(v) for v in training["data"]["counts"]["val"])
    render_h_per_image = float(training["data"]["seconds_to_generate"]) / 3600.0 / n_rendered
    rr = ladder_cost["per_rung"]

    def per_image(rung):
        return float(np.mean(list(rr[rung]["render_seconds_per_image"].values())))

    r4a_factor = per_image("R4a") / per_image("R0") if "R0" in rr else float("nan")
    aug = fix_data["augment"]["splits"]
    n_aug = 3 * (int(aug["aug_train"]["n_per_class"]) + int(aug["aug_val"]["n_per_class"]))
    n_target = 3 * int(fix_data["dann_target"]["n_per_class"])
    seeds3, seeds4 = len(fixes["augmentation"]["seeds"]), len(fixes["dann"]["seeds"])
    fix3 = {"seeds": seeds3, "train_hours_per_seed": train_h, "render_hours": n_aug * render_h_per_image}
    fix3["session_hours"] = fix3["render_hours"] + seeds3 * train_h
    dann_h = DANN_COMPUTE_FACTOR * train_h
    target_render_h = n_target * render_h_per_image * r4a_factor
    fix4_render = n_rendered * render_h_per_image          # the target is attached, not rendered in the session
    fix4 = {"seeds": seeds4, "train_hours_per_seed": dann_h, "render_hours": fix4_render,
            "r4a_render_factor": r4a_factor, "target_render_hours_if_rendered_in_session": target_render_h}
    fix4["session_hours"] = fix4_render + seeds4 * dann_h
    sessions = []
    for name, f in (("fix3", fix3), ("fix4", fix4)):
        per = max(1, int(np.floor((SESSION_LIMIT_HOURS * 0.8 - f["render_hours"]) / f["train_hours_per_seed"])))
        n_sess = int(np.ceil(f["seeds"] / per))
        f["seeds_per_session_at_80pct_of_limit"] = per
        f["sessions"] = n_sess
        f["gpu_hours_with_rendering_per_session"] = n_sess * f["render_hours"] + f["seeds"] * f["train_hours_per_seed"]
        sessions.append(f["gpu_hours_with_rendering_per_session"])
    return {"fix3_augmentation": fix3, "fix4_dann": fix4, "total_gpu_hours": float(sum(sessions)),
            "assumptions": {"dann_compute_factor": DANN_COMPUTE_FACTOR, "session_limit_hours": SESSION_LIMIT_HOURS,
                            "render_hours_per_image_kaggle_cpu": render_h_per_image,
                            "every session re-renders its data": True}}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists: results are never overwritten")
    fixes, fix_data = yaml.safe_load(FIXES.read_text()), yaml.safe_load(FIX_DATA.read_text())
    res = estimate(read_results(TRAINING)["results"], read_results(LADDER_COST)["results"], fixes, fix_data)
    prov = provenance.collect(seed=0, config={"name": "p6_gpu_estimate_v1", "inputs": [str(TRAINING), str(LADDER_COST)]},
                              dataset_version="n/a", entry_point=__file__)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    for k in ("fix3_augmentation", "fix4_dann"):
        f = res[k]
        print(f"{k}: {f['seeds']} seeds, {f['sessions']} session(s), about {f['gpu_hours_with_rendering_per_session']:.1f} GPU-hours")
    print(f"total: about {res['total_gpu_hours']:.1f} GPU-hours")
    return 0


if __name__ == "__main__":
    sys.exit(main())
