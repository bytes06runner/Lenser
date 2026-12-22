import numpy as np
import pytest

from scripts import s3_arc_shared_repeat as L


def test_shared_mean_noise_and_opposing_weights():
    w = np.array([[1., 2.], [2., 1.]])
    variance = np.array([2., 8.])
    en = np.ones((2, 2))
    p, k = L.law([w, -w], en, variance)
    np.testing.assert_array_equal(k, np.zeros((2, 2)))
    np.testing.assert_array_equal(p, np.zeros((2, 2)))
    p, k = L.law([w, w], en, variance)
    np.testing.assert_allclose(k, w.T @ np.diag([1., 4.]) @ w)
    p, k = L.law([w, 0*w], [[1., 7.], [7., 1.]], variance)
    np.testing.assert_allclose(p, w/4)
    with pytest.raises(ValueError):
        L.law([w, w], en, -variance)


def test_maximum_and_tied_noise():
    from scripts import s3_arc_shared_repeat_report as R
    h = R.root(np.ones((2, 2)))
    p, rivals, bound = R.bounds(np.array([0., 0.]), h, 0)
    assert p == .5 and rivals[1] == 0 and bound == 0
    z, fraction = R.sample(np.ones(2), h, 23, (1,), 128)
    assert fraction > 0 and np.all(z == -1)
    assert R.prob(1., 0.) == 1 and R.prob(-1., 0.) == 0
    with pytest.raises(ValueError):
        R.root(np.array([[1., 2.], [2., 1.]]))


def test_repeat_observed_control_and_injection_targets():
    from scripts import s3_arc_shared_repeat_report as R
    mu = np.array([2., 1., -2.])
    obs = np.array([-1., 2., -1.])
    def check(j, x=obs):
        return R.measure(mu, np.zeros((3, 3)), x, j, 1, (2,), 10)
    assert check(None)['targets'][0]['j'] == 1
    assert check(None)['targets'][0]['hit'] == 0
    assert check(None, -mu**2)['targets'] == []
    assert check(0)['targets'][0]['hit'] == 10
    assert check(2)['targets'][0]['bound'] == 0
    assert R.bounds(np.array([0., 0.]), np.eye(2), 0)[2] == .5


def test_bound_retains_small_tail_and_finds_a_different_rival():
    from scripts import s3_arc_shared_repeat_report as R
    m = np.array([1., 4., 2.])
    h = np.diag([.01, 100., .01])
    logp, rival = R.log_bound(m, h, 0)
    assert np.isfinite(logp) and logp < -300 and rival == 'trial 2'
    assert R.bounds(m, h, 0)[-1] == 0.
