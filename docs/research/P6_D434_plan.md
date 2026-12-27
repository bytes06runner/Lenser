# D-434 · Separate missed source overlap from prediction errors

Proposed development diagnostic. No run yet. Start from the
[D-433 protocol](P6_arc_detail.md), [result](../generated/P6_arc_detail.md)
and [audit](../audits/P6_arc_detail_review.md). Keep the original
detector. Do not run a localization screen or open any sealed data.

## Question

Do the two fitted strips map to common source regions? Would the
answer change if we removed grid clipping or supplied the simulator's
smooth deflection? D-433 chose strips before knowing the fitted rays.
Its squared error gains changed sign under a galaxy omission and the
log scores were large. Improving the assumed uncertainty and improving
the predicted image are different goals.

## Proposed checks

- Review D-317's supplied-ray translation and padded optics and
  D-335's ray histograms. Check [pixelization uncertainty](https://arxiv.org/abs/1408.6297)
  and the [source and lens degeneracy](https://arxiv.org/abs/2202.09378).
  Freeze a protocol before reading any new scores.
- Replay every D-433 mask, draw, fit digest and prediction with
  unchanged strips. Reproduce the old aggregate first. Keep all
  original search pixels excluded. Run one worker pool at a time.
- On the same rays compare finite source-grid intersection with a
  padded grid of the same pitch and origin. Verify conservation of
  the blur weight and measure off-grid mass, parity mixing and
  the fraction of pixels with partners. Preserve the D-433 coverage
  definition and report failures, including 38709/167.
- For simulation diagnosis only, compare those maps with rays
  from the supplied smooth deflection at matched sampling and
  optics. Align the source origin and check a forward rendering.
  Keep true inputs strictly separate from any prediction method.
  Report pairwise partner agreement as well as coverage. A common
  wrong geometry can otherwise look like a good match.
- Split the conditional log score into the log determinant and
  residual quadratic form. Check both against factorization of
  the joint density. Report whitened residual energy per pixel,
  prediction error and coverage by draw, scene, disk, galaxy and
  galaxy omission. Keep the existing unshared comparison and the
  original grouping. Treat associations as exploratory.
- If padding changes coverage, resolve boundary support first.
  If the supplied mapping changes it after padding, investigate
  geometry before source flexibility. If both mappings agree
  but coverage is poor, test multiple geometry-only strip layouts
  in a separate protocol. If coverage is stable yet the conditional
  errors are large, check the mean and covariance separately.

No retroactive threshold changes, selection of favorable folds,
new training, or inference about actual halo retention. Any future
candidate must clear a predeclared prediction screen and a separate
D-429 style signal, control and localization screen before promotion.
