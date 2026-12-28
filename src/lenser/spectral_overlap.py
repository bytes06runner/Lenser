"""D-455. Algebra for a conditional shared-redshift check, never a source selector.

Factors are positive and multiplicative. Bounds must be externally justified
and simultaneous across components, lines, alternative assignments and masks.
The calculation checks no real spectra and knows no catalogue identities.
"""

from collections.abc import Iterable
from fractions import Fraction
from typing import NamedTuple


class Factor(NamedTuple):
    low: Fraction
    high: Fraction


class Line(NamedTuple):
    # Observed/rest wavelength interval and allowed local-to-systemic ratio.
    observed_over_rest: Factor
    local_over_systemic: Factor


Component = tuple[Line, ...]
# A joint assignment gives the lines for each visible component.
# None retains any unresolved alternative (e.g. a missing counterpart).
Assignment = tuple[Component, Component] | None


def _positive(value: Fraction) -> Fraction:
    if type(value) not in (int, Fraction):
        raise TypeError("use exact factors")
    if value <= 0:
        raise ValueError("nonpositive factor")
    return Fraction(value)


def _bounds(interval: Factor) -> Factor:
    lo, hi = map(_positive, interval)
    if lo > hi:
        raise ValueError("reversed interval")
    return Factor(lo, hi)


def _component(lines: Component) -> Factor | None:
    """Intersect the allowed systemic factors of all lines in one component."""
    lower, upper = [], []
    for line in lines:
        obs = _bounds(line.observed_over_rest)
        local = _bounds(line.local_over_systemic)
        lower.append(obs.low / local.high)
        upper.append(obs.high / local.low)
    if not lower or max(lower) > min(upper):
        # A broken component model cannot be used as evidence for two galaxies.
        return None
    return Factor(max(lower), min(upper))


def minimum_ratio(alternatives: Iterable[Assignment], *, complete: bool) -> Fraction | None:
    """Smallest larger/smaller systemic factor ratio across joint assignments.

    One means the relaxed intervals admit a common value. A larger ratio only
    excludes the specified common-factor model. Missing evidence returns None.
    The caller must establish completeness, not infer it from the answer.
    """
    if complete is not True:
        return None
    best = None
    for assignment in alternatives:
        if assignment is None:
            return None
        a, b = assignment
        left, right = _component(a), _component(b)
        if left is None or right is None:
            return None
        gap = max(Fraction(1), left.low / right.high, right.low / left.high)
        best = gap if best is None else min(best, gap)
    return best
