"""D-458 analytic pilot design. No catalogue, model, score-file or split access.

Every instance of Group represents one independently sampled physical group.
Construct it from all prespecified, aligned injections including failures.
The caller must justify grouping, freezing, sample size and error allocations.
"""

from decimal import Decimal, localcontext
from fractions import Fraction
from math import isfinite, log, nextafter, sqrt
from typing import NamedTuple


class Hit(NamedTuple):
    strict: bool
    loose: bool


class Group(NamedTuple):
    candidate_switch: Fraction
    rival_switch: Fraction
    adverse: Fraction


class Bounds(NamedTuple):
    switch_sum: float
    adverse_lower: float


def hit(score, correct, low, high):
    """For a fixed location. Mark a failed injection explicitly as Hit(False, False)."""
    if type(correct) is not bool or low > high or not all(
        isfinite(x) for x in (score, low, high)
    ):
        raise ValueError("need finite ordered cuts and a boolean location hit")
    return Hit(correct and bool(score > high), correct and bool(score > low))


def group(pairs):
    """Collapse matched repeats to one contribution with equal draw weights."""
    a = b = d = n = 0
    for candidate, rival in pairs:
        for value in (candidate, rival):
            if (not isinstance(value, Hit) or any(type(x) is not bool for x in value)
                    or value.strict > value.loose):
                raise ValueError("require fixed, nested location hits")
        a += candidate.loose - candidate.strict
        b += rival.loose - rival.strict
        d += candidate.strict - rival.loose
        n += 1
    if not n:
        raise ValueError("missing group")
    return Group(Fraction(a, n), Fraction(b, n), Fraction(d, n))


def _risk(risk):
    if not 0 < risk < 1:
        raise ValueError("require a prespecified error allocation")


def _log_lower(x):
    """Lower bound log of a positive rational using correctly rounded logs."""
    # log(1) is exactly zero. Its decimal neighbours can have huge exponents.
    a = 0 if x.numerator == 1 else Decimal(x.numerator).ln().next_minus()
    b = 0 if x.denominator == 1 else Decimal(x.denominator).ln().next_plus()
    return Fraction(a) - Fraction(b)


def upper(mean, n, risk):
    """One-sided bounded-mean upper limit by binary relative entropy inversion.

    For independent [0,1] group contributions, not necessarily Bernoulli.
    Move the outer endpoint only with a lower certificate on n*kl + log(risk).
    Indeterminate comparisons can only widen the upper limit.
    """
    _risk(risk)
    if type(n) is not int or n <= 0 or not 0 <= mean <= 1:
        raise ValueError("invalid normalized mean or sample size")
    x = Fraction(mean)
    left, right = float(x), 1.0
    with localcontext() as context:
        context.prec = 50
        log_risk = _log_lower(Fraction(risk))
        while True:
            mid = (left + right) / 2
            if mid == left or mid == right:
                return right
            p = Fraction(mid)
            low = x * _log_lower(x/p) if x else 0
            low += (1-x) * _log_lower((1-x)/(1-p))
            if p > x and n*low + log_risk >= 0:
                right = mid
            else:
                left = mid


def switch_bound(a, b, n, family_risk, rivals, *, paired, relative_entropy):
    """Compare *preselected* methods for bounding the expected sum of switches.

    The candidate is shared across rivals on the same physical groups.
    Do not minimize over these procedures using realized outcomes.
    """
    _risk(family_risk)
    if (type(n) is not int or n < 1 or type(rivals) is not int or rivals < 1
            or not 0 <= a <= 1 or not 0 <= b <= 1
            or type(paired) is not bool or type(relative_entropy) is not bool):
        raise ValueError("invalid pilot design")
    risk = Fraction(family_risk) / (rivals if paired else rivals+1)

    def bound(x):
        if relative_entropy:
            return upper(x, n, risk)
        return min(1.0, float(x) + sqrt(-log(risk)/(2*n)))

    if paired:
        return 2*bound((Fraction(a)+Fraction(b))/2)
    total = Fraction(bound(a)) + Fraction(bound(b))
    return nextafter(float(total), 2.0) if float(total) < total else float(total)


def diagnostics(groups, rivals, *, switch_risk, adverse_risk):
    """Paired entropy bounds for one rival within a fixed family.

    Error allocations apply across all rivals, separately for each endpoint.
    """
    _risk(switch_risk)
    _risk(adverse_risk)
    if Fraction(switch_risk) + Fraction(adverse_risk) >= 1:
        raise ValueError("combined pilot risk must be below one")
    rows = tuple(groups)
    n = len(rows)
    if not rows or any(not isinstance(row, Group) or
                       not 0 <= row.candidate_switch <= 1 or
                       not 0 <= row.rival_switch <= 1 or
                       not -1 <= row.adverse <= 1-row.candidate_switch-row.rival_switch
                       for row in rows):
        raise ValueError("missing or inconsistent physical groups")
    a, b, d = (sum(map(Fraction, values))/n for values in zip(*rows))
    cost = switch_bound(a, b, n, switch_risk, rivals, paired=True, relative_entropy=True)
    lower = 1-2*Fraction(upper((1-d)/2, n, Fraction(adverse_risk)/rivals))
    result = nextafter(float(lower), -1.0) if float(lower) > lower else float(lower)
    return Bounds(cost, result)


def log_evaluation_failure_bound(lower, cutoff, n):
    """Log upper risk for missing a fixed adverse-endpoint cutoff on fresh groups.

    Valid only when the population mean is at least lower. Account separately
    for pilot miscoverage and every other event required for a claim.
    """
    if (type(n) is not int or n <= 0 or not -1 <= lower <= 1
            or not 0 <= cutoff <= 1):
        raise ValueError("invalid evaluation inputs")
    if lower <= cutoff:
        return 0.0
    return -n*(lower-cutoff)**2/2
