"""D-459. Compare geometry decision rules at the single archived D-435 size."""
from math import comb, floor, log, sqrt
from pathlib import Path
import sys

from scipy.special import betaincinv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_report as field


def rows():
    cfg, stored = field.verified(field.F.OUT, field.PIN)
    if stored["design"] != field.F.design(cfg):
        raise ValueError("D-435 planning targets changed")
    n, alpha = stored["design"]["geometry"], cfg["alpha"]
    # Strict lower confidence bound above half, using both Hoeffding tails.
    h = sqrt(log(2 / alpha) / (2 * n))
    conservative = floor(n * (0.5 + h)) + 1
    # Integer null-tail numerator. Cross multiply against the saved alpha.
    a, b = alpha.as_integer_ratio()
    total, tail = 2**n, 0
    for j in range(n, -1, -1):
        tail += comb(n, j)
        if tail * b > total * a:
            exact = j + 1
            break
    if not 1 <= exact <= conservative <= n:
        raise ValueError("unattainable geometry comparison")

    def row(k):
        # Under iid Bernoulli sampling P(X >= k) = I_p(k, n-k+1).
        null = sum(comb(n, j) for j in range(k, n + 1)) / total
        return k, null, float(betaincinv(k, n - k + 1, 1 - alpha))

    return cfg, n, row(conservative), row(exact), row(exact - 1)


def report():
    cfg, n, retained, alternative, below = rows()
    alpha = cfg["alpha"]
    print("# D-459 · Geometry planning check\n")
    print("[Director’s report](../research/P6_D459_director.md) · "
          "[Archived design](P6_field.md#fixed-planning-targets)\n")
    print(f"At {n} independent physical groups and α = {alpha:g}, "
          f"a win requires at least {cfg['clean_mse_reduction']:.0%} lower clean "
          "mean squared error with valid fits and coverage. Failures lose.\n")
    print("Rule | Minimum wins | Tail at p = ½ | "
          f"True group win probability needed for {1-alpha:.0%} power")
    print("--- | ---: | ---: | ---:")
    for name, (k, null, p) in zip(("Two-sided Hoeffding deduction", "One-sided exact alternative"),
                                  (retained, alternative)):
        print(f"{name} | {k} | {null:.6f} | {p:.4%}")
    print(f"\nAt {below[0]} wins the null upper tail is {below[1]:.6f}. "
          "The exact alternative has no decision authority. The tail and power "
          "columns assume independent groups with the same win probability. "
          "No observations or estimated success rates enter this calculation.")


if __name__ == "__main__":
    report()
