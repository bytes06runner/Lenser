"""Prospective algebra fixtures. No simulations or historical detector data."""
from math import comb, exp
from itertools import product

import pytest

from scripts import s3_field_comparison_power as P


@pytest.mark.parametrize("m,r,s", [(8, 1, 8), (19, 2, 12), (71, 5, 30)])
def test_tail_orientation_by_binomial_sums(m, r, s):
    q, risk = 0.25, 0.01
    a, b = P.tail_penalties(m, r, s, q, risk)
    for p, ks in [(q-a, range(r, m+1)), (q+b, range(s))]:
        direct = sum(comb(m, k) * p**k * (1-p)**(m-k) for k in ks)
        assert direct == pytest.approx(risk, abs=1e-12)


def test_sufficient_gain_inverts_lower_tail_and_can_be_unattainable():
    for span, n, risk in product((1, 2), (30, 300), (0.05, 0.01)):
        need = P.required_gain(0.2, 0.3, n, risk, span)
        assert need > 0.5
        assert exp(-2*n*(need-0.5)**2/span**2) == pytest.approx(risk)
    assert P.required_gain(0.6, 0.5, 30, 0.1) > 1


def test_smooth_support_gap_can_hide_all_localized_mass():
    # Smooth scores are uniform inside either [0,1] or [2,3].
    def survival(x, q):
        return (1-q)*min(1, max(0, 1-x)) + q*min(1, max(0, 3-x))
    for q in (0.01, 0.1, 0.5):
        low, high, localized_score = 1.25, 1.75, 1.5
        assert survival(low, q) == survival(high, q) == q
        assert int(localized_score > low)-int(localized_score > high) == 1


def test_budget_recombination_and_same_cost():
    cfg = dict(alpha=0.05, half_width=0.1, paired_localization_gain=0.15)
    q = 0.1
    n, _ = P.plan.allocate(P.plan.Budget(1, 1, 2), cfg["half_width"], q, cfg["alpha"])
    g, native, base, rows = P.sensitivity(cfg, q, n)
    # Recover the allocated budgets from the actual reported cutoffs.
    per = exp(-n.evaluation*(base-0.1)**2/2)
    assert exp(-2*n.geometry*(g-0.6)**2) == pytest.approx(per)
    assert exp(-n.evaluation*(native-0.15)**2/2) == pytest.approx(per)
    for m, r, s, a, b, alt in rows:
        assert exp(-(n.evaluation+m-n.calibration)*(alt-0.1)**2/2) == pytest.approx(per)
        def mass(x, ks):
            return sum(comb(m, k)*x**k*(1-x)**(m-k) for k in ks)
        missed = mass(q, range(r))+mass(q, range(s, m+1))
        candidate = mass(q-a, range(r, m+1))
        rival = mass(q+b, range(s))
        assert 3*missed+candidate+2*rival+4*per <= cfg["alpha"]


def test_invalid_planning_inputs():
    for args in [(5, 3, 2, 0.5, 0.1), (5, 1, 6, 0.5, 0.1), (5, 1, 2, 0.5, 0)]:
        with pytest.raises(ValueError):
            P.tail_penalties(*args)
    for args in [(1, -1, 3, 0.1), (0, 0, 0, 0.1), (1, 0, 3, 0)]:
        with pytest.raises(ValueError):
            P.required_gain(*args)
