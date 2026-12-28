# D-457 · Can additional controls preserve a localization gain?

**Conditional finding.** Extra smooth controls can reduce uncertainty
about which injections cross the threshold. Extra evaluation groups
instead narrow the sampling error. In the [unit-slope example](../generated/P6_comparison_power.md)
the controls reduce the sufficient effect more. If no correct hits
move at all, extra evaluation groups help more. We do not know which
description fits Lenser. Neither allocation is authorized.

[Plan](P6_D457_plan.md) · [Preceding comparison](P6_comparison_budget.md) ·
[Calculator](../../scripts/s3_field_comparison_power.py) ·
[Review](../audits/P6_comparison_power_review.md)

## The missing measurement

A smooth control has no injected halo. Let F be its full-search score
distribution for one frozen method. For an injected image let J(t)
be the probability of a correct location **and** a score strictly above
t. Count misses in the denominator. The location cannot change with
the threshold. Use the same target distribution, including source
complexity, for calibration and deployment.

[Held-out rank calibration](https://arxiv.org/pdf/1608.03109#page=7)
controls false alarms. It alone cannot bound the loss of correct hits.
See also [ROC curve geometry](https://arxiv.org/abs/1809.04808) and
[assumption-dependent power analysis](https://arxiv.org/abs/1802.02557).

**Counterexample.** Put smooth scores uniformly on two disjoint
intervals, with probability q on the higher one. Put every correctly
located injection at one score strictly in the gap. Two cutoffs within
the gap on opposite sides of that score produce identical smooth alarm
rates. Moving from the lower to the higher loses every correct hit.
The smooth distribution is continuous. Even unlimited controls cannot
reveal how much correctly located injection mass lies inside the gap.
The [test](../../tests/test_s3_field_comparison_power.py) uses exact
interval probabilities, with no sky data.

## A sufficient power calculation

Use the [D-456 design](P6_comparison_budget.md) including its fixed
locations, disjoint roles, grouping, adverse endpoints and tie policy.
Condition on one fixed comparison of frozen procedures with independent
physical groups. This sensitivity calculation additionally requires
continuous i.i.d. smooth scores within method. Unmodified D-456 bracket
coverage still permits ties. Do not use the following beta calculation
for discrete smooth scores without a new derivation.

Let c be the population cutoff at smooth tail q. Write U(t) = 1−F(t).
For descending control rank k among m, U at the observed score has the
Beta(k, m+1−k) law. This follows because independent continuous CDF
transforms are uniform and descending scores sort the tails ascending.
At a fixed u, the chance that this order statistic is at most u equals
the chance that at least k of m uniforms fall at or below u.

For candidate A use the lower tail of U(H) at strict rank r. For
rival R use the upper tail of U(L) at loose rank s. The script inverts
these distributions to obtain a and b such that, except for the adverse
tails and bracket failures,

    q − a ≤ U_A(H_A) ≤ q      and      q ≤ U_R(L_R) ≤ q + b.

A shared candidate incurs one adverse tail across rivals. No independence
between methods or between the rank and bracket events is assumed.

**Additional assumption.** For each method require that the change in
J between c and any threshold t in the relevant direction is bounded
by K times the change in smooth tail probability, in absolute value.
This must hold for every such interval anchored at c within the stated
tail range, including all zero-mass gaps. These local constants need
external support. No global density ratio or measured value is assumed.
For ideal difference Δ = J_A(c_A) − J_R(c_R), the adverse paired
endpoint therefore has population mean at least

    Δ − K_A a − K_R b.

Without that assumption, leave the penalty unknown. For example,
a genuine concentration of weak hits just above c could make K large.
A bound on absolute hit mass in the score interval would also suffice
and does not require dividing by tiny smooth probabilities.

### From effects to probability of passing

For n independent group contributions of range R with mean at least
Δ−d, the chance their average fails to exceed T is bounded by
`exp(−2 n (Δ−d−T)² / R²)` **only if** Δ−d exceeds T. Otherwise
return no guarantee. This follows from the one-sided
[Hoeffding bound](https://doi.org/10.1080/01621459.1963.10500830).
With per-outcome failure allowance η the sufficient ideal mean is

    T + d + R sqrt(log(1/η)/(2n)).

If this exceeds the attainable range the bound is uninformative.
Effects below a sufficient value may still pass. Use unrounded
quantities. Nothing here estimates actual power from prior detector results.

| Event | Empirical cutoff T | Penalty d |
|---|---|---|
| Geometry win fraction | Majority plus h, with the original per-group clean-error rule | None |
| Paired nearest gain over Native | Larger of h and D-435's empirical target | None |
| Paired alarm and location gain against each external rival | h for a positive lower bound only | The two adverse costs above |

Here h is the D-456 sampling deduction. Geometry spans one unit and
paired differences span two. Any larger minimum-useful-effect rule must
increase T correspondingly before interpreting the table. These sufficient
thresholds are not new detector success criteria.

**Accounting.** Use an illustrative joint failure allowance numerically
equal to the D-435 error setting. Reserve the full D-456 rank miss
allowance first. Split what remains equally between adverse calibration
tails and outcome failures, then equally inside each family. Evaluate
the bounded-mean inequalities conditional on calibration on its good
event and union bound all failure events. The same high-probability
statement need not hold conditional on a selected training run or
favourable geometry outcomes. Power here concerns passing these core
tests under the stated effects. D-456 confidence concerns coverage.
The two guarantees cannot be combined at no cost.

The [table](../generated/P6_comparison_power.md) compares extra controls
with the same number of additional evaluation groups. Freeze the
sampling deduction and error allocations in both arms. In the latter
keep the original controls and their penalty. Relative costs depend on
the slopes. The illustration does not pay for estimating slopes,
extra training, dependence across fields, independent alarm validation,
coverage, failures, signed transfer, multiple model choices or further
scientific claims. Do not use the table to claim power for the full study.

## Next decision · D-458

Before considering new data, design a direct paired interval check that
can measure the loss without assuming a slope. For frozen H and L the
event of a correct prediction with score in (L,H] contains every correct
hit that can switch across the bracket. Bound that event per physical
group on an independently budgeted pilot. Include both models, jumps
and ties. Test whether a combined paired count is sharper than separate
upper bounds. Do not recycle that pilot for evaluation. If calibrating
again, derive a new guarantee or stop. A fixed-bracket result does not
transfer automatically to a new threshold, population or trained model.

Limit the next work to a proof and feasibility check with analytic
fixtures. No more score-free size sweeps unless this resolves a decision.
If the direct approach has no credible advantage, retain the evidence
stop and document exactly what has to be measured. Keep the [independent
component gate](P6_field_spectral_overlap.md#evidence-required-to-reopen)
and the [geometry-first plan](P6_D457_plan.md) unchanged. The holdout
remains sealed.

### Reproduction

```sh
.venv/bin/python scripts/s3_field_comparison_power.py | diff -u docs/generated/P6_comparison_power.md -
.venv/bin/python -m pytest -q tests/test_s3_field_comparison_power.py
```
