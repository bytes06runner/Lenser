"""Conditional bounds for light in a single common aperture (D-467).

No observational inputs or template fits. Callers must supply simultaneous
outer bounds for a foreground and a host, on the same spatial support.
"""

from fractions import Fraction

from .centroid_reference import Interval


def _checked(bounds: Interval) -> Interval:
    lo, hi = bounds
    if any(type(x) not in (int, Fraction) for x in (lo, hi)):
        raise TypeError("supply integers or exact fractions")
    if hi < lo:
        raise ValueError("reversed bounds")
    return Interval(Fraction(lo), Fraction(hi))


def continuum_share(*, observed: Interval, foreground: Interval, host: Interval) -> Interval:
    """Bound the foreground continuum fraction from one spectral contrast.

    Each contrast is a ratio of the same two linear measurements L/C.
    Contributions to C are nonnegative with positive total. Templates
    bound contrasts for positive C. At zero C require zero L or handle
    the extra signal separately before this calculation. Signed L is allowed.
    Raise on an inconsistent mixture, never return a best-fitting split.
    """
    t, f, h = map(_checked, (observed, foreground, host))
    lo, hi = Fraction(0), Fraction(1)
    # At fraction x, the mixture interval must intersect t. Both
    # inequalities have the form slope * x <= rhs, in either ordering.
    for slope, rhs in (
        (f.lower - h.lower, t.upper - h.lower),
        (h.upper - f.upper, h.upper - t.lower),
    ):
        if slope > 0:
            hi = min(hi, rhs / slope)
        elif slope < 0:
            lo = max(lo, rhs / slope)
        elif rhs < 0:
            raise ValueError("inconsistent mixture")
    if hi < lo:
        raise ValueError("inconsistent mixture")
    return Interval(lo, hi)


def band_share(*, share: Interval, foreground_rate: Interval, host_rate: Interval) -> Interval:
    """Convert a continuum share to a band share on matched support only.

    Rates are bounds on band electrons per second per unit continuum.
    This cannot turn a slit integral into a pixel map.
    """
    x, f, h = map(_checked, (share, foreground_rate, host_rate))
    if x.lower < 0 or x.upper > 1:
        raise ValueError("invalid continuum fraction")
    if min(f.lower, h.lower) <= 0:
        raise ValueError("both conversion factors must be strictly positive")

    def convert(s, a, b):
        return s * a / (s * a + (1 - s) * b)

    # Increasing in share and foreground rate, decreasing in host rate.
    return Interval(convert(x.lower, f.lower, h.upper), convert(x.upper, f.upper, h.lower))
