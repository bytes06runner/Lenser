"""D-456. Prospective precision and calibration only. Reads no scores or objects."""
from fractions import Fraction
from math import ceil, comb, exp, fsum, log
from pathlib import Path
import subprocess
import sys
from typing import NamedTuple

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_capacity_report as capacity

# An archived planning input only. Never read detector scores to set a budget.
SCAN_PIN = "e99975fa7e661630bbd2663eb9ab9ea48a2487b1"
SCAN = ROOT / "configs/p6_s3_halo_scan_v1.yaml"
RIVALS = ("segmentation", "grid fit")
METHODS = ("candidate",) + RIVALS
PAIRED = ("Native nearest",) + RIVALS


class Budget(NamedTuple):
    geometry: int
    evaluation: int
    calibration: int


def terms(n, h, q):
    """Union terms for geometry, paired outcomes and full rank brackets."""
    return (2 * exp(-2 * n.geometry * h**2),
            2 * len(PAIRED) * exp(-n.evaluation * h**2 / 2),
            len(METHODS) * ((1-q)**n.calibration + q**n.calibration))


def allocate(start, h, q, alpha):
    """Minimize total within this bound. Return prior total's best risk too."""
    if (not all(0 < x < 1 for x in (h, q, alpha)) or start.calibration < 2
            or any(type(x) is not int or x < 1 for x in start)):
        raise ValueError("invalid planning inputs")
    n, previous = start, None
    while True:
        risk = fsum(terms(n, h, q))
        if risk <= alpha:
            return n, previous
        previous = risk
        # Each exponential has diminishing marginal reduction. Take the current
        # largest remaining reduction. Ties follow Budget field order.
        choices = [n._replace(**{field: value+1}) for field, value in n._asdict().items()]
        n = min(choices, key=lambda v: fsum(terms(v, h, q)))
        if fsum(terms(n, h, q)) >= previous:
            raise ArithmeticError("risk reduction below floating-point precision")


def bracket(m, q, allowance):
    """Shortest descending rank bracket by rank span, with exact binomial tails."""
    if type(m) is not int or m < 2 or not 0 < q < 1 or not 0 < allowance < 1:
        raise ValueError("invalid calibration design")
    p = Fraction(str(q))
    a, b = p.numerator, p.denominator
    weights = [comb(m, k) * a**k * (b-a)**(m-k) for k in range(m+1)]
    # A bracket r<s covers the quantile except tails B<r or B>=s.
    # Keep the largest mass at equal span, then prefer smaller r.
    prefix = [0]
    for w in weights:
        prefix.append(prefix[-1]+w)
    target = (1-Fraction(str(allowance))) * prefix[-1]
    best, s = None, 2
    for r in range(1, m):
        s = max(s, r+1)
        while s <= m and prefix[s]-prefix[r] < target:
            s += 1
        if s > m:
            break
        key = (s-r, prefix[r]-prefix[s], r, s)
        if best is None or key < best:
            best = key
    if best is None:
        return None
    _, neg_mass, r, s = best
    return r, s, 1+Fraction(neg_mass, prefix[-1])


def envelope(candidate, rival):
    """Paired hit bounds. Each input is (strict-cut hit, loose-cut hit)."""
    for hits in (candidate, rival):
        if len(hits) != 2 or any(type(v) is not bool for v in hits) or hits[0] > hits[1]:
            raise ValueError("require monotone, valid alarm-and-location indicators")
    return candidate[0]-rival[1], candidate[1]-rival[0]


def scenario():
    original, fields, margins = capacity.inputs()
    design = capacity.design
    cfg, archive = design.verified(design.F.OUT, design.PIN)
    pinned = subprocess.check_output(
        ["git", "show", SCAN_PIN+":"+str(SCAN.relative_to(ROOT))], cwd=ROOT)
    if pinned != SCAN.read_bytes():
        raise ValueError("changed alarm example")
    scan = yaml.safe_load(pinned)
    base = archive["design"]
    if base != design.F.design(cfg) or original != base["required"]:
        raise ValueError("inconsistent D-435 arithmetic")
    h, q, alpha = cfg["half_width"], scan["false_alarm"], cfg["alpha"]
    start = Budget(base["geometry"], base["evaluation"], 2)
    n, previous = allocate(start, h, q, alpha)
    # Reference alternative: half of total error to the four contrasts,
    # equally split, half to both calibration tails for every method.
    per = alpha / (2 * (1+len(PAIRED)))
    tail = alpha / (4 * len(METHODS))
    split = Budget(design.F.precision(per, h, 1), design.F.precision(per, h, 2),
                   ceil(log(tail) / log(max(q, 1-q))))
    if fsum(terms(split, h, q)) > alpha:
        raise ValueError("invalid equal split")
    if previous is None or previous <= alpha:
        raise ValueError("missing optimality check")
    per_method = (alpha-fsum(terms(n, h, q)[:2]))/len(METHODS)
    r, s, failure = bracket(n.calibration, q, per_method)
    return cfg, q, base, n, split, previous, (r, s, failure), fields, margins


def report():
    cfg, q, base, n, split, previous, ranks, fields, margins = scenario()
    h, alpha = cfg["half_width"], cfg["alpha"]
    r, s, failure = ranks
    attrition = Fraction(str(cfg["pre_assignment_attrition"]))
    rows = sum(x[0] for x in fields.values())
    print("# D-456 · What would a joint halo comparison cost?\n")
    print("[Assumptions](../research/P6_comparison_budget.md) · "
          "[Audit](../audits/P6_comparison_budget_review.md) · "
          "[Generator](../../scripts/s3_field_comparison_budget.py)\n")
    print(f"Planning only. {1-alpha:.0%} joint confidence for the illustrated core, "
          f"{100*h:g} percentage points of sampling allowance per side. "
          f"Smooth alarm cap {q:.0%} for illustration. "
          f"Pre-assignment allowance {float(attrition):.0%}. "
          f"Screened rows {rows}. No assignments.\n")
    print("Design | Geometry | Evaluation | Smooth calibration | Total | Before exclusions")
    print("---|---:|---:|---:|---:|---:")
    print("D-435 marginal only", base["geometry"], base["evaluation"], "excluded",
          base["required"], base["planning_pool"], sep=" | ")
    for name, plan in (("Joint, equal stage split", split), ("Joint, smallest for this bound", n)):
        print(name, *plan, sum(plan), ceil(sum(plan)/(1-attrition)), sep=" | ")
    print(f"\nThe optimized allocation saves {sum(split)-sum(n)} groups within this design. "
          f"The planning pool still exceeds the screened roster by "
          f"{ceil(sum(n)/(1-attrition))-rows} rows. The attrition allowance is a scenario, "
          "not an observed exclusion count. Training, selection and additional safeguards are excluded.\n")
    print(f"Full-bracket error bound at {sum(n)-1} groups {previous:.8f}, "
          f"at {sum(n)} groups {fsum(terms(n, h, q)):.8f}. "
          f"Shortest qualifying descending rank bracket at the selected allocation "
          f"{r} through {s} of {n.calibration}. "
          f"Total bound after tightening "
          f"{fsum(terms(n,h,q)[:2])+len(METHODS)*float(failure):.8f}. "
          "The bracket adds uncertainty beyond the sampling allowance.\n")
    print("Calibration sensitivity with geometry and evaluation held fixed. "
          "Doubling controls is illustrative. These are rank spans, not score distances.\n")
    print("Smooth groups | Strict rank | Loose rank | Total groups")
    print("---:|---:|---:|---:")
    per_method = (alpha-fsum(terms(n, h, q)[:2]))/len(METHODS)
    for m in (n.calibration, 2*n.calibration, 4*n.calibration):
        strict, loose, _ = bracket(m, q, per_method)
        print(m, strict, loose, n.geometry+n.evaluation+m, sep=" | ")
    print("\nIf this roster alone supplied all roles at the smallest total, these are necessary counts. "
          "The overlap is unknown. No eligibility follows.\n")
    print("Inward margin (arcsec) | Minimum deblended representatives | Minimum beyond strict repeats")
    print("---:|---:|---:")
    for margin in margins:
        row = capacity.bounds(sum(n), {k: (a, d, p[margin]) for k, (a, d, p) in fields.items()})
        print(margin, row["need_bit"], row["need_beyond"], sep=" | ")


if __name__ == "__main__":
    report()
