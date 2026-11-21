"""Tests for scripts/p3_snr_join.py (synthetic logits; no Kaggle outputs needed)."""

import json

import numpy as np
import pytest

from conftest import load_module, sim_extra

J = load_module("scripts/p3_snr_join.py", "p3_snr_join")


def test_equal_count_bins():
    b = J.equal_count_bins(np.array([5.0, 1.0, 3.0, 2.0, 4.0, 6.0]), 3)
    assert sorted(np.bincount(b).tolist()) == [2, 2, 2]
    assert b[1] == 0 and b[5] == 2


def test_class_slices_requires_contiguous_blocks():
    assert J.class_slices(np.array([0, 0, 1, 1, 2, 2]))["cdm"].tolist() == [2, 3]
    with pytest.raises(ValueError):
        J.class_slices(np.array([0, 1, 0, 1, 2, 2]))


@sim_extra
def test_analyse_finds_confidence_rising_with_signal():
    rng = np.random.default_rng(0)
    n = 300
    labels = np.repeat([0, 1, 2], n)
    snr = rng.uniform(0.1, 50, n)
    probs = np.zeros((3 * n, 3))
    probs[:n] = [0.8, 0.1, 0.1]
    for k, sl in ((1, slice(n, 2 * n)), (2, slice(2 * n, 3 * n))):
        p_true = 1 / 3 + (2 / 3) * (snr / 50)                 # more signal, more confident and correct
        probs[sl, k] = p_true
        probs[sl, 0] = 1 - p_true
    info = {c: {"per_image": {"snr_oracle": snr.tolist()}} for c in ("cdm", "axion")}
    out = J.analyse(probs, labels, info, ["snr_oracle"], n_bins=5, n_boot=50, boot_seed=0)
    rows = out["cdm"]["snr_oracle"]["bins"]
    assert rows[0]["mean_p_true"] < rows[-1]["mean_p_true"]
    assert out["cdm"]["snr_oracle"]["spearman_measure_vs_p_true"]["estimate"] > 0.99
    assert out["no_sub_reference"]["accuracy"] == 1.0


def test_load_test_logits_checks_hashes(tmp_path):
    from lenser.hashing import file_sha256

    (tmp_path / "logits").mkdir()
    f = tmp_path / "logits" / "m__s0.npz"
    np.savez(f, test_logits=np.zeros((3, 3)), test_labels=np.array([0, 1, 2]))
    res = {"chunks": [{"model": "m", "seed": 0, "files": {"logits": {"path": "logits/m__s0.npz", "sha256": file_sha256(f)}}}]}
    out = J.load_test_logits(res, tmp_path)
    assert out["m"][0][1].tolist() == [0, 1, 2]
    res["chunks"][0]["files"]["logits"]["sha256"] = "0" * 64
    with pytest.raises(ValueError):
        J.load_test_logits(res, tmp_path)


@sim_extra
def test_figure_is_written(tmp_path):
    rows = [{"measure_median": m, "accuracy": 0.5, "mean_confidence": 0.6} for m in (1.0, 2.0, 4.0)]
    table = {c: {"snr_oracle": {"bins": rows}} for c in ("cdm", "axion")}
    J.make_figure(table, ["snr_oracle"], "t", tmp_path / "f.png")
    assert (tmp_path / "f.png").stat().st_size > 1000
