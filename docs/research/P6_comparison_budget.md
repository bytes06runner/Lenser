# D-456 · Can Lenser earn a localization win at a fair alarm rate?

**Planning decision.** Keep the detector and intake frozen. The original
[precision target](../generated/P6_field.md) covers individual questions.
It does not pay for simultaneous comparisons or for setting alarm cutoffs.
The [new calculation](../generated/P6_comparison_budget.md) shows how to
reduce the group requirement relative to an equal error split, and why
even that design has a serious sensitivity cost. No effect was measured.
No new sample size or false-alarm budget has been adopted.

[Calculation](../../scripts/s3_field_comparison_budget.py) ·
[Tests](../../tests/test_s3_field_comparison_budget.py) ·
[Independent audit](../audits/P6_comparison_budget_review.md)

## What changed since D-455?

A catalogue can fail in both directions. [Liang et al., section 2.3](https://arxiv.org/pdf/2503.16680#page=4)
allow objects sharing a primary Hubble match into their clean category
for a blend-recognition task. That label would not certify a distinct
physical group here. [Dawson et al.](https://arxiv.org/pdf/1406.1506#page=3)
found false blend flags from bright star-forming regions. In the opposite
direction, [Hemmati et al., section 4](https://arxiv.org/pdf/2211.04488#page=6)
show that even high-resolution peak searches miss constructed neighbours.
The [Cosmic Snake](https://arxiv.org/abs/1711.03977) illustrates why
repeated views of a single host at different magnification are useful
controls for apparent clumps. They contribute one host.

**Implication for the next evidence review.** Require both blind known
pairs and independently identified same-host knots, with adjudication
sampled without conditioning on a deblend flag. Log missed companions,
fragmentation, swaps and quarantine failures separately. Independent
truth must cover real, extended neighbours in each field beyond strict
repeats, including differential Hubble position errors. None of these
studies supplies that crosswalk. Retain [D-454](P6_field_capacity.md)
and [D-455](P6_field_spectral_overlap.md). No new data request.

## A comparison robust to cutoff luck

[Tsang et al., Table 2](https://arxiv.org/html/2401.16624v1#S3)
report system detection at a false-positive rate. We need the unconditional
probability of an alarm **and** correct position, including every injection
in the denominator. See the [localization ROC formulation](https://pmc.ncbi.nlm.nih.gov/articles/PMC2860870/).
A method can look better merely because its calibration sample produced
a more permissive threshold. We propose to bound this advantage.

The exercise uses a [historical alarm setting](../../configs/p6_s3_halo_scan_v1.yaml)
only as an example q. Draw independent smooth physical groups from the
target distribution, disjoint from all other roles. Freeze the full
pipeline before calibration. Compute one full-search maximum per group
per method on identical inputs. This assumes one prespecified search per
group. A maximum over multiple draws changes the estimand. Dependence
between methods on the same group is fine. The groups must be i.i.d.
within a method for this binomial calculation.

For each method let c be the left inverse of its population smooth-score
CDF at 1−q. Use strict exceedance. Then P(score > c) ≤ q and
P(score ≥ c) ≥ q. Atoms can make the realized rate smaller. In m controls
sort descending. Let H be rank r and L rank s, with r < s. For
B distributed as Binomial(m,q),

    P(H < c or L > c) ≤ P(B < r) + P(B ≥ s).

The first event needs fewer than r scores at least c. The second needs
at least s strictly greater. The two binomial comparisons go in opposite
directions. This extends the held-out order-statistic idea of
[Tong et al.](https://arxiv.org/abs/1608.03109) to a bracket for a
localization comparison. This is a design adaptation, with no novelty claim.

- For deployment use H for every thresholded method. On bracket coverage
  this controls each smooth alarm probability. L is only a sensitivity
  check. Never deploy a more permissive cutoff based on evaluation.
- Freeze a single location and tie rule before thresholding. For each
  injection let A(t), R(t) indicate an alarm strictly above t at a
  correct location for candidate and rival. On bracket coverage the
  difference for either the population cutoffs or the deployed cutoffs
  lies between A(H_A) − R(L_R) and A(L_A) − R(H_R). Average paired
  endpoints within each physical group. Against a possible win use the
  lower endpoint. A rescue only at the upper endpoint is inconclusive.
- This interval does **not** establish identical alarm rates. Report
  actual frozen-cutoff alarms and recovery separately. A claim at an
  exactly equal realized rate would need additional assumptions or a
  different registered rule. Invalid locations are misses. Preserve
  [D-453](P6_D453_comparison.md) failure accounting. If calibration lacks
  a valid score, stop this design. Never drop a crash or count it as quiet.

## How the calculator assigns groups

Keep the D-435 marginal minimums and the original paired gain and
geometry win rules. Use disjoint geometry g, shared paired evaluation e
and shared smooth calibration m. For sampling allowance h, simultaneously
bound geometry in both directions, the Native nearest difference in both
directions, and the lower and upper endpoints against each spatial rival
in their respective adverse directions. Native nearest is unthresholded.
The candidate, segmentation rival and grid fit need calibration.

Start with the widest finite bracket, r = 1 and s = m. Under independent
groups, [Hoeffding's inequality](https://doi.org/10.1080/01621459.1963.10500830)
and a union bound give total error at most

    2 exp(−2 g h²) + 6 exp(−e h² / 2) + 3 [(1−q)^m + q^m].

Geometry has range one. Each paired endpoint has range two. The six
tails are Native's two and one for each end of each external comparison.
Condition on the locked models and calibration to bound evaluation error.
Then average over calibration and add its failure budget. No independence
between the comparisons is needed. For each external gap subtract h from
the empirical lower endpoint and add h to the upper. The total interval
can be much wider than twice h. This does not also furnish narrow
simultaneous intervals for each individual operating point.

The equal split assigns half the error to inference across contrasts
and half to the calibration tails. The alternative assigns each additional
group to the largest remaining decrease in the bound. Each term is a
sum of decreasing exponentials with diminishing improvements. Taking
the largest available decrease therefore takes a prefix of each ordered
list of gains and maximizes total reduction at fixed cost. See
[discrete resource allocation](https://business.columbia.edu/sites/default/files-efs/pubfiles/4071/federgruen_greedy_procedure.pdf).
This optimization uses no roster capacity or score values. Minimality
is within this particular bound, allowed ranks and equal cost per group.

After fixing counts, use remaining calibration error equally across methods.
Minimize s−r subject to the binomial tail allowance. Break ties by greater
covered mass, then smaller r. All choices precede measurements. The
binomial sums use rational arithmetic. The exponential bound uses
floating point. The [rank sensitivity table](../generated/P6_comparison_budget.md)
shows the cost of more controls. The smallest design deploys the maximum
smooth score as cutoff. A single outlier could suppress most real hits.
Minimizing sample size does not maximize scientific power.

## Decision before building

Treat the joint counts as a feasibility example only. Pooled attrition
is a planning allowance. No current row is certified by this arithmetic.
Do not allocate the locked surplus. No amount of tuning can make up for
shared field errors, mismatched controls or reusing development galaxies.

The [next plan](P6_D457_plan.md) preserves geometry first and asks how
much power is lost when calibration is imprecise. It must price learning,
selection, failure, alarm validation, coverage, signed signal transfer,
strata and training uncertainty separately. Only after a prospective
design review and the evidence gate may a new allocation be considered.
The classifier programme and sealed v3 remain separate.

### Reproduction

Use a full checkout containing the archived pins. The generator verifies
the D-435 and D-454 inputs and reads the earlier alarm configuration
directly at its pin. No archived detector scores enter the calculation.

```sh
.venv/bin/python scripts/s3_field_comparison_budget.py | diff -u docs/generated/P6_comparison_budget.md -
.venv/bin/python -m pytest -q tests/test_s3_field_comparison_budget.py
```
