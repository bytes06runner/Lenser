import numpy as np
import pytest

from scripts import s3_arc_shared_blocks as B


def fixture():
    m = np.eye(2)
    s = np.array([[1., .5], [.5, 1.]])
    l = np.diag([2., 1.])
    op = np.zeros((2, 1))
    return dict(variance=np.ones(2), mu=np.zeros(2), models=dict(Native=(op, m+s),
                Cubic=(op, m+l)), within=dict(Native=m+s, Cubic=m), bank=np.vstack([op.T, m]))


def test_conditional_blocks_and_template_cross():
    h = np.array([False, True, True])
    data = np.array([[0., 0., 0., 0.], [1., 1., 0., 0.], [-1., 0., 1., -2.]])
    fit = fixture()
    row, info = B.evaluate(fit, h, ~h, data)
    assert len(row) == 8
    assert info['condition']['CN'] == pytest.approx(1.)
    for cell in B.T.CELLS:
        assert row['N'+cell] == row['C'+cell]
    np.testing.assert_allclose(row['NCN']['observed'], [1., -1.])
    np.testing.assert_allclose(row['NNC']['energy'], np.diag(np.linalg.inv([[4., .5], [.5, 3.]])))


def test_indefinite_source_is_rejected():
    fit = fixture()
    fit['within']['Native'] = .5*np.eye(2)
    with pytest.raises(ValueError):
        B.blocks(fit)


def test_signed_effects_close_before_rms():
    from scripts import s3_arc_shared_blocks_report as R
    x = np.array([[1., 2.], [2., -1.], [3., 5.], [5., 7.]])
    y = np.array([[2., 0.], [3., 2.], [4., -1.], [5., 8.]])
    original = np.stack([x[0], y[0], x[3], y[3]])
    v = R.nested([x, y], original)
    np.testing.assert_allclose(v[-2]+v[-1], [3.5, 6.5])
    with pytest.raises(AssertionError):
        R.nested([x, y], original[[0, 2, 1, 3]])
    np.testing.assert_allclose(R.summary(np.stack([x, -x]))[2], np.zeros(7))
