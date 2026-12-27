"""Check proposed spectral bounds on a finite nonnegative light model.

All matrix entries and observations are closed rational intervals. No data,
fit, spatial correspondence or assumptions about an instrument are supplied.
"""

from fractions import Fraction

from lenser.centroid_reference import Interval, _exact


def _interval(bounds: Interval) -> Interval:
    lo, hi = map(_exact, bounds)
    if lo > hi:
        raise ValueError("reversed bounds")
    return Interval(lo, hi)


def _projection(coefficients, values):
    low = high = Fraction()
    for a, (lo, hi) in zip(coefficients, values, strict=True):
        low += a * (lo if a >= 0 else hi)
        high += a * (hi if a >= 0 else lo)
    return Interval(low, high)


def certified_light(*, response, target, measurements, lower, upper) -> Interval:
    """Enclose h.s given feasible s >= 0 and y=A.s, with uncertain A and h.

    Caller must establish feasibility, units, simultaneous coverage and model
    validity separately. This only verifies the supplied linear inequalities.
    Rows are measured channels and columns are latent components.
    """
    matrix = tuple(tuple(map(_interval, row)) for row in response)
    h = tuple(map(_interval, target))
    y = tuple(map(_interval, measurements))
    a, b = tuple(map(_exact, lower)), tuple(map(_exact, upper))
    if not matrix or not h or any(len(row) != len(h) for row in matrix):
        raise ValueError("empty or ragged response")
    if not len(a) == len(b) == len(y) == len(matrix):
        raise ValueError("inconsistent channel count")
    for column, (lo, hi) in zip(zip(*matrix, strict=True), h, strict=True):
        if _projection(a, column).upper > lo:
            raise ValueError("lower witness fails for an allowed response")
        if _projection(b, column).lower < hi:
            raise ValueError("upper witness fails for an allowed response")
    return _interval((_projection(a, y).lower, _projection(b, y).upper))
