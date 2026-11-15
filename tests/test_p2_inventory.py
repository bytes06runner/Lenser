"""Offline tests for scripts/p2_inventory.py."""

import numpy as np

from conftest import load_module

inv = load_module("scripts/p2_inventory.py", "p2_inventory")


def _write(root, rel, arr):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    np.save(p, arr)


def test_inventory_counts_duplicates_and_refuses_pickle(tmp_path):
    rng = np.random.default_rng(0)
    a, b = rng.normal(size=(30, 30)), rng.normal(size=(30, 30))
    _write(tmp_path, "train/no/1.npy", a)
    _write(tmp_path, "train/no/2.npy", a)            # duplicate within train
    _write(tmp_path, "val/no/1.npy", a)              # leaks into val
    _write(tmp_path, "val/sphere/1.npy", np.zeros((30, 30)))   # flat image: corner std 0
    _write(tmp_path, "train/vort/1.npy", b)
    np.save(tmp_path / "train" / "vort" / "obj.npy", np.array([b, 3.0], dtype=object), allow_pickle=True)
    out = inv.inventory(tmp_path, corner=5)
    assert out["n_files"] == 6 and out["n_refused_pickle"] == 1
    assert out["counts"] == {"train/no": 2, "train/vort": 1, "val/no": 1, "val/sphere": 1}
    assert out["duplicates_within_split"]["train"] == 1
    assert out["duplicates_across_splits"] == {"train|val": 1}
    assert out["corner_std"]["val/sphere"]["fraction_exactly_zero"] == 1.0
    assert out["corner_std"]["train/no"]["min"] > 0


def test_corner_std_handles_channels():
    img = np.zeros((3, 40, 40))
    img[0] = np.random.default_rng(1).normal(size=(40, 40))
    assert inv.corner_std(img, 5) > 0                       # channels-first: first channel used
    assert inv.corner_std(np.zeros((40, 40, 3)), 5) == 0.0  # channels-last
    assert np.isnan(inv.corner_std(np.zeros(10), 5))
