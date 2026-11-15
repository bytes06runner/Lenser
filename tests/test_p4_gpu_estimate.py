"""Tests for scripts/p4_gpu_estimate.py."""

import pytest

from conftest import load_module

G = load_module("scripts/p4_gpu_estimate.py", "p4_gpu_estimate")


def test_estimate_scales_epochs_seeds_and_size():
    ref = {"results": {"chunks": [{"model": "m", "train_seconds": 100.0, "history": [0] * 10}],
                       "data": {"counts": {"train": [100, 100, 100]}}}}
    plan = {"train_images": 600, "seeds": 2, "overhead_seconds_per_run": 0,
            "models": [{"name": "x", "reference": "r", "reference_model": "m", "epochs": 20}]}
    out = G.estimate(plan, {"r": ref})
    # 10 s/epoch x (600/300) x 20 epochs x 2 seeds = 800 s
    assert out["models"]["x"]["gpu_hours"] == pytest.approx(800 / 3600)
    with pytest.raises(ValueError):
        G.seconds_per_epoch(ref["results"], "other")
