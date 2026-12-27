"""D-447 conditional geometry only. No catalogue, defaults or matching policy."""

from fractions import Fraction
from typing import NamedTuple


class SeparationRange(NamedTuple):
    """Feasible true distances. An absent upper endpoint means unbounded."""

    lower: Fraction
    upper: Fraction | None


def separation_range(
    measured: Fraction, *, differential_slope: Fraction, additive_limit: Fraction
) -> SeparationRange:
    """Invert ||observed vector - true vector|| <= slope * true length + limit.

    Use nonnegative exact rationals in one tangent plane, with a dimensionless
    slope and common units for distance and limit. Both limits must bound the
    actual pair. This cannot validate the bounds or identify the components.
    """
    for value in (measured, differential_slope, additive_limit):
        if type(value) not in (int, Fraction):
            raise TypeError("supply explicit integers or fractions for all inputs")
        if value < 0:
            raise ValueError("distances and bounds must be nonnegative")
    q, slope, limit = map(Fraction, (measured, differential_slope, additive_limit))
    lower = max(Fraction(0), (q - limit) / (1 + slope))
    upper = (q + limit) / (1 - slope) if slope < 1 else None
    return SeparationRange(lower, upper)
