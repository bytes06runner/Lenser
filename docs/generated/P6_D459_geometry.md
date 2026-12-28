# D-459 · Geometry planning check

[Director’s report](../research/P6_D459_director.md) · [Archived design](P6_field.md#fixed-planning-targets)

At 185 independent physical groups and α = 0.05, a win requires at least 10% lower clean mean squared error with valid fits and coverage. Failures lose.

Rule | Minimum wins | Tail at p = ½ | True group win probability needed for 95% power
--- | ---: | ---: | ---:
Two-sided Hoeffding deduction | 111 | 0.003977 | 65.5202%
One-sided exact alternative | 105 | 0.038681 | 62.3780%

At 104 wins the null upper tail is 0.052761. The exact alternative has no decision authority. The tail and power columns assume independent groups with the same win probability. No observations or estimated success rates enter this calculation.
