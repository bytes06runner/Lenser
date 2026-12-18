import numpy as np
import pytest

from lenser.map_background import predictor, apply


def test_guard_and_prediction():
    rng = np.random.default_rng(142)
    xy = np.column_stack([np.arange(6), np.zeros(6)])
    train = rng.normal(size=(50, 1)) + rng.normal(size=(50, 6))*.1
    mu, w, shrink = predictor(train, xy, 1.)
    assert 0 < shrink <= 1
    assert np.all(w[np.abs(np.subtract.outer(xy[:, 0], xy[:, 0])) <= 1] == 0)
    x = rng.normal(size=(4, 3, 6))
    before = apply(x, mu, w)
    x[..., 1:4] += 5
    after = apply(x, mu, w)
    np.testing.assert_allclose(after['distant'][..., 2] - before['distant'][..., 2], 5.)
    assert np.linalg.norm(w[2]) > 0


def test_fails_closed_without_predictors():
    with pytest.raises(ValueError, match='distant'):
        predictor(np.eye(4), np.ones((4, 2)), 1.)


def test_radial_spacing_at_exclusion_boundary():
    from scripts import s3_map_background as M
    grid, *_ = M.load(M.plan(True))
    gap = M.plan(True)['gap']
    d = np.linalg.norm(grid[:,None]-grid, axis=-1)
    boundary = np.isclose(d, M.plan()['gap'], atol=1.e-14, rtol=0)
    assert boundary.any() and not (d[boundary] > gap).any()
