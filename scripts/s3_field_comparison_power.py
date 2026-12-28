"""D-457 conditional pass probabilities. Pinned design inputs only, no outcomes."""
from math import fsum, log, sqrt
from pathlib import Path
import sys

from scipy.stats import beta

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_comparison_budget as plan


def tail_penalties(m, r, s, q, error):
    """Smooth probability lost above c for candidate and gained below c for rival.

    Requires continuous smooth scores. One adverse tail per thresholded method.
    """
    if (any(type(k) is not int for k in (m, r, s)) or not 1 <= r < s <= m
            or not 0 < q < 1 or not 0 < error < 1):
        raise ValueError("invalid rank or probability")
    lower = beta.ppf(error, r, m-r+1)
    upper = beta.isf(error, s, m-s+1)
    if not 0 <= lower <= q <= upper <= 1:
        raise ValueError("bounds do not cover alarm target")
    return q-lower, upper-q


def required_gain(cut, penalty, n, failure, span=2):
    """Sufficient mean for a bounded sample average to clear cut after penalty."""
    if (type(n) is not int or n < 1 or not 0 < failure < 1 or span not in (1, 2)
            or not 0 <= penalty <= span or not 0 <= cut <= 1):
        raise ValueError("invalid conditional pass design")
    # Do not truncate at one. Values above the range reveal vacuous guarantees.
    return cut + penalty + span * sqrt(log(1/failure)/(2*n))


def sensitivity(cfg, q, n):
    h = cfg["half_width"]
    # Illustrate pass probability equal in value to the archived confidence
    # level. Confidence and pass events have distinct error accounting.
    risk = cfg["alpha"]
    rank_risk = (risk-fsum(plan.terms(n, h, q)[:2]))/len(plan.METHODS)
    # Reuse the full D-456 bracket allowance to keep outcome budgets fixed.
    remaining = risk-len(plan.METHODS)*rank_risk
    per_tail = remaining / (2*len(plan.METHODS))
    per_outcome = remaining / (2*(1+len(plan.PAIRED)))
    g = required_gain(0.5+h, 0, n.geometry, per_outcome, span=1)
    native = required_gain(max(h, cfg["paired_localization_gain"]), 0,
                           n.evaluation, per_outcome)
    external = required_gain(h, 0, n.evaluation, per_outcome)
    rows = []
    for m in (n.calibration, 2*n.calibration, 4*n.calibration):
        r, s, err = plan.bracket(m, q, rank_risk)
        if err > rank_risk:
            raise ValueError("rank allocation exceeded")
        a, b = tail_penalties(m, r, s, q, per_tail)
        # Same extra cost assigned to evaluation instead. Retain the original
        # calibration budget, confidence deduction and outcome error split.
        alt = required_gain(h, 0, n.evaluation+m-n.calibration, per_outcome)
        rows.append((m, r, s, a, b, alt))
    return g, native, external, rows


def report():
    cfg, q, _, n, *_ = plan.scenario()
    g, native, external, rows = sensitivity(cfg, q, n)
    print("# D-457 · Can more smooth controls protect genuine hits?\n")
    print("[Assumptions](../research/P6_comparison_power.md) · "
          "[Audit](../audits/P6_comparison_power_review.md) · "
          "[Generator](../../scripts/s3_field_comparison_power.py)\n")
    print(f"Illustrative joint pass probability at least {1-cfg['alpha']:.0%} for "
          f"the core only, conditional on the specified population effects and assumptions. "
          f"Geometry groups {n.geometry}, paired evaluation groups {n.evaluation}, "
          f"smooth alarm cap {q:.0%}. No measured gains.\n")
    print(f"Sufficient geometry win probability {g:.4%}. "
          f"Sufficient Native paired nearest gain {100*native:.4f} percentage points. "
          f"Each rival needs an ideal gain of {100*external:.4f} points plus "
          "the adverse calibration penalty and any increase in the empirical cutoff.\n")
    print("Smooth groups | Strict rank | Loose rank | Candidate cost coefficient (pp) | "
          "Rival cost coefficient (pp) | Local unit slopes (pp) | Same extra groups to evaluation (pp)")
    print("---:|---:|---:|---:|---:|---:|---:")
    base_cost = sum(rows[0][3:5])
    for m, r, s, a, b, alt in rows:
        print(m, r, s, f"{100*a:.4f}", f"{100*b:.4f}", f"{100*(external+a+b):.4f}",
              f"{100*(alt+base_cost):.4f}", sep=" | ")
    print("\nMultiply each cost coefficient by its own justified upper slope. "
          "The last two columns illustrate sufficient ideal gains for local unit slopes at the positivity cutoff only. "
          "No slope has been validated. Values are rounded for display. "
          "The counts exclude training, model selection and the remaining gates. "
          "No design was adopted.")


if __name__ == "__main__":
    report()
