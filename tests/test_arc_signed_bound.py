from fractions import Fraction as Q

import pytest

from scripts import s3_arc_signed_bound as S


def rank(scores, y):
    return S.constraints(scores, y, 'pair', 0)


def test_must_exceed_full_and_respect_control():
    r = rank([0., 1.], [0., 1.])
    assert not S.feasible(r, S.UNIT)
    assert S.feasible(r, S.RAY)
    # The third trial rises on subtraction and caps the paired control at unity.
    y = [0., 1., -1.]
    r = rank([0., 1., -2.], y)
    c = S.constraints([1., 0., 0.], y, 'pair')
    assert S.feasible(r, S.RAY) and not S.feasible(r+c, S.RAY)
    assert S.feasible(c, S.POSITIVE)


def test_opposite_sign_only_and_parallel_tie():
    r = rank([0., 1.], [0., -1.])
    assert S.feasible(r) and not S.feasible(r, S.RAY)
    assert not S.feasible(rank([1., 1.], [0., 0.]))
    assert S.feasible(rank([1., 0.], [0., 0.]), S.UNIT)


def test_shared_strict_bounds_and_weak_singleton():
    a = rank([0., .5], [0., 1.])
    b = rank([0., -.5], [0., -1.])
    assert all(S.feasible(v, S.UNIT) for v in (a, b))
    assert not S.feasible(a+b)
    weak = [(u, v, False, k) for u, v, _, k in a+b]
    assert S.feasible(weak)
    for rows in (weak+a, weak+b, a+weak, b+weak):
        assert not S.feasible(rows)


def test_no_rounding_before_difference():
    r = rank([-1., 2.**-54], [0., 1.])
    assert S.bounds(r)[0][0] == 1 + Q(1, 2**54)
    r = rank([0., .5, -(.5+2.**-53)], [0., 1., -1.])
    assert S.feasible(r, S.UNIT)


def test_tied_control_and_zero_only():
    c = S.constraints([3., 3.], [0., -1.], 'pair')
    assert S.feasible(c, S.RAY) and not S.feasible(c, S.POSITIVE)


def test_contrast_sign_and_cost():
    m = dict(terms=[[2, 3], [1, 3], [0, -4]], energy=[2, 6], scores=[2, -1])
    assert S.contrasts(m, 0, 1) == [-1, -2, 4, 2, 3]
    with pytest.raises(AssertionError):
        S.contrasts(dict(m, scores=[1, 0]), 0, 1)


@pytest.mark.parametrize('y', [[1., 0.], [0.], [0., 2., 3.]])
def test_bad_direction(y):
    with pytest.raises(ValueError):
        rank([0., 1.], y)
