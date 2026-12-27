"""D-448 conditional first moments in a common affine plane.

Pure interval arithmetic for an already identified ordered pair. Nothing here
validates the light bounds, the frame, or the completeness of alternatives.
"""

from collections.abc import Iterable
from fractions import Fraction
from typing import NamedTuple


class Pixel(NamedTuple):
    x: Fraction
    y: Fraction
    low: Fraction
    high: Fraction


class Interval(NamedTuple):
    lower: Fraction
    upper: Fraction


Point = tuple[Fraction, Fraction]
Support = tuple[Pixel, ...]
Alternative = tuple[Support, Support] | None


def _exact(value: Fraction) -> Fraction:
    if type(value) not in (int, Fraction):
        raise TypeError("use integers or exact fractions")
    return Fraction(value)


def _axis(pixels: Support, axis: int) -> Interval:
    # Every allowed total is positive. For a minimum, push up weights
    # below the optimal centre, and down those above it. Reverse for max.
    total = sum((p.low for p in pixels), Fraction())
    if total <= 0:
        raise ValueError("the total light must be bounded away from zero")
    moment = sum((p[axis] * p.low for p in pixels), Fraction())
    ordered = sorted(pixels, key=lambda p: p[axis])

    def sweep(order: Iterable[Pixel], minimize: bool) -> Fraction:
        mass, numerator = total, moment
        best = numerator / mass
        for p in order:
            change = p.high - p.low
            mass += change
            numerator += change * p[axis]
            best = (min if minimize else max)(best, numerator / mass)
        return best

    return Interval(sweep(ordered, True), sweep(reversed(ordered), False))


def centroid_box(support: Support) -> tuple[Interval, Interval]:
    """Exact coordinate extrema for one support and rectangular weight bounds."""
    pixels = tuple(Pixel(*map(_exact, row)) for row in support)
    if len({(p.x, p.y) for p in pixels}) != len(pixels):
        raise ValueError("duplicate pixel in a component")
    if any(p.low > p.high for p in pixels):
        raise ValueError("reversed light interval")
    return _axis(pixels, 0), _axis(pixels, 1)


def pair_error_squared(
    measured: Point, alternatives: Iterable[Alternative], *, frame_half_width: Point
) -> Interval:
    """Enclose squared error of measured left-minus-right displacement.

    Alternatives must cover all feasible supports for the same components.
    Pass None for any unresolved correspondence, including a split or merge.
    Supply joint bounds on differential registration per axis, in the same
    angular units. No thresholding, catalogue matching or membership output.
    """
    dx, dy = map(_exact, measured)
    wx, wy = map(_exact, frame_half_width)
    if min(wx, wy) < 0:
        raise ValueError("negative differential registration allowance")
    bounds = []
    for alternative in alternatives:
        if alternative is None:
            raise ValueError("component correspondence unresolved")
        left, right = alternative
        a, b = centroid_box(left), centroid_box(right)
        near, far = Fraction(), Fraction()
        for d, w, u, v in zip((dx, dy), (wx, wy), a, b, strict=True):
            lo = d - u.upper + v.lower - w
            hi = d - u.lower + v.upper + w
            near += max(Fraction(), lo, -hi) ** 2
            far += max(abs(lo), abs(hi)) ** 2
        bounds.append(Interval(near, far))
    if not bounds:
        raise ValueError("no reference alternatives")
    return Interval(min(i.lower for i in bounds), max(i.upper for i in bounds))
