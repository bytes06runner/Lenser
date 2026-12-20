import numpy as np
import pytest
from lenser.arc_bank_error import predict


def test_constrained_gain_against_kkt_and_hidden_pixels():
    rng = np.random.default_rng(343)
    b = rng.normal(size=(12, 12))
    c = np.eye(len(b)) + b @ b.T
    t = rng.normal(size=(12, 3))
    a = np.arange(len(b)) < 4
    d = ~a
    r = rng.normal(size=len(b))
    pred, gain, rank = predict(c, a, d, t, r)
    system = np.block([[c[np.ix_(d,d)], t[d]], [t[d].T, np.zeros((3,3))]])
    rhs = np.vstack([c[np.ix_(d,a)], np.zeros((3,4))])
    np.testing.assert_allclose(gain, np.linalg.solve(system, rhs)[:d.sum()].T, atol=1e-12)
    assert rank == 3
    r[a] = np.nan
    np.testing.assert_array_equal(predict(c, a, d, t, r)[0], pred)
    delta = t @ rng.normal(size=3)
    np.testing.assert_allclose(predict(c, a, d, t, r+delta)[0], pred, atol=1e-12)
    duplicate = np.column_stack([t, t[:, 0]])
    np.testing.assert_allclose(predict(c, a, d, duplicate, r)[0], pred, atol=1e-12)


def test_no_available_directions_and_overlap():
    t = np.eye(4)
    a = np.arange(4) == 0
    for d in (~a, np.zeros_like(a)):
        pred, _, rank = predict(t, a, d, t, np.ones(4))
        assert rank == d.sum() and not pred.any()
    with pytest.raises(ValueError):
        predict(t, a, a, t, np.ones(4))
