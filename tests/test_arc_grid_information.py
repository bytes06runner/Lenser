import numpy as np
import pytest
from scipy.special import ndtr

from scripts import s3_arc_grid_information as M


def test_equal_covariance_recovers_original_scoring_at_every_noise_level():
    g = np.array([[2., .25],[.25, 1.]])
    a, c, h, _ = M.operators(g, g)
    np.testing.assert_allclose(a, np.eye(2), atol=1e-12)
    np.testing.assert_allclose(c, g)
    pair, = M.contrasts(g, g, h, 0)
    assert pair['ideal'] == pytest.approx(pair['current'])
    noise = np.random.default_rng(43).multivariate_normal([0.,0.],g,4096)
    for n in M.AVERAGES:
        data = M.compare(g[:,0], noise, a, g, c, np.diag(g), np.arange(2), .5, 0, n)
        assert data['change']['nearest'] == [0.,0.]
        assert data['weighted']['rank'] == pytest.approx(1+ndtr(-np.sqrt(n)*pair['ideal']/2))


def test_gaussian_density_difference_and_binary_optimum():
    v = np.array([[1.,.5],[.5,3.]])
    g = np.diag([2.,1.])
    y = np.array([1.,.5])
    a, c, h, info = M.operators(g,v)
    assert info['rank']==2
    def logpdf(z):
        return -.5*z@np.linalg.solve(v,z)
    np.testing.assert_allclose(a@y-.5*np.diag(c), [logpdf(y-x)-logpdf(y) for x in g.T])
    rival, = M.contrasts(g,v,h,1)
    assert rival['ideal'] > rival['current']
    assert rival['accuracy'] == pytest.approx(ndtr(np.sqrt(-2*logpdf(g[:,0]-g[:,1]))/2))


def test_singular_covariance_is_rejected():
    with pytest.raises(ValueError, match='singular'):
        M.operators(np.eye(2),np.ones((2,2)))


def test_center_excluded_before_search_algebra_and_zero_contrast_guard():
    np.testing.assert_array_equal(M.grid_matrix([1,0,1,1e15,-1e15,-1],2), np.eye(2))
    with pytest.raises(ValueError, match='contrast'):
        M.contrasts(np.eye(2), np.ones((2,2)), np.eye(2), 0)


def test_covariance_validation_on_ill_conditioned_measurements():
    rng = np.random.default_rng(912)
    q, _ = np.linalg.qr(rng.standard_normal((5,5)))
    v = (q*np.geomspace(1e-9,1,5))@q.T
    g = (q*np.geomspace(1e-5,1,5))@q.T
    a, c, _, info = M.operators(g,v)
    assert info['condition'] > 1e8
    np.testing.assert_allclose(c, g.T@np.linalg.solve(v,g), atol=1e-7)
