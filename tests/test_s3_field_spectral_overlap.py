"""Analytic fixtures only. No galaxy data and no field acceptance threshold."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product

import pytest

from lenser.spectral_overlap import Factor, Line, minimum_ratio


def component(lo, hi, low_motion=1, high_motion=1):
    return (Line(Factor(lo, hi), Factor(low_motion, high_motion)),)


def test_ratio_against_discrete_set_distance():
    # For integer interval endpoints the closest pair is attained on this lattice.
    grid = list(combinations_with_replacement(range(1, 7), 2))
    for (a, b), (c, d) in product(grid, repeat=2):
        expected = min(F(max(x, y), min(x, y))
                       for x in range(a, b + 1) for y in range(c, d + 1))
        pair = component(a, b), component(c, d)
        assert minimum_ratio([pair], complete=True) == expected
        assert minimum_ratio([pair[::-1]], complete=True) == expected


def test_offsets_and_multiple_lines_by_forward_feasibility():
    # Cross-check X with predicted local bounds X*[m,M] against each observation.
    a = component(2, 3, 1, 2) + component(3, 4, 2, 3)
    b = component(5, 6, 1, 2)
    # All possible endpoint denominators in these fixtures divide six.
    def lattice(lines):
        for i in range(1, 37):
            x = F(i, 6)
            if all(x * m.low <= y.high and x * m.high >= y.low for y, m in lines):
                yield x
    expected = min(max(x, y) / min(x, y) for x, y in product(lattice(a), lattice(b)))
    assert expected > 1
    assert minimum_ratio([(a, b)], complete=True) == expected
    assert minimum_ratio([(a[::-1], b)], complete=True) == expected
    assert minimum_ratio([(a, component(4, 6, 1, 2))], complete=True) == 1


def test_alternatives_are_joint_and_common_scale_cancels():
    for scale in (1, F(7, 5), F(1, 10**40)):
        a, b, c = (component(scale*i, scale*i) for i in (1, 2, 3))
        options = [(a, b), (b, c)]
        # Marginalizing line identities independently would incorrectly admit b,b.
        assert minimum_ratio(iter(options), complete=True) == F(3, 2)
        assert minimum_ratio(options[::-1] + [(b, b)], complete=True) == 1
    eps = F(1, 10**40)
    assert minimum_ratio([(component(1, 1), component(1 + eps, 2))], complete=True) == 1 + eps


def test_missing_or_inconsistent_evidence_never_implies_exclusion():
    a, b = component(1, 1), component(2, 2)
    assert minimum_ratio([(a, b)], complete=False) is None
    assert minimum_ratio([], complete=True) is None
    for unresolved in (None, ((), b), (a + b, b)):
        assert minimum_ratio([(a, b), unresolved], complete=True) is None
        assert minimum_ratio([unresolved, (a, b)], complete=True) is None


@pytest.mark.parametrize("line,error", [
    (component(0, 2), ValueError), (component(2, 1), ValueError),
    (component(1, 2, -1, 1), ValueError), (component(1, 2, 2, 1), ValueError),
    (component(1.0, 2), TypeError), (component(True, 2), TypeError),
])
def test_invalid_inputs(line, error):
    with pytest.raises(error):
        minimum_ratio([(line, component(1, 2))], complete=True)


def test_relaxing_motion_or_assignment_cannot_create_an_exclusion():
    pair = component(1, 1), component(3, 4)
    wide = component(1, 1, F(1, 2), 1), pair[1]
    wider = component(1, 1, F(1, 3), 1), pair[1]
    gaps = [minimum_ratio([p], complete=True) for p in (pair, wide, wider)]
    assert gaps[0] > gaps[1] > gaps[2] == 1
    assert minimum_ratio([pair, wide, wider], complete=True) == 1
