"""D-458. Deterministic algebra only. No field data or detector results."""
from fractions import Fraction as F
from itertools import product
from math import exp, log

import pytest

from lenser import localization_pilot as P


MISS = P.Hit(False, False)
SWITCH = P.Hit(False, True)
BOTH = P.Hit(True, True)


def test_strict_thresholds_ties_and_wrong_location():
    assert P.hit(1, True, 1, 2) == MISS
    assert P.hit(2, True, 1, 2) == SWITCH
    assert P.hit(2, True, 2, 2) == MISS
    assert P.hit(3, False, 1, 2) == MISS
    assert P.hit(3, True, 1, 2) == BOTH
    for args in [(float("nan"), True, 0, 1), (1, None, 0, 1), (1, True, 1, 0)]:
        with pytest.raises(ValueError):
            P.hit(*args)


def test_interval_width_is_exact_even_with_simultaneous_switches():
    for a, b in product((MISS, SWITCH, BOTH), repeat=2):
        x, y, d = P.group([(a, b)])
        assert d+x+y == a.loose-b.strict
        for u, v in product(a, b):
            assert d <= u-v <= d+x+y
    assert P.group([(SWITCH, SWITCH)]) == (1, 1, -1)


def test_groups_have_equal_weight_irrespective_of_repeat_count():
    g1 = P.group([(SWITCH, MISS), (BOTH, MISS)])
    g2 = P.group([(MISS, BOTH)]*13)
    assert g1 == (F(1, 2), 0, F(1, 2))
    assert g2 == (0, 0, -1)
    args = dict(rivals=2, switch_risk=0.01, adverse_risk=0.02)
    result = P.diagnostics([g1, g2], **args)
    assert result.switch_sum == pytest.approx(2*P.upper(F(1, 8), 2, 0.005))
    assert result.adverse_lower == pytest.approx(1-2*P.upper(F(5, 8), 2, 0.01))
    assert result == P.diagnostics([P.group([(MISS, BOTH)]), g1], **args)


def test_fractional_mean_coverage_against_exhaustive_three_point_laws():
    # Observations can be group averages. Enumerate the exact sampling law.
    from functools import lru_cache
    bound = lru_cache(None)(P.upper)
    values = (F(0), F(1, 2), F(1))
    for n, probs in product(range(1, 8), [(1, 1, 2), (3, 0, 1), (0, 2, 2), (2, 1, 1)]):
        mean = sum(x*p for x, p in zip(values, probs))/sum(probs)
        law = {F(0): F(1)}
        for _ in range(n):
            new = {}
            for t, p in law.items():
                for x, w in zip(values, probs):
                    new[t+x] = new.get(t+x, 0)+p*w/sum(probs)
            law = new
        for risk in (0.05, 0.25):
            missed = sum(p for t, p in law.items() if bound(t/n, n, risk) < mean)
            assert missed <= risk


def test_binary_entropy_inversion_endpoints_and_interior():
    for n, risk in product((1, 30, 300), (0.05, 0.01)):
        assert P.upper(1, n, risk) == 1
        assert P.upper(0, n, risk) == pytest.approx(1-risk**(1/n))
        # At x = 1/2, kl = -log(4p(1-p))/2.
        assert P.upper(0.5, n, risk) == pytest.approx((1+(1-risk**(2/n))**0.5)/2)


@pytest.mark.parametrize("entropy", [True, False])
def test_marginal_and_paired_order_can_reverse(entropy):
    def compare(a, b):
        return [P.switch_bound(a, b, 100, 0.05, 2, paired=paired, relative_entropy=entropy)
                for paired in (True, False)]
    joint, separate = compare(0, 0)
    assert joint < separate
    joint, separate = compare(1, 0)
    assert separate < joint


def test_log_risk_is_vacuous_below_cutoff_and_finite_for_extreme_cases():
    for x in (-1, 0, 0.2):
        assert P.log_evaluation_failure_bound(x, 0.2, 20) == 0
    assert exp(P.log_evaluation_failure_bound(0.8, 0.2, 20)) == pytest.approx(exp(-3.6))
    assert P.log_evaluation_failure_bound(1, 0, 10000) == -5000


def test_invalid_pilots_fail_closed():
    for pairs in ([], [(P.Hit(True, False), MISS)], [(None, BOTH)]):
        with pytest.raises(ValueError):
            P.group(pairs)
    for rows in ([], [P.Group(1, 1, 0)], [P.Group(0, 0, -2)]):
        with pytest.raises(ValueError):
            P.diagnostics(rows, 2, switch_risk=0.05, adverse_risk=0.05)
    for args in [(0, 0, 0.1), (2, 1, 0.1), (0, 1, 0)]:
        with pytest.raises(ValueError):
            P.upper(*args)
    with pytest.raises(ValueError):
        P.diagnostics([P.group([(MISS, BOTH)])], 2, switch_risk=0.7, adverse_risk=0.5)


@pytest.mark.parametrize("x,n,risk", [
    (F(0), 10**10, F(999999999, 10**9)),
    (F(1, 2), 10**18, F(999999999, 10**9)),
    (F(1, 3), 1000, F(1, 10**40)),
    (F(99999, 100000), 1000000, F(1, 1000)),
    (F(1), 1, F(1, 2)),
])
def test_inversion_is_outward_against_high_precision(x, n, risk):
    from decimal import Decimal, localcontext
    u = P.upper(x, n, risk)
    assert x <= u <= 1
    if x == 1:
        assert u == 1
        return
    assert u < 1
    with localcontext() as ctx:
        ctx.prec = 100
        a = Decimal(x.numerator)/Decimal(x.denominator)
        b = Decimal.from_float(u)
        kl = (a*(a/b).ln() if a else 0) + (1-a)*((1-a)/(1-b)).ln()
        target = (Decimal(risk.denominator)/Decimal(risk.numerator)).ln()
        assert n*kl >= target
        # Also require a tight endpoint on these resolvable fixtures.
        from math import nextafter
        below = Decimal.from_float(nextafter(u, 0))
        if below > a:
            prior = (a*(a/below).ln() if a else 0) + (1-a)*((1-a)/(1-below)).ln()
            assert n*prior < target
