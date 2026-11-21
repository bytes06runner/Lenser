"""Tests for scripts/p4_render_probe.py (D-080)."""

import importlib.util

import pytest

from conftest import REPO_ROOT, load_module

sim_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy")),
                                reason="needs the sim extra")
probe = load_module("scripts/p4_render_probe.py", "p4_render_probe")


def test_compare_uses_class_blocks_of_the_full_split():
    # full split: 4 per class; probe: first 2 per class
    recorded = {"hashes": ["a0", "a1", "a2", "a3", "b0", "b1", "b2", "b3", "c0", "c1", "c2", "c3"]}
    ok = probe.compare(recorded, ["a0", "a1", "b0", "b1", "c0", "c1"], n_full=4, n_probe=2)
    assert all(v["n_match"] == 2 and v["first_mismatch_index"] is None for v in ok.values())
    bad = probe.compare(recorded, ["a0", "a1", "b0", "XX", "c0", "c1"], n_full=4, n_probe=2)
    assert bad["cdm"]["n_match"] == 1 and bad["cdm"]["first_mismatch_index"] == 1
    with pytest.raises(ValueError):
        probe.compare(recorded, ["a0"], n_full=4, n_probe=2)


def test_config_points_at_the_final_training_data():
    import yaml

    cfg = yaml.safe_load((REPO_ROOT / "configs/p4_render_probe_v1.yaml").read_text())
    assert cfg["source_config"] == "configs/p4_final_models_v1.yaml"
    assert cfg["recorded_hashes"] == "results/p4/final_data_hashes_v1.json"


@sim_needed
def test_this_environment_reproduces_the_first_images():
    cfg = {"source_config": "configs/p4_final_models_v1.yaml", "recorded_hashes": "results/p4/final_data_hashes_v1.json",
           "n_per_class": 2, "splits": ["val"], "workers": 1}
    res = probe.run(cfg, REPO_ROOT)
    assert res["all_match"], res["splits"]
