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
