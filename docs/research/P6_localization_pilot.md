# D-458 · Which correct halo locations could a cutoff erase?

**Decision.** Use the direct adverse comparison to decide whether a
fixed model is promising enough for an independent evaluation. Count
switches to explain why. This is a proposed pilot design. It works
algebraically even across [D-457's smooth-score gap](P6_comparison_power.md).
No pilot ran and no model earned a win.

[Implementation](../../src/lenser/localization_pilot.py) ·
[Analytic tests](../../tests/test_localization_pilot.py) ·
[Review](../audits/P6_localization_pilot_review.md)

## A measurement that does not need a smooth response curve

Keep [D-456](P6_comparison_budget.md) and [D-453](P6_D453_comparison.md).
First freeze training, methods, locations, tie resolution, calibration
and target population. Each model has a loose cutoff L and strict
cutoff H from independent smooth calibration. For each paired injection
let J(t) equal one if the model points inside the fixed tolerance and its
full-image maximum strictly exceeds t. Otherwise J(t) is zero. Record
every attempt. A crash is a miss in this endpoint and a failure in the
safety ledger. Require an adverse missing-output analysis where the
rival receives credit and Lenser does not. Never credit a crashed
smooth run as silent.

For candidate A and rival R, compute

    X_j = J_j(L_j) − J_j(H_j)
    D_R = J_A(H_A) − J_R(L_R)
    W_R = X_A + X_R.

X counts only correct locations with score in (L,H]. A tie at the lower
end does not switch. A tie at the upper end does if the cuts differ.
A location chosen after seeing the cutoff would break this argument.

For any pair of thresholds within the brackets, the hit difference is
in [D_R, D_R + W_R]. Both ends are attained by opposite choices of
cutoffs. Even if both predictions switch, W can span the full difference
range. Counting only whether *either* switched understates this possible
loss. Averaging across aligned injections preserves the inequalities.
For population quantiles the interpretation requires bracket coverage.
The comparison of the actual fixed strict cutoffs always lies in this
interval, regardless of where the population quantiles fall.

**Why use D directly?** If both models miss everything, the switch
penalty vanishes. The detector is still useless. A lower bound on the
mean of D tests a positive advantage and already includes the adverse
cutoff choices. Never subtract the switch penalty a second time. Report
both unconditional hit rates and require useful absolute recovery,
false-alarm control and signal protection separately.

## What can be learned from an independent pilot?

Assign every physical galaxy to one role. For this analysis the pilot
must be additional to training, selection, geometry, smooth calibration
and evaluation. Freeze its size and error allocations in advance. Use
each group once, averaging over its full paired draw set. The same
candidate and the same groups must be used for each rival. Treat
overlapping dependence blocks as a unit or justify independence and
the resulting target weights before using these calculations.

For independent bounded observations Z in [0,1], let U(x,n,p) be the
upper endpoint solving

    n kl(x || U) = log(1/p),   U ≥ x,
    kl(x || u) = x log(x/u) + (1−x) log((1−x)/(1−u)).

Use the continuous boundary convention and U = 1 at x = 1. This is a
one-sided bounded-mean inequality, applicable to fractional group
averages. For an exponential tilt, convexity bounds exp(tZ) by the
chord joining its endpoint values. Multiply the expected bounds using
independence and apply the arithmetic-geometric mean inequality. For
a mean below its expectation choose a negative tilt and optimize to
obtain exp(−n kl) for the lower tail. Inversion gives U. See
[Hoeffding, Theorem 1](https://doi.org/10.1080/01621459.1963.10500830).
Binomial intervals for integer successes would require a different
observation model. Use the same group distribution in pilot and evaluation.

### Are joint counts sharper?

With k fixed rivals and family risk δ for switch costs alone, compare

- Paired upper bound · 2 U(mean(W_R)/2, n, δ/k)
- Separate upper bound · U(mean(X_A), n, δ/(k+1)) + U(mean(X_R), n, δ/(k+1))

The paired version spends less error protection on multiple comparisons.
The separate version uses the marginal ranges. The tests give both
orderings for entropy inversion and for the simpler clipped additive
Hoeffding bound. In particular a saturated marginal cannot grow above
one. With no switches the paired construction gains from the smaller
family. **Neither dominates.** The proposed default in `diagnostics` is
paired entropy, fixed before observations. Do not select the smallest
bound after inspecting results unless simultaneous validity was budgeted.

### The decision test

Dedicate separate family risk γ to lower bounds on the mean adverse gap.
For each rival compute

    ell_R = 1 − 2 U((1 − mean(D_R))/2, n, γ/k).

For e fresh independent evaluation groups and a frozen empirical cutoff
T_R, the chance that the evaluation mean does not clear T_R is at most

    exp(−e (ell_R − T_R)² / 2)    if ell_R > T_R.

Otherwise the bound is one. T_R must include the useful-effect and
confidence requirements. This follows from the bounded range of D and
the event that its population mean is at least ell_R. The code returns
the log bound to avoid turning a tiny risk into zero.

Before the pilot give each rival a fixed evaluation failure allowance.
Proceed only if **all** computed risks fit their allocations and the
other gates pass. The probability of proceeding and then missing at
least one of these thresholds is at most γ plus the sum of the evaluation
allowances. This follows by splitting off pilot miscoverage and then
conditioning on the pilot. It is not the conditional failure probability
given that a project was selected to proceed. Do not promise that the
pilot will pass. Budget calibration miscoverage, switch claims, geometry,
alarm validation, training uncertainty and all other pass events separately.

## Limits and next handoff

- The module accepts analytical hit pairs. It cannot verify physical
  identity, agreements between rival rosters, independence, completeness,
  data rights, model hashes or reuse. A production adapter needs a frozen
  manifest, attempted-draw ledger, failure flags, cross-method alignment,
  immutable brackets and a check that locations do not depend on cutoffs.
- No pilot is budgeted in [D-456's counts](../generated/P6_comparison_budget.md).
  A pilot is worthwhile only if its cost and chance of an inconclusive
  outcome are justified against a single larger, locked evaluation.
  No allocation has been made. A new fit, population, rerun of calibration
  or revision after pilot review invalidates this fixed-design forecast.
- **Stop on current evidence.** The space of possible outcomes has
  been checked. Another sweep of assumed sample sizes cannot supply
  the missing data. The next evidence decision requires a named,
  independently validated component-recovery record satisfying
  [D-455](P6_field_spectral_overlap.md#evidence-required-to-reopen) and
  [the false-split and missed-companion checks](P6_comparison_budget.md).
  Require an explicit prior-use and rights review, extra resources and
  approval before intake. Resume the [geometry-first improvement
  sequence](P6_D457_plan.md) only after qualification. No field screen,
  training, retired-scene tuning, sealed access or phase promotion.

### Reproduction

```sh
.venv/bin/python -m pytest -q tests/test_localization_pilot.py
```

These are analytic fixtures, with no performance output.
