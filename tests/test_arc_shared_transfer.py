import numpy as np
import pytest

from scripts import s3_arc_shared_transfer as T


def example(same_op=False, same_cov=False):
    a, b = np.array([[1.], [0.]]), np.array([[0.], [1.]])
    v, u = np.eye(2), np.array([[2., 1.], [1., 2.]])
    models = dict(Native=(a, v), Cubic=(a if same_op else b, v if same_cov else u))
    fit = dict(models=models, bank=np.array([[1., 2.], [3., 1.], [1., 0.]]), mu=np.array([3., 4.]))
    h = np.array([False, True, True])
    mean = np.array([[1., 1., 0., 0.], [4., 2., 1., 1.], [2., 4., 1., -3.]])
    return T.cross(fit, h, ~h, mean)


def test_crossed_factors():
    a, b = example(same_op=True), example(same_cov=True)
    assert a['NN'] == a['CN'] and a['NC'] == a['CC']
    assert b['NN'] == b['NC'] and b['CN'] == b['CC']
    cells = example()
    t = np.array([[2., -1.], [1., 0.]])
    w = np.array([[2., -1.], [-1., 2.]]) @ t / 3
    np.testing.assert_allclose(cells['NC']['observed'], [1., -2.] @ w)
    np.testing.assert_allclose(cells['NC']['energy'], (w*t).sum(axis=0))
    assert cells['CC']['energy'] != cells['NC']['energy']


def test_normalize_after_fit_mean():
    def fit(x, e):
        return dict(q=[[x, -x], [0., 0.], [0., 0.]], observed=[x, -x], energy=[e, e])
    pair = [fit(4., 1.), fit(-2., 7.)]
    np.testing.assert_allclose(T.components(pair)[0], [.5, -.5])
    np.testing.assert_array_equal(T.components(pair), T.components(pair[::-1]))
    with pytest.raises(ValueError):
        T.components([fit(1., 0.), pair[1]])


def test_invalid_covariances():
    for cov in (np.array([[1., 1.], [0., 1.]]), np.ones((2, 2))):
        with pytest.raises((ValueError, np.linalg.LinAlgError)):
            T.solve(np.eye(2), cov, np.zeros(2), np.zeros((2, 3)))
