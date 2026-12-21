import numpy as np
import pytest

from scripts import s3_arc_interference as I


@pytest.mark.parametrize('method', I.ARMS[2:])
@pytest.mark.parametrize('scale', [-2., 2.])
def test_collinear_loses_all_contrast(method, scale):
    y = np.array([0., 3., 1.])
    v, stats = I.project(4+scale*y, y, method)
    np.testing.assert_allclose(v, 4)
    assert stats['removed'] == pytest.approx(1)
    assert stats['cosine'] == pytest.approx(np.sign(scale))
    assert stats['slope'] == pytest.approx(scale)


@pytest.mark.parametrize('method', I.ARMS[2:])
def test_orthogonal_and_constant(method):
    y = np.array([0., 1., -1.])
    a = np.array([3., 4., 4.])
    v, stats = I.project(a, y, method)
    np.testing.assert_allclose(v, a)
    assert stats['removed'] == 0
    assert I.project(np.ones_like(a), y, method)[1]['cosine'] is None


def test_reference_and_centered_are_distinct():
    y = np.array([0., 1., 0.])
    a = np.array([0., 0., 1.])
    assert I.project(a, y, 'project')[1]['removed'] == 0.
    out, stats = I.project(a, y, 'centered')
    np.testing.assert_allclose(out, [0, .5, 1])
    assert stats['removed'] == pytest.approx(.25)


def test_equal_subtraction_identity_and_adaptive_loss():
    y = np.array([0., 1., -1.])
    c = np.array([1., 1., 2.])
    r = I.replay(c, c+3*y, 3*y, y, np.array([.3, .1, .2]), .3)
    assert r['near'] and r['nearest'] == 1
    assert I.checks(r, 'subtract') == [False, False, True, True]
    assert I.checks(r, 'project')[2:] == [False, False]
    assert r['arms']['project']['injected']['distance'] is None
    assert r['arms']['original']['injected']['margin'] == 3


def test_central_protection_and_ties():
    a = np.array([0., 1., -1.])
    r = I.replay(a, a, a, a, np.array([.1, .2, .3]), .2)
    assert I.checks(r, 'project') == [True, False, True, True]
    assert r['arms']['project']['injected']['winners'] == [0, 1, 2]
    with pytest.raises(ValueError, match='ambiguous'):
        I.replay(a, a, a, a, np.array([.1, .1, .3]), .2)


@pytest.mark.parametrize('bad', [[0., 0.], [1., 2.], [0., np.nan], [0., 1., 2.]])
def test_invalid_nuisance(bad):
    with pytest.raises(ValueError):
        I.project(np.array([2., 1.]), np.array(bad), 'project')
