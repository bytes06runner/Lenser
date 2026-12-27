"""D-450. Exact coordinate identifiability for a fixed linear measurement.

Diagnostic for a finite nonnegative scene cone. No physical priors, noise,
instrument defaults, component assignment or applied centroid tolerance.
"""

from fractions import Fraction
from typing import NamedTuple

from lenser.centroid_reference import _exact


Vector = tuple[Fraction, ...]


class CoordinateCheck(NamedTuple):
    constant: Fraction | None = None
    total_weights: Vector | None = None
    moment_weights: Vector | None = None
    collision: tuple[Vector, Vector] | None = None


def _dot(a, b):
    return sum((x*y for x, y in zip(a, b, strict=True)), Fraction())


def _subtract(row, coeff, other):
    return tuple(x - coeff*y for x, y in zip(row, other, strict=True))


def _solve(rows, target):
    """Return measurement weights or a null vector changing the target."""
    n = len(rows)
    pivots = {}
    for i, row in enumerate(rows):
        weights = tuple(Fraction(j == i) for j in range(n))
        for k, (basis, combination) in pivots.items():
            weights = _subtract(weights, row[k], combination)
            row = _subtract(row, row[k], basis)
        k = next((j for j, v in enumerate(row) if v), None)
        if k is not None:
            scale = row[k]
            pivots[k] = (tuple(v / scale for v in row),
                         tuple(v / scale for v in weights))
    coeff = (Fraction(),) * n
    for k, (basis, combination) in pivots.items():
        coeff = _subtract(coeff, -target[k], combination)
        target = _subtract(target, target[k], basis)
    free = next((j for j, v in enumerate(target) if v), None)
    if free is None:
        return coeff, None
    direction = [Fraction(j == free) for j in range(len(target))]
    for k, (basis, _) in reversed(pivots.items()):
        direction[k] = -_dot(basis, direction)
    return None, tuple(direction)


def check_coordinate(*, response, total, moment) -> CoordinateCheck:
    """For y=A s, can y alone recover (m.s)/(t.s) for all s>=0, t.s>0?

    Rows include every independent channel and spatial sample being tested.
    Total light coefficients must be nonnegative and nonzero as a vector.
    For a nonconstant coordinate, return exact linear readouts for t and m
    or two nonnegative scenes giving identical y and unequal coordinates.
    A collision need not be feasible under stronger physical constraints.
    """
    t, m = tuple(map(_exact, total)), tuple(map(_exact, moment))
    rows = tuple(tuple(map(_exact, row)) for row in response)
    if not rows or not t or len(t) != len(m) or any(len(row) != len(t) for row in rows):
        raise ValueError("missing or mismatched dimensions")
    if min(t) < 0 or not any(t):
        raise ValueError("need a nonnegative nonzero total response")
    i = next(j for j, value in enumerate(t) if value)
    c = m[i] / t[i]
    if all(x == c*y for x, y in zip(m, t, strict=True)):
        return CoordinateCheck(constant=c)

    tw, dt = _solve(rows, t)
    mw, dm = _solve(rows, m)
    direction = dt if dt is not None else dm
    if direction is None:
        return CoordinateCheck(total_weights=tw, moment_weights=mw)

    # Start strictly positive. If the two ratios coincide, a shared unit
    # increment in any coordinate with nonzero cross term separates them.
    delta_t, delta_m = _dot(t, direction), _dot(m, direction)
    first = tuple(1 + max(-v, Fraction()) for v in direction)
    if delta_m * _dot(t, first) == delta_t * _dot(m, first):
        k = next(j for j in range(len(t)) if delta_m*t[j] != delta_t*m[j])
        first = tuple(v + (j == k) for j, v in enumerate(first))
    second = tuple(v + d for v, d in zip(first, direction, strict=True))
    return CoordinateCheck(collision=(first, second))


def missing_light_shift_bound(*, captured_floor, missing_ceiling, reach) -> Fraction:
    """Worst centroid displacement from omitted nonnegative light.

    Assumes a fixed component and common target weights. Reach bounds the
    distance between the captured and missing centres. All inputs are
    simultaneous bounds. No allowance for contamination or membership change.
    """
    low, high, distance = map(_exact, (captured_floor, missing_ceiling, reach))
    if low <= 0 or high < 0 or distance < 0:
        raise ValueError("need positive captured floor and nonnegative limits")
    return distance * high / (low + high)
