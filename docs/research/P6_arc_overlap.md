# When can a lens adjustment imitate a halo?

[D-320 measurements](../generated/P6_arc_overlap.md) · [Review](../audits/P6_arc_overlap_review.md) · [Earlier experiments](P6_arc_fixed.md)

The ambiguous pattern can come from the main deflector's mass
distribution, the reconstructed light of the more distant galaxy,
or a local halo. These are different physical objects.
[O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714) found a
trade-off between false positives from angular structure and sensitivity
to substructure. Their result depends on position in the image.
[Alsing and Wandelt](https://arxiv.org/abs/1903.01473) motivate
studying projected scores in a local model. Their optimality arguments
do not establish optimality for our selected patches and nonlinear fits.

## D-320 — measure the overlap before intervening

Fix the previously fitted exterior, signed light prior, donor selection,
blur, templates and noise proxy for each exposure. Keep the donor
gain conditional only on the light. Work separately under the original
gradient penalty and the curvature alternative. The exterior bilinear
form eliminates all original signed source and local lens columns.
For probes U and design X, solve for B with
(XᵀWX + P)B = XᵀWU. Compute E = (U − XB)ᵀW(U − XB) + BᵀPB.
Here W is the inverse noise variance and P the original precision.
Dropping the penalty term would give the wrong overlap.

On held pixels, subtract the exterior response, then the donor
prediction from the target. Whiten all columns by the Cholesky
factor of the original partner-conditioned covariance. Call their
matrix of inner products T. Both tables have columns for observed
counts, smooth mean, injected change, noise, each mass template and
the residual ellipsoid direction G. The simulated components are
for diagnosis only. Each control has a zero signal column.

For the unit-variance lens coefficient the posterior variance is
s = 1/(1 + E[G,G]). Subtract s E[G,j] times the whitened G from
each target vector j. This is the exterior update. Then divide the
parallel part of each inner product by 1 + s T[G,G] to account for
changed uncertainty. The perpendicular part stays fixed. The displayed
sequential changes depend on order. D-319 used averages across update
orders for a different question. Neither decomposition assigns causal
responsibility uniquely. A cosine is undefined for a zero vector.

The comparison uses previously inspected simulated scenes. The two
noise streams, nearby sites and different masses are dependent. The
fixed-operator injection term measures response in a particular score
direction. It differs from the change in score between separately
fitted images and from success in an unprompted location search.

### What changed

On the last galaxy's nearby disk the positive signal contribution
relies on the part parallel to the lens pattern. Its perpendicular
part is negative. First the exterior adjustment reduces the parallel
part. Downweighting the remaining uncertain direction then reverses
the sign of the total under both priors and streams. The signal still
has appreciable norm. Its *alignment* with the predicted template
has become poor. At the other galaxy's nearby disks the lens pattern
has little norm, and the change is small. At the recurring false
peak much of the reduction comes from downweighting uncertainty.
A rule that always saves the lens-parallel component could also save
that false signal.

## D-321 — compare competing explanations using the wider image

At the disk with the reversal the exterior halo template and simulated
change agree in direction substantially more than they do within the
target. The [new score](../generated/P6_arc_evidence.md) asks whether
using that information helps when the true change is unknown. Only
the observed counts, trial templates and extra lens direction enter
scoring. Known positions and scene identities enter auditing and
grouping. The sites themselves were already inspected.

For a given hypothesis form the residual probe r from the observation
minus its trial pattern, or just the observation under the null.
With a cross-product matrix H, adding the unit Gaussian lens
coefficient changes the log density by

    gain(H,r) = ½ [(rᵀHG)² / (1 + GᵀHG) − log(1 + GᵀHG)].

Here r and G are coefficient selectors for the columns of H. Using
E for H gives the exterior gain. Using E+T incorporates the target
with the same lens amplitude. The sequential conditional calculation
must give the same total. Give equal prior weight to including or
omitting that amplitude. Within each hypothesis combine densities
with log-sum-exp before differencing against the null. Subtract the
exterior mixture log density from the combined mixture log density
to assess conditional target prediction. No evidence is added twice.

This is a local model comparison. The signed solution has unpenalized
directions common to the hypotheses, the nonlinear fit came from the
same exterior, and donor changes feed back only into source light.
Absolute model probabilities and a global search ranking would require
additional assumptions and validation.

The mixed model lowered the recurring peak and improved average
conditional control loss per galaxy. It reduced sensitivity at the
problematic disk and increased some other control maxima. A diagnostic
using the exterior without the extra lens mode improved every nearby
paired response. Some of those gains came from lowering the matched
control score more than the injected score. Keep the original detector.

## D-322 — allow imperfect centering

[Position averaging](../generated/P6_arc_neighborhood.md) retains the
original fixed disk mask and fit. Include each existing grid centre
within the previously defined localization tolerance of that disk
centre. Re-render the candidate change at each location by deflecting
the fitted source and applying the same optical operator. Normalize
likelihood ratios by the number of grid points, in log space, before
comparing the two masses. Grid points have equal weight. This gives
unequal weight per unit physical area on a polar grid. Boundary disks
can have fewer neighbours. No knowledge of the simulated halo position
sets the bank.

The primary comparison includes exterior and target and leaves out
the new lens mode. The conditional target loss under the null is thus
identical by design. The target-only and mixed-lens variants are
diagnostic. In addition to the previous screens check the absolute
small-template score on each nearby injection. A falling control alone
cannot satisfy that check if the injected score also falls.

Position averaging failed. The only gain in paired response under
the primary comparison coincided with a lower absolute injected
score. Compared with its own D-321 centre-only joint score, averaging
reduced each nearby paired response. The same positions recur in
different banks, so the counts should not be read as independent trials.

## D-323 and D-324 — distinguish coverage from ranking

The [archive check](../generated/P6_arc_proximity.md) uses the actual
injection coordinate only to identify the nearest template after
scoring. Each nearby bank included a closest full-grid position.
None ranked it first by injected score. This is a stricter criterion
than falling within the localization tolerance. In each disk the
mixture's paired change is a log mean of exponentiated template
changes with weights proportional to the matched control likelihood
ratios. A position can show a strong change but receive very little
weight if the control strongly disfavours it.

The [margin check](../generated/P6_arc_gap.md) fixes the injected
winner and the nearest template, then compares the same positions
on the control. Every control already preferred that winner over
the nearest. Adding a halo narrowed the margin every time. A
control can also put its own winning location within tolerance
of the paired injection. This is expected to be common when the
search window itself was selected nearby. Controls have no true
halo position. None of these counts measure blind detection.

## D-325 — why did the controls prefer a different location?

[Signed contributions](../generated/P6_arc_preference.md) use the
same disks and small physical templates. For each position in
the primary comparison, add the exterior and conditional target
inner products between its template and each simulated component.
Subtract half the template's squared norm in each metric. Sum the
components before comparing with D-322. The same score penalty can
favour a weak template over a strong one if neither matches the data.
The template is computed from the exterior reconstruction and can
itself change under the injection. These signed effects are conditional
on the operator within each exposure.

Smooth prediction error contributes the largest absolute term in
every control margin. Noise sometimes helps and sometimes opposes
that preference. The direct injected component always favours the
nearest template over the later winner. This compares selected
positions on overlapping disks in just two galaxies. It does not
establish a population-level ordering of error sources.

## D-326 — let the winning location change

[Re-ranking the bank](../generated/P6_arc_rerank.md) with the
smooth error subtracted restores the nearest point in some cases.
Removing direct noise alone does not. Removing both still leaves
a different winner on the last galaxy. The simulated disturbance
can disagree with a locally predicted template even at a close
position. A remaining template penalty can also change the result.
Noise in the fitted operator is still present. None of these
subtractions is available in observations.

### Next development check

Test whether the misleading smooth preference is *predictable*
without seeing the held region. Use separate exterior sectors with
optical guards to predict the signed error at alternate withheld
locations. Compare against no correction and the earlier D-281
self-prediction. Require transfer across sectors and both noise
streams before changing a score. Check predicted errors at every
candidate without using injection coordinates, matched exposures
or simulated source light for prediction. Keep all controls, and
monitor template response and absolute injected scores. If support
does not transfer, stop that branch. The current reference stays.

## Reproduction

The reports use committed archives and producer history. Run from
the repository root. D-323, D-324 and D-326 are archive calculations
only. D-321 uses saved products. D-320, D-322 and D-325 regenerated
development exposures from the existing local inputs.

```sh
.venv/bin/python scripts/verify_bib.py docs/research/P6_arc_overlap.bib --online
.venv/bin/python scripts/s3_arc_overlap_report.py
.venv/bin/python scripts/s3_arc_evidence_report.py
.venv/bin/python scripts/s3_arc_neighborhood_report.py
.venv/bin/python scripts/s3_arc_proximity.py
.venv/bin/python scripts/s3_arc_gap.py
.venv/bin/python scripts/s3_arc_preference_report.py
.venv/bin/python scripts/s3_arc_rerank.py
```

Use separate clean checkouts at the indicated producing commits for
numerical reproduction. Each requires its archived parents and an
absent destination. Keep existing records intact.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
# daf8965
caffeinate -i .venv/bin/python scripts/s3_arc_overlap.py
# 0734fa7
caffeinate -i .venv/bin/python scripts/s3_arc_evidence.py
# 68f145e
caffeinate -i .venv/bin/python scripts/s3_arc_neighborhood.py
# bee93db
caffeinate -i .venv/bin/python scripts/s3_arc_preference.py
```
