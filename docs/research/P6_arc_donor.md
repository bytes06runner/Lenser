# Can an opposite image constrain a reconstruction?

[First pair](../generated/P6_arc_donor.md) · [Repeat](../generated/P6_arc_donor_repeat.md) · [Controls](../generated/P6_arc_donor_control.md)

A source knot can recur in several arcs. A compact lens perturbation
changes the mapping of those arcs differently. We ask whether access
to one more image of the source helps predict a region the fit never
saw. We also ask whether that constraint leaves a distinct residual
from a supplied simulated halo.

[Cyr-Racine, Keeton and Moustakas](https://arxiv.org/abs/1806.07897)
motivate consistency across multiple images in a study of collective
perturbations. [Minor](https://arxiv.org/abs/2408.11090) examines
pixel integration and multiple images in an individual lens.
[Suyu et al.](https://arxiv.org/abs/astro-ph/0601493) give the
regularized source inversion framework. Our conditional experiment
uses these ideas on previously examined Lenser simulations. None of
the papers supplies a performance threshold here.

## What changes from earlier tests?

The [conjugate test](P6_conjugate.md) paired pixels after fitting an
image. The [aperture study](P6_arc_prediction.md) withheld a region
around a supplied location. Its [repeat](../generated/P6_arc_repeat.md)
found high overlap could coexist with poor prediction. D-273 through
D-275 instead isolate the incremental contribution of the opposite
image. The simulator supplies the true smooth lens. Neither the position
of the halo nor the evaluated brightnesses determine the masks.

Use the first development record in D-269 order, then the following
records specified in D-274. Reproduce the parent sampler, hashes,
foreground fit digests and local D-269 components. The D-269 cost
uses the full noisy reconstruction. It never supplies the source,
weights or residuals for the prediction below.

## Geometry and information

Trace a padded, supersampled grid through the smooth lens. Assign
orientation by the sign of the mapping Jacobian. Keep detector pixels
of pure orientation across their whole truncated blur footprint.
Integrate bilinear source basis functions through the pixel response
and blur. At each source node match the smaller total ray weight on
the opposing sides, distributing it proportionally. Apply the D-273
overlap cut and prune to mutual source support. These regions may have
several components. They need not contain the injected position.

Withhold a region and reserve the opposite region as the donor.
Common context omits any pixel sharing a pre-blur cell with either
region. Reverse roles without changing the masks. Compare context
alone with context plus donor on the same target pixels. The fit
never receives target counts. Scale the source basis by the context
peak with a sky floor. Use signed brightness coefficients and the
existing gradient penalty, whose constant mode is anchored by data.
Exterior variances use the sky term and absolute observed counts.
Hold target variance fixed using the context prediction. The sensitivity
arm uses the true smooth mean for both sets of shot variances.

For exterior operator E, target operator P, source precision R and
detector noise covariances N, use

    K = R + Eᵀ N_E⁻¹ E
    A = P K⁻¹ Eᵀ N_E⁻¹
    C = N_P + P K⁻¹ Pᵀ

Score the residual y_P − A y_E with the Gaussian quadratic and log
determinant of C. Compare conditional loss per pixel within each
direction. For the separate known-injection calculation, propagate
the true noiseless difference d through the same frozen linear fit.
Report q = (d_P − A d_E)ᵀ C⁻¹ (d_P − A d_E). An independent check
subtracts the exterior-only penalized cost from the joint minimum.
A change in q can have either sign. It includes changes in uncertainty
and cancellation from fitting the donor. D-269 uses another denominator
and another set of adjustable parameters.

With common fixed noise, swapping target and donor gives the same
change in q by construction. It equals the full penalized cost plus
the context cost minus the costs of adding each region separately.
This identity provides a check, not independent evidence. The ordinary
weights can break that symmetry because the target noise model differs
from the training noise model.

## Result and remaining failure

In every direction in the [paired table](../generated/P6_arc_donor_repeat.md)
the extra region reduced prediction loss on both exposures. The conditional
energy of the known change increased. The effect persisted with smooth
truth for detector variance. It would be misleading to equate that increase
to improved blind recovery. The lens is supplied and no candidate is searched.

The [correspondence control](../generated/P6_arc_donor_control.md)
keeps the same donor observations but shifts their source assignments
as in the earlier conjugate test. That severely worsened control loss
in each direction. This deliberately harsh test can break brightness
compatibility. It cannot distinguish accurate ray matching from a less
specific effect of associating bright regions with bright regions.

Relaxing the source penalty reduced the noise-normalized control error
in every direction. Prediction loss worsened slightly in one direction,
and the known conditional energy fell in every direction. The final
galaxy still had large control errors. A flexible fit can appear safer by
inflating uncertainty or absorbing structure. Do not select the prior
from this exercise.

## Next development gate

Estimate the smooth lens and its uncertainty from context alone on
these same images. Use fixed folds defined independently of the held
pixels. Reselecting masks from a fit to the whole image would leak
information. Propagate the common lens uncertainty in both regions
and compare to the supplied-lens diagnostic. Check a brightness-matched
correspondence disruption and a context-only baseline. Require a
location-blind scan to improve paired recovery at controlled negative
alarms before drawing new galaxies. Keep the D-265 exclusions and the
sealed set unchanged.

## Replay

From the repository root, read the recorded measurements with full
local Git history. The final command also uses the existing COSMOS
files to replay the first pair and check the stored pixel hashes and
numerical results. It writes a local comparison image only.

```sh
.venv/bin/python scripts/s3_arc_donor.py --report
.venv/bin/python scripts/s3_arc_donor_repeat.py --report
.venv/bin/python scripts/s3_arc_donor_control.py --report
.venv/bin/python scripts/s3_arc_donor.py --verify
```
