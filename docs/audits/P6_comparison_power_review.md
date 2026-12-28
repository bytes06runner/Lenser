# D-457 · Audit of the conditional power analysis

**Accept for planning only.** Parent `a33b705`, generator `7f31570`.
[Method](../research/P6_comparison_power.md) · [Output](../generated/P6_comparison_power.md) ·
[Tests](../../tests/test_s3_field_comparison_power.py)

- The mathematics reviewer checked the orientation of the smooth ranks,
  the localized-hit assumption on intervals anchored at the population
  cutoff, and the conditional bounded-mean inequality.
- The design reviewer independently inverted the binomial tails and
  reproduced the table including equal-cost additions to evaluation.
  The shared candidate's adverse tail is charged once. Coverage for
  the thresholds and power for passing the core have separate budgets.
- The literature reviewer checked the gap counterexample. Continuous
  smooth scores alone allow a jump in the distribution of correct hits.
  The reviewers also checked the research note and test logic.

Fixture tests compare the quantiles with binomial sums, recover the
allocated failure bounds from the sufficient effects, check the gap
example and leave unattainable effects visible. No empirical slopes,
actual training variation, independent population or overall power were
established. No adoption or detector change follows.
