import numpy as np
import pytest

from scripts import s3_arc_shared_residual as S


def test_held_split_excludes_direct_exterior_noise():
    held = np.array([[10., 6., 1., 3.], [4., 3., 0., 1.]])
    exterior = np.array([[7., 5., 0., 2.]])
    mu = np.array([4., 3.])
    op = np.array([[1.], [0.]])
    cov = np.array([[2., 1.], [1., 2.]])
    t = np.eye(2)
    s, q, w, e, left, right = S.split(held, exterior, mu, op, cov, t)
    inv = np.array([[2., -1.], [-1., 2.]])/3
    np.testing.assert_allclose(q, [[2, 0], [1, 0], [3, 1]] @ inv)
    np.testing.assert_allclose(e, np.diag(inv))
    np.testing.assert_allclose(s[2]-q[2], -2*inv[0])
    np.testing.assert_allclose(w, [-3, 3] @ inv)
    assert not np.allclose(s[0]-w, q[0])
    np.testing.assert_array_equal(left, [1., 3.])
    np.testing.assert_array_equal(right, [2., 0.])
    with pytest.raises(ValueError):
        S.split(held, exterior, mu, op, cov, 0*t)
    with pytest.raises(AssertionError):
        S.split(held+1, exterior, mu, op, cov, t)


def test_stacked_cosine_keeps_sign_and_undefined():
    x = np.array([[1., 0.], [1., 1.]])
    assert S.cosine(x, -3*x) == pytest.approx(-1)
    assert S.cosine(x, [[1, 0], [-1, 0]]) == pytest.approx(0)
    assert S.cosine(x, x*0) is None
    with pytest.raises(ValueError):
        S.cosine(x, x.ravel())

def test_rivals_move_and_tied_rivals_do_not_hide_a_loss():
    from scripts import s3_arc_shared_residual_report as R
    z = np.array([5., 4., 4., 0.])
    r = np.array([2., 0., 1., 3.])
    assert R.contrast(z, z-r, r, 0) == ('1,2', '3', '1', '1', '-1')
    with pytest.raises(AssertionError):
        R.contrast(z, r-z, r, 0)
    with pytest.raises(ValueError):
        R.contrast(z, z-r, r, -1)


def test_profile_subtraction_is_signed_before_clipping():
    from scripts import s3_arc_shared_residual_report as R
    # Two fits with unequal energies. The average projection is normalized once.
    q = np.zeros((2, 3, 3))
    q[:, 0, :] = [[1., 3., -1.], [3., 1., -1.]]
    ref = dict(energy=[[1., 1., 1.], [7., 7., 7.]])
    smooth = np.array([0., -1., -2.])
    x = dict(smooth=smooth, signal=smooth*0, noise=smooth*0, total=smooth,
             b=np.array([-1., -2., -1.5]), peaks=[])
    R.add_terms(x, dict(held_terms=q, cosine=None), ref, 0)
    np.testing.assert_allclose(x['r'], [1., 1., -.5])
    assert x['remain'] == [0, 1]
    q[0, 1, 1] = 1.
    with pytest.raises(AssertionError):
        R.add_terms(x, dict(held_terms=q, cosine=None), ref, 0)


def test_leader_agreement_excludes_ties_and_nonpositive_peaks():
    from scripts.s3_arc_shared_residual_report import common_leader
    x = np.array([1., 0.])
    assert common_leader(x, 2*x)
    assert not common_leader(x, x[::-1])
    assert not common_leader(-x, -x)
    assert not common_leader(x+1, np.ones(2))
    assert not common_leader(np.ones(2), np.ones(2))
