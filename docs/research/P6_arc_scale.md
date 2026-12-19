# Which parts of the halo search limit recovery?

[Starting evidence](P6_arc_null.md) · [Earlier position study](P6_direction.md) · [Source-fit controls](P6_arc_origins.md)

## What this experiment can separate

Lenser started with an [audited classifier comparison](../claims.md).
It established that a confident class label could be unreliable under
a change of observing conditions. A second locked experiment tested
repairs and [replicated the central failure](../learning/P6_explained.md).
The current development task asks a more specific question. Can a
search locate an individual injection without pointing to an ordinary
feature in the galaxy? Its performance cannot be compared directly to
a classification accuracy or a lens-finding score.

[Despali et al.](https://arxiv.org/abs/2111.08718) and
[O'Riordan et al.](https://arxiv.org/abs/2211.15679) motivate mapping
sensitivity by position. [Minor et al.](https://arxiv.org/abs/2011.10629)
motivate keeping track of concentration. [Kollmann et al.](https://arxiv.org/abs/2510.17956)
study how changing the inner slope affects detectability. Our experiment
keeps the truncated NFW family fixed. We vary the parent mass assumed
by the search and keep its concentration and truncation ratio fixed.
It tests a radial scale mismatch within this family. It cannot estimate
the inner slope or remove uncertainty in the true density profile.

[Ballard et al.](https://arxiv.org/abs/2309.04535) studied the sensitivity
of inference to light regularization in a compound lens.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) demonstrate a
spurious candidate associated with a particular light model in a
cluster. [Adam](https://arxiv.org/abs/2608.18224) examines information
lost to flexible nuisance models for an unresolved population.
Our single-injection comparison uses these as motivations only.
The bibliographic records are in the [main references](../../paper/refs.bib),
[profile bibliography](P6_sensitivity.bib), [source references](P6_joint.bib)
and [regularization references](P6_arc_origins.bib).

## D-267. Mass and spacing

At fixed redshift and concentration, the characteristic density is
constant. For a change in parent mass by a factor f, the angular scale
radius and truncation radius scale as the cube root of f. The angular
deflection parameter at the scale radius scales as f to the power
two thirds. Every ray also samples a different radius in units of that
scale. Recompute the deflection field, move the ray on the shared
source map, then integrate and blur the light. The guarded score in
[the derivation](P6_arc_null.md) is invariant to multiplication of
the image template by a positive constant. Changing the shape is
necessary for that score to distinguish scales.

The [new search](../../src/lenser/arc_scale.py) uses the earlier nested
polar grid, preserving the original positions in order. Within an
exposure all candidates share the same foreground, source, optics,
noise weights and sparse matrix factorization. The original starting
fit supplies the map, as in D-262. We verify the continued fit digest
separately. Solving for changes to the light and lens near that map
allows signed increments. This is a local approximation to refitting
the entire lens under each hypothesis.

A mass-specific search is applied to every exposure, including those
generated with the other mass. A combined search takes the largest
score across the masses at each location. Each bank has its own
whole-image cutoff measured on the same negative calibration images.
Adding candidates can only increase the maximum before calibration.
The resulting cutoff can rise as well. All images of the same source
stay together in the evaluation bootstrap. New source IDs remain
reserved. The trial reuses development images and the score choice
was informed by their earlier results.

## Reproduction

Use the original environment and local COSMOS catalogue for image
replay. Run `scripts/s3_arc_scale.py` with one batch index at a time.
The plan and batch order are returned by `plan()` and `cohorts(plan())`.
The worker refuses existing results. To reproduce the analysis from
committed maps use `scripts/s3_arc_scale_report.py` without rendering.

## D-268. Can another solver reproduce the candidate fits?

Use the original [candidate-specific pilot](../generated/P6_arc_probe.md).
Stack the weighted optical design and smoothing operator into A,
and append zeros to the weighted data b for the penalty rows.
Minimize half the squared norm of r = Ax − b subject to x ≥ 0.
Our check repeatedly solves the unconstrained problem on the
current free columns. Negative components leave the free set.
Constrained components with negative gradients re-enter.
Repeated states cause the check to stop.

For any y with Aᵀy ≥ 0, the dual lower bound is
−bᵀy − ‖y‖²/2. Subtracting it from the primal loss gives

    gap = ‖r − y‖²/2 + xᵀAᵀy ≥ 0.

To obtain y close to the residual, add a small multiple of a
direction d with positive Aᵀd. Construct d by solving for coefficients
whose normal matrix product is the all-ones vector and applying A.
Recompute feasibility and the gap in the original rectangular system.
The resulting intervals are numerical checks subject to roundoff.
Shared forward-model errors would pass this check.

## D-269. Which model changes can mimic the signal?

For the true noise-weighted change s, nuisance design D and penalty P,
use the local minimum

    C(s) = min_b ‖s − Db‖² + bᵀPb = sᵀQs
    Q = I − D(DᵀD + P)⁻¹Dᵀ.

The quantity C(s) / ‖s‖² measures the cost left after allowing these
adjustments, including the penalty. Regularization makes Q different
from an orthogonal projector. Squaring the filtered residual alone
would drop the penalty. Enlarging the allowed adjustment space cannot
increase the minimum. The light and main-lens contributions can overlap
so their separate reductions cannot simply be added.

For trial t, compare sᵀQt with the geometric mean of C(s) and C(t).
This cosine measures shape alignment in the adjusted metric. A perfect
direction can have little remaining strength. Decompose the guarded
numerator into true injected change, measurement noise and the
difference between the noiseless unperturbed image and the fitted
prediction. The denominator is the same for each contribution within
a template. The fitted image and weights depend on the noisy injection,
so the contributions are not independent causes.

## D-271. Change the decision while keeping the fitted model fixed

The location model learned the nearest coarse grid label for each
training injection. The evaluation accepts any answer in a disk around
the true position. Choosing the largest individual label can therefore
give a different answer from choosing the disk with the most support.

Let oⱼ be the fitted odds of label j relative to the no-halo label.
For a proposed location a, approximate its support by

    S(a) = Σⱼ oⱼ area(cellⱼ ∩ disk(a)) / area(cellⱼ).

This assumes uniform area inside a cell conditional on its label.
It is a decision rule on estimated odds. The training distribution
and model need not supply a calibrated posterior. The cell boundaries
follow from squared distance to a candidate on a ray. The nearest ray
minimizes the angular separation. At angle θ from that ray, assign the
projected radius r cos θ to its nearest grid radius. Intersect these
radial intervals with the search annulus and the action disk. Integrate
the resulting areas over the angular sector. The cells partition the
annulus, so the sum of their intersection areas must reproduce a direct
disk overlap calculation.

First keep the original total odds and change the answer only. Then
threshold the maximum disk support itself. A strict order statistic
on negative calibration images controls the empirical alarm budget.
The fine answers have no new input features. Only the reporting
locations move. This check separates pooling guesses from obtaining
additional information by rendering more halo patterns.

## Interpretation so far

The [blind experiment](../generated/P6_arc_scale.md) made the nearest
candidate closer but failed the improvement rule. Changing the mass
alone on the original grid did not raise the number of located small
injections. Exact repeats of wrong winners are less informative on a
finer grid because neighbouring points can compete for the same peak.

The [local diagnostic](../generated/P6_arc_retention.md) shows that
allowing either main lens or source adjustments leaves more of the
penalized difference than allowing both. Under the model assumptions
a very small residual can remain even when the nearest fine template
points in a direction close to the true signal. The blind winner has
much lower alignment. Its score often includes a large noise contribution.
Selecting a maximum itself favours large positive contributions.
These results motivate tests of reconstruction constraints on both
positive and negative scenes. They cannot identify a unique culprit.

## What the decision experiment changed

With the [disk rule](../generated/P6_arc_disk.md), the primary
fine search removed some negative alarms in this sample while
retaining the same small hit. The [paired check](../generated/P6_arc_disk_audit.md)
still allows an increase in false alarms. A secondary coarse rule
located more small injections, but the two coarse rules share the
same hits and are correlated comparisons. Neither finding qualifies
as replication. The source of the main residual ambiguity remains.

## Next discriminating experiment

Test whether the apparent halo explains the light in a separate
distorted image of the same source. Hold out one arc when estimating
the source. Compare predicted and observed light on that arc under a
smooth model and each halo candidate. Reverse the roles on the same
exposure, propagate the uncertainty of the source and exclude
overlapping optical footprints. Before adding this to the blind
search, check how much of the simulated change is still predictable
across the arcs on spent images. Reject a rule that only suppresses
the whole response. Compare with the [earlier joint prediction](P6_arc_prediction.md)
and [conjugate tests](P6_conjugate.md) before proposing a new cohort.

## Numerical conclusion

The [independent fit](../generated/P6_arc_dual.md) used the same
private worker environment as the earlier pair. It reproduced the
archived observations and selected alternatives. On the injected
image the preferred wrong location still has lower loss than the best
nearby location. Even the preferred alternative has higher penalized
loss than the no-halo fit. A numerically better optimizer for this
specific objective would not reverse these comparisons. The design,
regularizer and main-lens fit are shared assumptions.

## Replaying the checks

Run the following commands in the project environment to read saved
results. The report commands need no new training or image generation.

```sh
.venv/bin/python scripts/s3_arc_scale_report.py
.venv/bin/python scripts/s3_arc_dual.py --report
.venv/bin/python scripts/s3_arc_retention.py --report
.venv/bin/python scripts/s3_arc_disk.py
.venv/bin/python scripts/s3_arc_disk.py --audit
```
