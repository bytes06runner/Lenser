from pathlib import Path

import numpy as np
import pytest
import yaml
from scipy.optimize import root

from lenser import counterimage as c

ROOT = Path(__file__).resolve().parents[1]


def test_reference_gradient():
    mod = pytest.importorskip("lenstronomy.LensModel.Profiles.nie_potential")
    x = np.array([[2., 1.5], [-8., 5.]])
    dx, dy = mod.NIEPotentialMajorAxis().derivatives(*x.T, 15., 2., .14)
    np.testing.assert_allclose(c.trace(x, .6, [15, 2, .14, 0, 0, 0]), x-.6*np.c_[dx, dy])


def test_other_images_agree_with_direct_2d_solver():
    p = [15, 1.5, .15, -.09, .04, .01]
    anchor = np.array([10., 4.])
    y = c.trace(anchor, .75, p)
    # Independent inversion using a grid of image-plane starts.
    solutions = []
    for start in np.ndindex(11, 11):
        fit = root(lambda xy: c.trace(xy, .75, p)-y, (np.array(start)-5)*3.)
        if fit.success and np.linalg.norm(fit.fun) < 1e-7 and all(
                np.linalg.norm(fit.x-other) > 1e-5 for other in [anchor]+solutions):
            solutions.append(fit.x)
    pred = c.predict(anchor, .75, p)
    assert len(pred) == len(solutions) > 0
    for point in solutions:
        assert min(np.linalg.norm(pred-point, axis=1)) < 1e-5


def test_round_model_and_singular_anchor():
    p = [10, .1, 0, 0, 0, 0]
    assert len(c.predict(np.array([8., 0]), .7, p)) == 2
    assert len(c.predict(np.array([16., 0]), .7, p)) == 0
    with pytest.raises(ValueError):
        c.predict(np.zeros(2), .7, p)


def test_matching_and_cardinality():
    x = np.array([[1., 0], [1.1, 0]])
    y = np.array([[1., 0], [10., 0]])
    row = c.score(x, y, 3., .2)
    assert row["loss"] == 1.5 and row["fraction"] == .5 and row["unmatched"] == 1
    assert c.score(np.empty((0, 2)), y, 3., .2)["loss"] == 3
    assert c.score(x, y[:1], 3., .2)["loss"] == 1.5


def test_no_duplicate_repair_and_transitive_partition():
    import importlib.util
    spec = importlib.util.spec_from_file_location("runner", ROOT/"scripts/s3_counterimage.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cfg = yaml.safe_load(m.CONFIG.read_text())
    rows = [dict(Mul=f"{i}.{j}", z=z, zconf=3) for i, z in enumerate(
        [1., 1.018, 1.036, 3., 4., 5.]) for j in [1, 2]]
    rows[-1]["Mul"] = rows[-2]["Mul"]
    rows[-3]["z"] = 4.9
    kept, log = m.roster(rows, cfg)
    assert log["5"]["reasons"] == ["duplicate_tag"]
    assert log["4"]["reasons"] == ["redshift_conflict"]
    assert m.blocks(kept, cfg) == [["0", "1", "2"], ["3"]]


def test_linearized_image_correction_and_anchor_invariance():
    p = [18., 1.7, .1, -.17, .12, -.04]
    x = np.array([[1., -8.], [11., 4.], [3., 8.]])
    ratio = .8
    jac = c.jacobian(x, ratio, p)
    h = 1e-5
    for i, direction in enumerate(np.eye(2)):
        diff = (c.trace(x+h*direction, ratio, p)-c.trace(x-h*direction, ratio, p))/(2*h)
        np.testing.assert_allclose(diff, jac[:, :, i], atol=1e-8)
    b = c.trace(x, ratio, p)
    delta = c.shifts(b, jac)
    np.testing.assert_allclose(c.shifts(b[::-1], jac[::-1])[::-1], delta, atol=1e-9)
    m = np.linalg.inv(jac)
    w = m.transpose(0, 2, 1) @ m
    source = np.linalg.solve(w.sum(axis=0), np.einsum("nij,nj->i", w, b))
    np.testing.assert_allclose(delta, np.einsum("nij,nj->ni", m, source-b), atol=1e-9)


def test_singular_system_fails():
    with pytest.raises(ValueError, match="rank"):
        c.shifts(np.zeros((2, 2)), np.zeros((2, 2, 2)))
