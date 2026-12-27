"""D-448 algebra fixtures. The independent oracle enumerates Cartesian corners."""

from fractions import Fraction as F
from itertools import product

import pytest

from lenser.centroid_reference import Interval, Pixel, centroid_box, pair_error_squared


def corners(support):
    for weights in product(*[(F(p.low), F(p.high)) for p in support]):
        yield tuple(sum(p[j] * w for p, w in zip(support, weights)) / sum(weights)
                    for j in (0, 1))


A = (Pixel(1, 1, -1, F(2, 3)), Pixel(0, 1, 2, 5), Pixel(-2, 4, 0, 3))
B = (Pixel(-2, -1, 2, 4), Pixel(3, 0, 1, 7))
C = (Pixel(1, -2, 1, 1),)


@pytest.mark.parametrize("support", [A, B, C, A[::-1], B + C])
def test_axis_extrema_match_exhaustive_corners(support):
    expected = tuple(Interval(min(x), max(x)) for x in zip(*corners(support)))
    assert centroid_box(support) == expected


def test_error_contains_each_joint_corner_and_differential_shift():
    measured = (F(7, 3), -1)
    widths = (F(1, 7), F(1, 9))
    alternatives = [(A, B), (C, B)]
    lo, hi = pair_error_squared(measured, alternatives, frame_half_width=widths)
    for a, b in alternatives:
        for u, v, signs in product(corners(a), corners(b), product((-1, 1), repeat=2)):
            error = sum((measured[i] - u[i] + v[i] + signs[i] * widths[i]) ** 2
                        for i in (0, 1))
            assert lo <= error <= hi


def test_measured_sign_frame_allowance_and_shared_translation():
    d = (2, -3)
    for shift in (0, 10**28):
        left = (Pixel(shift + 3, shift - 2, 2, 4),)
        right = (Pixel(shift, shift, 1, 1),)
        assert pair_error_squared(d, [(left, right)], frame_half_width=(0, 0)) == (2, 2)
        assert pair_error_squared(d, [(left, right)], frame_half_width=(1, 2)) == (0, 13)


def test_alternatives_keep_pairing_and_do_not_average_away_bad_cases():
    def at(x):
        return (Pixel(x, 0, 1, 1),)
    paired = [(at(3), at(1)), (at(11), at(15))]
    assert pair_error_squared((0, 0), paired, frame_half_width=(0, 0)) == (4, 16)


@pytest.mark.parametrize("support", [
    (), A + A, (Pixel(0, 0, 2, 1),), (Pixel(0, 0, 0, 1),),
    (Pixel(0, 0, -2, 3), Pixel(1, 1, 2, 2)),
    (Pixel(None, 1, 1, 1),), (Pixel(0, 0, 1, float("inf")),),
])
def test_invalid_support_rejected(support):
    with pytest.raises((TypeError, ValueError)):
        centroid_box(support)


@pytest.mark.parametrize("alternatives, frame", [
    ([], (0, 0)), ([(A, B), None], (0, 0)), ([(A, B)], (-1, 0)),
    ([(A, B)], (None, 0)), ([(A, B)], (False, 0)), ([(A, B)], (0,)),
])
def test_missing_or_ambiguous_evidence_fails(alternatives, frame):
    with pytest.raises((TypeError, ValueError)):
        pair_error_squared((0, 0), alternatives, frame_half_width=frame)


def test_zero_lower_bound_does_not_witness_a_feasible_match():
    # The left centre lies on (t,t). Independent axis extrema forget x=y.
    left = (Pixel(0, 0, 1, 1), Pixel(1, 1, 0, 1))
    right = (Pixel(2, 2, 1, 1),)
    measured = (-2, F(-3, 2))
    lower, upper = pair_error_squared(measured, [(left, right)], frame_half_width=(0, 0))
    # True error t^2 + (1/2-t)^2 is minimized at t=1/4 and is still positive.
    assert lower == 0 < F(1, 8) <= upper
