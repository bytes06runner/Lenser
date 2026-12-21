# D-384 · Which pixels should the second exposure contribute?

## Design before replay

[D-383](P6_arc_paired_exterior.md) changed exterior predictions
only. [Zackay and Ofek](https://arxiv.org/abs/1512.06879) analyze
coaddition in the background-dominated limit. That optimality result
does not apply directly to signal-dependent variance or fitted
operators. For equal independent simulated exposures the direct
variance of the mean halves at a fixed mean image.

Use exactly the D-383 anchors, grid and observed-image score. Each
arm has access to the same two images. Keep the original anchor
geometry, source, exterior predictor O, masks, fitted templates and
scoring covariance. No retraining. Use the mate in neither region,
the exterior, the held patch, or both. Only the held measurement
may read held mate pixels. They cannot enter training. If w is a
trial weight on the patch and Δ the mate minus anchor, add

    held update = wᵀ Δ_h / 2
    exterior update = −wᵀ O Δ_e / 2.

Reproduce D-383 base and joint scores, recompute full averaging
directly on the mean image and verify update additivity. Test
blinding, signed common perturbations and matched images. Retain
the previous observed control checks. Reuse D-377 total and D-383
exterior variances only for analysis. On the same D-379 fixed
contrast, each averaged region halves its direct variance term
conditional on the original operator. A case with both regions
averaged still inherits the original noisy fit.

Primary candidate is full averaging. Keep D-383 criteria unchanged,
including no lost radius wins and no control peak increase. Require
an exact-nearest gain over both base and exterior-only counts.
Held-only and exterior-only arms are diagnostic. Record nearby
wins, paired control changes, individual ranks, distances, margins
and conditional variance changes. Preserve all other views. Both
orders use the same images and cannot be counted as independent.
No calibrated alarm or refit inference. If full averaging fails,
stop the fixed-fit averaging branch. Preserve the original detector.

## Reading the [comparison](../generated/P6_arc_paired_regions.md)

Full averaging halves the modeled direct variance for the fixed
pair but leaves the observed nearest count unchanged. It loses
the radius win on site 114 in stream B and raises several matched
control peaks. The screen fails. Stop fixed-fit regional averaging.
This does not establish that deeper exposures are unhelpful. The
original reconstruction still depends on a noisy anchor.

A different question is whether the anchor fit itself causes
the remaining instability. Compare both archived anchor fits on
the identical full mean image before trying a new fit. Check the
same masks and trial grid. Evaluate signed differences for all
competitors and both controls. Verify the common measurement and
separate smooth residual, template and noise effects where available.
Do not select the better anchor after seeing the location.
