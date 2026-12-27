"""Algebra checks only. No measured positions, membership or detector inputs."""

from fractions import Fraction as F
from itertools import product

import pytest

from lenser.pair_separation import separation_range


def test_direct_bound_and_clipping():
    assert separation_range(5, differential_slope=0, additive_limit=2) == (3, 7)
    assert separation_range(1, differential_slope=0, additive_limit=2) == (0, 3)
    assert separation_range(0, differential_slope=F(1, 2), additive_limit=0) == (0, 0)


def test_no_silent_finite_cap():
    for slope in (1, F(3, 2)):
        assert separation_range(0, differential_slope=slope, additive_limit=0) == (0, None)
    assert separation_range(3, differential_slope=1, additive_limit=1) == (1, None)
    near = 1 - F(1, 10**30)
    assert separation_range(1, differential_slope=near, additive_limit=0).upper == 10**30


def test_inverse_matches_forward_inequality_including_endpoints():
    # For given lengths, collinearity minimizes the required error.
    grid = [F(i, 4) for i in range(9)]
    for q, slope, limit in product(grid, repeat=3):
        lo, hi = separation_range(q, differential_slope=slope, additive_limit=limit)
        assert isinstance(lo, F) and (hi is None or isinstance(hi, F))
        for h in grid:
            # Contact at h must remain possible at exact equality.
            assert (lo > h) == (q > (1 + slope) * h + limit)
        probes = grid + [lo, lo / 2, lo + 1]
        probes += [hi, hi + F(1, 100), (hi + lo) / 2] if hi is not None else [F(10**30)]
        for length in probes:
            feasible = abs(q - length) <= slope * length + limit
            assert feasible == (lo <= length and (hi is None or length <= hi))


@pytest.mark.parametrize("invalid", [None, False, 0.1, float("inf"), float("nan"), "0", -1])
def test_fail_closed_on_invalid_or_missing_bounds(invalid):
    for key in ("measured", "differential_slope", "additive_limit"):
        inputs = dict(measured=1, differential_slope=0, additive_limit=0)
        inputs[key] = invalid
        with pytest.raises((TypeError, ValueError)):
            separation_range(**inputs)
    with pytest.raises(TypeError):
        separation_range(1)
