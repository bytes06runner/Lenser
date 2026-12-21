# D-370 · Which uncertainty changes the search weights?

[Previous evidence](../generated/P6_arc_filter_cross.md) · [Starting plan](P6_arc_filter_cross.md)

## Motivation and scope

[Tagore and Keeton](https://arxiv.org/abs/1408.6297) examine both
statistical and systematic error in pixel-based reconstructions.
[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) discuss
degeneracies between source and potential reconstruction.
[Hezaveh et al.](https://arxiv.org/pdf/1601.01388#page=4) use
linearization and marginalization in a substructure search. These
motivate keeping the measurement model distinct from propagated fit
uncertainty. Their detection thresholds do not apply here.

D-369 identified a change in weighting. This test asks which part
changes those projections, without assuming either weighting is wrong.
Reuse all D-368 simulated control residuals and D-369 unwhitened
patterns. Freeze the exterior subtraction, held support, ordering and
all offsets. No new data, injected scenes or detector changes.

## Conditional decomposition fixed before calculation

For each fitted state define the following additive covariance blocks.

- M is the diagonal held variance. It uses the fitted absolute light
  plus sky variance. It changes with the fitted image even though the
  sky model is fixed. It does not vary telescope settings.
- S is the conditional uncertainty from fitting source light at fixed
  lens geometry. With exterior and held designs E and H, prior precision
  R and exterior weight matrix W, this is
  `H (R + Eᵀ W E)^−1 Hᵀ`. Recover it from the source-only predictive
  covariance less M.
- L is the joint prediction covariance less the source-only covariance.
  It propagates smooth lens increments after projection against source
  light. It includes dependence on how the source was fitted.

Keep the common simulator scale used to restore counts separate from M.
Check symmetry and minimum eigenvalues of components against
`100 × machine epsilon × dimension × max(1, joint spectral norm)`
to allow roundoff in covariance differences. Check every sum by
Cholesky and record its condition number. Never shift or clip a matrix.
Verify the native totals, raw template and covariance hashes, and
each projection by both triangular whitening and a direct solve.

For a fixed anchor, pattern and residual r, cross M, S and L from
fits A and B in lexicographic order. Compute `rᵀ (M + S + L)^−1 U`
for every raw template contrast U. The all-A and all-B sums must
reproduce both weight choices at each fixed pattern from D-369.
Archive every signed cell, including the replay-only arms.

## Analysis and interpretation fixed before calculation

Give A sign +1 and B sign −1. For each subset of the blocks take
the average of signed projections multiplied by the product of its
signs. Check exact reconstruction within numerical precision, energy
closure, and the endpoint difference against twice the sum of the
single-block and triple effects. Compute effects before squaring
for Padded, Rays, Centered, Light and the signed differences of the
latter arms from Padded. Average squares over all noncentral offsets
within disk, then average disks equally within each galaxy. Keep
patterns and anchors separate. Compare all varying effects. Require a
unique common leader across galaxy, pattern and anchor for each row
type. Treat conflicts and ties as mixed. Use D-366's numerical tolerance
for all energy comparisons. Interactions can arise from inversion itself.

Separately compare the change in mean square versus Padded, checking
the cross term as in D-369. Require strict opposite signs at fixed
pattern between the all-A and all-B weights for a reversal. Attribute
one only when every order of swapping components crosses zero exactly
once and at the same block. A tied intermediate, repeated flips or
disagreement means mixed. Require the same attribution across all
galaxy reversals or report mixed, reporting absent reversals separately.
Retain disk exceptions and repeat each galaxy comparison after dropping
each disk in turn. Check whether both leaders and reversal labels survive.
Omissions diagnose sensitivity rather than sampling uncertainty.
No voting across repeated patterns or anchors. Hybrid covariances are
diagnostics. This test cannot measure localization, calibrate weights,
or establish the physical cause of shared error.

## Interpretation

[Results](../generated/P6_arc_covariance.md) · [Independent checks](../audits/P6_arc_covariance_review.md)

For the Padded baseline the lead splits evenly between conditional
source uncertainty and the added lens term. The measurement block
never leads a galaxy average. This only concerns the change between
the fitted variance estimates. The same telescope noise model was
used throughout. Actual noise can change either fit.

When the residual uses supplied geometry, the source block leads
across the galaxy summaries, most consistently with the centered grid.
These substitutions change the residual being projected. They do
not replace the lens covariance with a known geometry or remove
dependence between lens and source. The signed changes relative to
Padded show no universal leader. A result about sensitivity is not
a measure of predictive accuracy.

The reversal verdict is mixed. No galaxy reversal keeps its original
label under every disk omission. D-369 changed patterns and weights
between native endpoints. Here each pattern stays fixed while only
the covariance changes. The denominators and reversal labels therefore
answer different questions. Retain the existing detector.

## Reproduction

Use the [handoff thread settings](../HANDOFF.md) and existing local
development assets. Reproduce the producer at a6eb57b in a separate
clean checkout without the output file. Run the report at 6c47088
to read the committed result with its parent chain. Neither command
requires an independent holdout.

```sh
.venv/bin/python scripts/s3_arc_covariance.py
.venv/bin/python scripts/s3_arc_covariance_report.py
```

## Proposed D-371 · Do the weights predict the errors that matter?

Before altering either block, compare predicted uncertainty with
observed and expected error in the original trial directions. Use
the D-366 control pairs. For each frozen fit with transfer P and
predictive covariance C, let a be the solution of C a = U for a
raw trial contrast U. Check the predicted variance aᵀ C a against
the directional noise variance for a fresh input with the fit held
fixed. For disjoint pixels with independent simulated noise this is
aᵀ (D_H + P D_E Pᵀ) a. First verify the actual simulator variance
and independence assumptions. D_H and D_E describe noise on the
held and exterior pixels respectively. Include the squared projected
mean mismatch separately. It can persist without a new noise draw.

Check the formula against both ordered opposite-exposure predictions,
restoring held noise and keeping the fitted operator unchanged. Archive
all offsets, retaining zero-variance cases without division. Compare
the source and lens shares along those directions. A single opposite
exposure cannot establish calibration. Specify aggregates, tie rules,
omissions and the failure branch before running. Use no simulator
truth to change a detector. Any eventual image-only candidate still
needs the [paired signal and control screen](../generated/P6_arc_eligible.md)
before independent development evaluation.
