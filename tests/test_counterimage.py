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
