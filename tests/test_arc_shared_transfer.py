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


def test_fixed_ties_and_reselection_interaction():
    from scripts import s3_arc_shared_transfer_report as R
    x = np.array([[3., 1., 1.], [3., 2., 1.], [3., 1., 2.], [3., 2., 2.]])
    a, b, c = list(R.gap_sets(x, 0))
    assert a[1] == ['1']*4 and b[1] == ['2']*4
    assert c[1] == ['1,2', '1', '2', '1,2']
    assert R.effects(a[2])[4] == R.effects(b[2])[4] == 0
    assert R.effects(c[2])[4] == 1
    assert R.leaders(-x) == [[]]*4
    with pytest.raises(ValueError):
        list(R.gap_sets(x, -1))


def test_pair_rms_switches_and_orientation():
    from scripts import s3_arc_shared_transfer_report as R
    a = np.array([1., -1., 0.])
    x = np.stack([a, 2*a, -a, -2*a])
    np.testing.assert_allclose(R.pair_rms(x), np.sqrt(2)*np.array([1, 1, 2, 4, 2, 0, 3]))
    np.testing.assert_allclose(R.pair_rms(x), R.pair_rms(x[:, ::-1]))
    with pytest.raises(ValueError):
        R.check_order(a*1e-9, -a*1e-9)


def test_pooled_weight_per_galaxy():
    from scripts import s3_arc_shared_transfer_report as R
    u = np.array([[0., 0.], [1., 0.], [0., 0.], [1., 0.]])
    def row(g, a):
        return dict(galaxy=g, maps={'control': [a*u]})
    rows = [row('a', 1.), row('a', 1.), row('b', 3.)]
    assert R.pooled(rows, 0, 'control')[-2] == pytest.approx(np.sqrt(5.))
