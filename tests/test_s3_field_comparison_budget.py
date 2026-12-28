"""D-456. Exhaustive small designs and finite-support scores, no source images."""
from fractions import Fraction as F
from itertools import product
from math import exp, fsum

import pytest

from scripts import s3_field_comparison_budget as B


@pytest.mark.parametrize("q", [0.1, 0.35, 0.8])
def test_smallest_total_by_enumeration(q):
    start = B.Budget(2, 3, 2)
    h, alpha = 0.8, 0.15
    n, previous = B.allocate(start, h, q, alpha)

    def best(total):
        return min(2*exp(-2*g*h*h) + 6*exp(-e*h*h/2) + 3*(q**m+(1-q)**m)
                   for g in range(start.geometry, total)
                   for e in range(start.evaluation, total)
                   if (m := total-g-e) >= start.calibration)

    assert previous == pytest.approx(best(sum(n)-1))
    assert fsum(B.terms(n, h, q)) == pytest.approx(best(sum(n)))
    assert previous > alpha >= fsum(B.terms(n, h, q))


def test_shortest_bracket_against_all_binary_samples():
    for m, q, allowed in product(range(2, 9), (F(1, 5), F(1, 2), F(3, 4)),
                                 (F(1, 50), F(1, 4), F(2, 3))):
        probs = [F(0)] * (m+1)
        for sample in product((0, 1), repeat=m):
            k = sum(sample)
            probs[k] += q**k * (1-q)**(m-k)
        valid = [(s-r, err, r, s) for r in range(1, m) for s in range(r+1, m+1)
                 if (err := sum(probs[:r]+probs[s:])) <= allowed]
        actual = B.bracket(m, q, allowed)
        if valid:
            _, err, r, s = min(valid)
            assert actual == (r, s, err)
        else:
            assert actual is None


def test_discrete_scores_with_ties_bracket_the_population_quantile():
    # Each entry has equal weight. Quantile uses left inverse of the CDF.
    m = 5
    for scores, q in product(((0, 0, 0), (0, 0, 1), (0, 1, 2)), (F(1, 3), F(1, 2))):
        r, s, error = B.bracket(m, q, F(1, 2))
        quantile = min(x for x in scores if sum(v > x for v in scores) <= q*len(scores))
        missed = 0
        for draws in product(scores, repeat=m):
            ordered = sorted(draws, reverse=True)
            missed += not ordered[s-1] <= quantile <= ordered[r-1]
        assert F(missed, len(scores)**m) <= error


def test_paired_bounds_for_all_valid_thresholds_and_locations():
    for score_a, score_b, hit_a, hit_b in product(range(5), range(5), (False, True), (False, True)):
        def hit(score, loc, cut):
            return loc and score > cut
        a = tuple(hit(score_a, hit_a, cut) for cut in (3, 1))
        b = tuple(hit(score_b, hit_b, cut) for cut in (2, 0))
        low, high = B.envelope(a, b)
        for ca, cb in product(range(1, 4), range(0, 3)):
            assert low <= hit(score_a, hit_a, ca)-hit(score_b, hit_b, cb) <= high
    for invalid in ((True, False), (None, False), (False,), (0, 1)):
        with pytest.raises(ValueError):
            B.envelope(invalid, (False, True))


def test_invalid_plans():
    for m, q, allowance in [(1, 0.1, 0.2), (7, 0, 0.2), (7, 0.3, 1)]:
        with pytest.raises(ValueError):
            B.bracket(m, q, allowance)
        with pytest.raises(ValueError):
            B.allocate(B.Budget(2, 5, m), 0.1, q, allowance)
