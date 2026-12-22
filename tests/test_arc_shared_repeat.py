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
