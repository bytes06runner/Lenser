"""D-352. Exact two-row certificate for the paired response constraints."""
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_blend_bound as B


def witness(rows, methods):
    """Find t in (0,1) with t*a + (1-t)*b strictly negative componentwise."""
    if not methods:
        raise ValueError("no methods")
    for (first,a),(second,b) in combinations(rows,2):
        lo, hi = Fraction(0), Fraction(1)
        for method in methods:
            intercept = Fraction(b[method])
            slope = Fraction(a[method]) - intercept
            if slope > 0:
                hi = min(hi,-intercept/slope)
            elif slope < 0:
                lo = max(lo,-intercept/slope)
            elif intercept >= 0:
                hi = lo
            if hi<=lo:
                break
        if lo<hi:
            t = (lo+hi)/2
            values = [t*Fraction(a[k])+(1-t)*Fraction(b[k]) for k in methods]
            if not (0<t<1 and max(values)<0):
                raise ValueError("invalid exclusion")
            return first,second,t,values
    return None


def main():
    pairs,tol = B.R.samples()
    methods = ("self","low","high",*B.R.G.ARMS)
    rows = B.constraints(pairs,tol,methods)["paired"]
    result = witness(rows,methods)
    print("# Can paired response alone exclude a constant blend?\n")
    print("D-352 · [Prior check](P6_arc_blend_bound.md) · [Method](../research/P6_arc_bank_error.md)\n")
    if result is None:
        print("No strict two-row certificate found. Feasibility remains unknown.")
        return
    first,second,t,values = result
    print(f"Combine **{first}** with weight {t} and **{second}** with the remaining weight. "
          "The coefficients below are rounded for display. Signs were checked exactly on the archived values.\n")
    print("Correction | Weighted signed change from unchanged")
    print("---|---:")
    for name,v in zip(methods,values,strict=True):
        print(f"{name} | {float(v):.10g}")
    print("\nEvery coefficient is negative. With nonnegative global weights any positive weight "
          "on these corrections lowers at least one paired response. Only the unchanged score "
          "survives this requirement on these saved maps. This does not restrict new physical models.")


if __name__=="__main__":
    main()
