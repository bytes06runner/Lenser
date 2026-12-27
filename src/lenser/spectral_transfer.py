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


def certify_coordinate(*, response, measurements, pixels, coordinates, proposed,
                       total_lower, below, above) -> Interval:
    """Check a proposed centroid interval for one fixed, identified footprint.

    Each row of pixels maps the same latent scene to a Hubble pixel. Three
    channel coefficient vectors must bound the total from below and the
    two signed violations from above. See D-449 for the inequalities.
    Feasibility and physical validity remain external requirements.
    """
    matrix = tuple(tuple(map(_interval, row)) for row in response)
    y = tuple(map(_interval, measurements))
    h = tuple(tuple(map(_interval, row)) for row in pixels)
    x = tuple(map(_exact, coordinates))
    span = _interval(proposed)
    if not matrix or not y or not h or len(h) != len(x) or len(matrix) != len(y):
        raise ValueError("inconsistent or missing channels or pixels")
    if not h[0] or any(len(row) != len(h[0]) for row in matrix + h):
        raise ValueError("inconsistent latent dimensions")

    def upper_limit(weights, witness):
        coefficients = tuple(map(_exact, witness))
        for observed, target in zip(zip(*matrix), zip(*h), strict=True):
            if _projection(coefficients, observed).lower < _projection(weights, target).upper:
                raise ValueError("unverified coordinate witness")
        return _projection(coefficients, y).upper

    # Bound negative total to establish a strictly positive denominator.
    if upper_limit((-1,) * len(x), tuple(-_exact(c) for c in total_lower)) >= 0:
        raise ValueError("total light may vanish")
    if (upper_limit(tuple(span.lower - v for v in x), below) > 0
            or upper_limit(tuple(v - span.upper for v in x), above) > 0):
        raise ValueError("proposed bounds not certified")
    return span
