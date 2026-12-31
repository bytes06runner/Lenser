"""Prospective decision algebra on counts only. No screen, model or data access."""
from fractions import Fraction

from scipy.stats import beta


def bounds(count, n, risk):
    if type(n) is not int or type(count) is not int or not 0 <= count <= n or n < 1 or not 0 < risk < .5:
        raise ValueError("binomial domain")
    lower = float(beta.ppf(risk, count, n-count+1)) if count else 0.
    upper = float(beta.isf(risk, count+1, n-count)) if count<n else 1.
    if not 0 <= lower < upper <= 1:
        raise ValueError("binomial bounds")
    return lower, upper


def paired_bound(win_only, lose_only, n, decision, *, lift=False):
    """Both one-sided tails use the full number of independent groups."""
    if win_only+lose_only > n:
        raise ValueError("invalid discordances")
    eps = float(decision["tail"])
    limit = bounds(win_only,n,eps)[0]-bounds(lose_only,n,eps)[1]
    gain = Fraction(win_only-lose_only,n)
    passes = (limit > -float(decision["max_lift_loss"]) if lift else
              limit>0 and gain>=Fraction(decision["min_observed_gain"]))
    return dict(lower=limit, net=win_only-lose_only, passes=passes)


def calibration_maxima(values, design):
    from math import isfinite
    if len(values)!=design["c"] or not all(isfinite(x) for x in values):
        raise ValueError("incomplete or nonfinite")
    ordered = sorted(values,reverse=True)
    return tuple(max(0.,ordered[design[k]-1]) for k in ("strict","loose"))
