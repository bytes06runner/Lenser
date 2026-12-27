# D-434 · Do the views correspond, and are the uncertainties credible?

## Protocol fixed before replay

Follow the [build sheet](P6_D434_plan.md). The D-433 report
reproduced byte for byte before this diagnostic. Retire this roster
from further method selection after the replay. These are often
examined simulated scenes. New noise, pixel splits and omissions
do not provide new independent galaxies. [Dwork et al.](https://arxiv.org/abs/1506.02629)
describe adaptive reuse bias. No reusable-holdout guarantee is
assumed. No hyperparameter choices, scene removal, alarm scoring
or changes to the detector. Keep the final holdout sealed.

[Tagore and Keeton](https://arxiv.org/abs/1408.6297) identify
interpolation and discretization effects in lens reconstruction.
[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) examine
source and potential degeneracy. [Nightingale et al.](https://arxiv.org/abs/2209.10566)
show the importance of lens mass assumptions for candidate selection.
These motivate separate checks of grid extent, ray geometry and
prediction errors. None implies that changes in ray matching cause
a change in detection.

## Matched measurements

Keep every D-433 F fit, mask, scene, disk, view direction, draw and
arm. Reproduce all stored input identities, model digests, positive
refit diagnostics, supports, effective degrees of freedom and
per-fold losses. D-433 stores scalar scores rather than predicted
vectors. Check reconstructed vectors by conditional precision
and the Schur complement. Evaluate only the reserved exterior
strips. No original search pixels in the diagnostics.

## Mapping

Using the D-335 histogram idea, compute the original D-433
intersection after tracing each pixel's full pre-blur footprint.
Compare three versions on exactly those pixels.

- Fit uses the original finite grid without renormalizing missing
  mass. Measure mean mass lost per pixel.
- Extended preserves pitch and origin, extending the odd square grid
  to include every used ray and its interpolation stencil. Check
  total unit mass and that overlap cannot decrease.
- Smooth uses the supplied **no-halo** deflection on the same
  extended grid, including for the injected scene. As in D-317,
  subtract the fitted translation. Keep the detector sampling,
  integration and blur identical. Check a separate padded forward
  render at simulator sampling against smooth counts. Smooth is a
  diagnostic reference, not a fitted prediction or the perturbed
  mapping in an injected scene. Never feed it into a score.

Report mixed parity as the fraction of view pixels whose blur
support includes both signs of the finite-difference ray Jacobian.
Compare pixel coverage with the original D-433 overlap and paired
coverage rules. For each view pixel compare the best donor in
Extended and Smooth. Require both maxima to reach the original
overlap floor and be unique beyond the D-433 change tolerance.
Count agreement conditional on that joint support and report its
denominator. Also report support on only one side. Pixel indices
are held fixed. A changed best index can be a neighboring pixel,
so include its detector-plane distance in pixels. No match is
inferred on tied or unsupported rows.

## Error accounting

For each noisy validation vector of length n measure the residual
r and conditional covariance S. Report squared error per pixel,
Q = rᵀ S⁻¹ r / n, L = log det(S) / n and NLL = (Q + L + log(2π))/2.
Verify Q and L separately by subtracting donor terms from the joint
terms. Under a correct conditional mean and covariance the expected
Q is unity. This is a diagnostic scale, not an independence test.

After prediction only, decompose r into clean validation mean
minus prediction and the actual validation noise. Retain the donor
noise in the prediction. Verify the squared and whitened energies
including the signed cross term. A large clean component can reflect
bias, donor noise or fit instability. A large Q alone cannot identify
which covariance term is wrong.

Preserve equal weighting across directions, draws, scenes, disks
within a galaxy, and galaxies. Include every galaxy omission. Report
pooled pixel counts separately from equal-weight summaries. Keep
per-draw details. Report coverage and errors side by side without
fitting a correction. No failure on a development galaxy authorizes
another tuning round on these sources. Next, audit eligibility for
a new independent development cohort using metadata only.
