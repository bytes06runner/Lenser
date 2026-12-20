# Which errors resemble a halo at a fixed location?

[Signed contributions](../generated/P6_arc_fixed.md) · [Independent checks](../audits/P6_arc_fixed_review.md)

## What changes relative to the earlier comparisons?

[He et al.](https://arxiv.org/abs/2202.10191) and
[Nightingale et al.](https://arxiv.org/abs/2209.10566) found that
changing the main lens can change which substructures appear credible.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) show a related risk
from source modeling in a cluster lens. [Minor](https://arxiv.org/abs/2408.11090)
shows why pixel integration matters. The observing setups differ.
These are reasons to check each assumption on the same images.

[D-284](../generated/P6_arc_isolate.md) used rectangles and a contrast
between selected locations. Here D-317 holds each original [D-307
disk](../generated/P6_arc_partner_patch.md) and template fixed and asks
what produces its score. The image model uses distorted regions of a
single simulated exposure. Each exposure gets its own exterior fit.
A control and an injection at the same stream share standardized
noise draws. Shot amplitude depends on expected brightness. The
streams are repeated measurements on the same galaxies.

The scripts process every original disk. The table highlights earlier
recurring control winners and sites close to the injection under the
original tolerance. Their selection used these images and the known
positions. The projections are retrospective diagnostics. Comparing
scores across disks would change their masks and fits.

## Accounting

Use the original target template after subtracting the response of
the exterior and the selected partner. Solve the original conditional
covariance against this template to get a pixel direction. Keep this
direction and the template cost fixed. For each intervention subtract
the exterior prediction and then the predicted contribution from
the partner residual. Project the smooth mean, injected difference
and realized noise through that same linear map. Their projections
plus signed cost reproduce the score. Only the reference reproduces
the actual D-307 detector. Target noise and noise propagated through
other pixels are displayed separately. Refitting the nonlinear lens
would change those coefficients.

Compare fixed inferred geometry with fixed supplied rays so removing
lens uncertainty is a separate step. Keep fitted translation, noise
proxy, source grid and donor IDs. Refit signed light in each case.
Change source smoothing and optical integration separately. Projected
rays approximate the supplied field in the existing angular basis
at fixed isothermal slope. Differences from this projection are not
an estimate of optimization error.

The padded comparison additionally uses the known simulated source.
Restore the fitted translation to evaluate continuous light at its
original physical coordinates. Compare the signed target error from
the inferred versus supplied mapping. Then repeat the mapping contrast
after light reconstruction. Their difference includes grid effects,
regularization and compensation by the reconstructed source. This is
an interaction in the diagnostic, not a unique causal attribution.
For weights u and v on the same pixels, the conditional noise variance
of the contrast is the sum of (u − v)² times the pixel variance.
This excludes uncertainty in selecting the weights and sites.

## What survived the substitutions?

At the recurring control, neither stream has a matched partner.
The signed smooth error in the original score exceeds the absolute
net noise term for each mass and stream. Supplying the true lens
with the padded optics changes little for stream A and reduces the
positive contamination in stream B. In both, substantial smooth
error remains. The continuous-source contrast is partly offset when
light is reconstructed. A wrong lens alone cannot explain that peak.
Even with supplied geometry the calculation still uses a finite
brightness grid, a penalty, masks and a noisy exterior fit.

Near the injection, supplying the lens can instead undo a negative
bias or reverse its sign. The source fit can magnify an error in
the mapping. Compare this with D-284, where supplying the geometry
substantially reduced the mismatch of a different patch. Total
mismatch, signed contamination and response to an injection answer
different questions. Finer sampling and padding alone do not remove
the recurring peak. This only checks the assumed simulator optics.

## Can an image-only change help?

[D-318](../generated/P6_arc_curvature.md) follows the earlier
[partner comparison](P6_arc_partner.md). The same exterior fit
determines a local lens expansion, variance proxy, halo templates
and any partner. The intervention changes the predictive calculation
after this fit. The detector never reads the supplied lens, the
injected position or a companion exposure.

- **Light.** [Suyu et al.](https://arxiv.org/abs/astro-ph/0601493)
  compare gradient and curvature regularization. Here if P is the
  grid gradient precision, use PᵀP times tr(P)/tr(PᵀP). This preserves
  its constant null and total precision. It penalizes short scales
  relatively more and long scales less. Matching the trace does not
  hold the effective smoothing or degrees of freedom constant.
- **Lens.** For a centred isothermal ellipsoid with axis ratio q,
  write e = (1 − q)/(1 + q). Its angular density factor is
  √q / √(q² cos²φ + sin²φ), which to first order is 1 + e cos(2φ).
  Divide the fitted quadrupole components by the Einstein radius to
  estimate the ellipticity components. On the fitted annulus remove
  the least-squares projection of that ellipsoid's deflection on the
  current isothermal, shear and angular basis. Convert the remainder
  to counts with the negative fitted source gradient, peak and optics.
  Integrate a standard normal coefficient for this pattern alongside
  the other lens increments. It is an approximate nuisance direction.
  The calculation neither refits a full ellipsoid nor corrects every
  mismatch in angular structure. Orthogonality in deflection space
  can be lost in pixel space.
- **Joint prediction.** Recompute the full exterior response to
  every template and the target covariance, including the partner
  light update when available. At each mass the signed alignment is
  the whitened template dotted with the whitened residual. The score
  subtracts half the squared template norm. A smaller score alone
  may reflect loss of sensitivity. The paired response uses separate
  fits on each image, unlike D-317's fixed-direction signal term.

## Decision and independent calculation

The combined change [failed the development screen](../generated/P6_arc_curvature.md).
The recurring peak fell in each noise stream, yet the nearby paired
response usually fell too. The average target loss worsened on the
other galaxies. At the recurring site, lower predictive loss came with
higher raw count error and higher predictive variance. Do not interpret
it as a uniformly better reconstruction. The separate lens arm lowered
average control loss per galaxy but reversed the paired response on
one nearby disk. Keep the original reference and thresholds.

[D-319](../generated/P6_arc_lens_update.md) recomputes the change
with either light prior. Write X for the original exterior design,
P for the joint penalty, W for inverse noise variance, and u for the
new column. Solve (XᵀWX + P)b = XᵀWu. Set r = u − Xb and let
s = 1 / (1 + rᵀWr + bᵀPb). The posterior variance of the extra
amplitude is s. Its mean uses weights sWr on the exterior counts.
For original transfer A and held column v, put g = v − Au. Add
g(sWr)ᵀ to A and sggᵀ to the predictive covariance. This follows by
eliminating the existing coefficients from the joint normal equations.
The partner still updates only the light conditional on the lens.

Attribute the score change to the predicted mean, transferred template
and covariance by averaging increments over all update orders. Subtract
the control changes from the injection changes. Intermediate combinations
are algebraic and need not describe realizable lenses. Separately,
project smooth, signal and noise components through each operator,
including the signed template penalty in the sum. Differences in the
operator across exposures include refitting, mask selection and the
noise proxy. The two decompositions cannot be added together.

## Why the response fell

On the nearby disk of the last galaxy in the [paired breakdown](../generated/P6_arc_lens_update.md),
the same partner pixels enter the two exposures in each stream. Under
each light prior, adding the lens direction changes the fixed-operator
signal term from positive to negative. The change in smooth error moves
the other way. For the original prior the larger negative operational
contribution comes from covariance in stream A and predicted mean in
stream B. The transferred template also matters. This is consistent
with overlap between the nuisance direction and halo information.
Even here the paired response and the signal projection can disagree in
sign. The latter holds the fitted operator fixed. Neither is a physical
loss of light or a detection probability.

The next diagnostic should quantify that overlap directly. On the
same disks compare the residual lens column with the halo templates
and the simulated change, after the exterior and partner adjustments,
in common whitened coordinates. Compare the size of the conditional
signal and its alignment before proposing a constraint. A constraint
that forces every candidate to survive could protect false peaks too.

## Reproduction

At the repository root, the reports read tracked development archives
and verify their recorded producers against Git history.

```sh
.venv/bin/python scripts/s3_arc_fixed_report.py
.venv/bin/python scripts/s3_arc_curvature_report.py
.venv/bin/python scripts/s3_arc_lens_update_report.py
```

For numerical reproduction use a separate clean checkout of the
producing commit for each command with local COSMOS inputs in place.
Keep the existing records. Each numerical destination must be absent.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
# 4c7d373
caffeinate -i .venv/bin/python scripts/s3_arc_fixed.py
# 6d9053a
caffeinate -i .venv/bin/python scripts/s3_arc_curvature.py
# 23981a8
caffeinate -i .venv/bin/python scripts/s3_arc_lens_update.py
```
