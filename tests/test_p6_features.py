"""scripts/p6_features.py (D-129, post hoc): penultimate features reproduce the logits, the Gaussian scores rank
unfamiliar points higher, and the pixel summary is per class."""

import numpy as np
import pytest

from conftest import load_module

pf = load_module("scripts/p6_features.py", "p6_features_t")


@pytest.mark.parametrize("name", ["resnet18_pt", "vit_tiny"])
def test_penultimate_features_give_the_model_logits(name):
    import torch

    from lenser.models import build_model

    m = build_model(name, pretrained=False).eval()
    x = torch.randn(2, 1, 64, 64)
    with torch.no_grad():
        f, z = pf.penultimate(m, x)
        assert torch.allclose(z, m(x), atol=1e-4)
    assert f.shape == (2, 512 if name == "resnet18_pt" else 192)


def test_relative_mahalanobis_flags_points_away_from_the_data():
    rng = np.random.default_rng(0)
    y = np.repeat(np.arange(3), 300)
    F = rng.normal(0, 1, (900, 4)) + 4 * np.eye(3, 4)[y]
    G = pf.Gaussians(F, y)
    near = G.class_distances(F).argmin(axis=1)
    assert np.mean(near == y) > 0.95
    inside, outside = G.relative(F[:5]), G.relative(np.full((5, 4), 30.0))
    assert outside.min() > inside.max()


def test_pixel_stats_per_class():
    X = np.stack([np.full((4, 4), v, np.float16) for v in (0.1, 0.2, 0.9, 0.8)])
    s = pf.pixel_stats(X, np.array([0, 0, 1, 1]))
    assert s["mean"][0] == pytest.approx(0.15, abs=1e-3) and s["median"][1] == pytest.approx(0.85, abs=1e-3)


def test_dann_probe_auc_detects_a_shift_and_not_its_absence():
    pr = load_module("scripts/p6_dann_probe.py", "p6_dann_probe_t")
    rng = np.random.default_rng(2)
    a, b = rng.normal(0, 1, (300, 6)), rng.normal(0, 1, (300, 6))
    assert abs(pr.probe_auc(a, b) - 0.5) < 0.1
    assert pr.probe_auc(a, b + np.r_[2.0, np.zeros(5)]) > 0.9
