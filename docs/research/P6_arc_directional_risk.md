# D-371 · Can the fitted uncertainty predict opposite-exposure errors?

[D-370 proposal](P6_arc_covariance.md) · [Archived control fits](../generated/P6_arc_fit_noise.md)

## Question and limits

[Levi et al.](https://arxiv.org/abs/1905.11659) distinguish the usefulness
of an uncertainty estimate from its calibration. [Pernot](https://arxiv.org/abs/2309.06240)
explains why average agreement can hide failures conditional on the
inputs. [Tagore and Keeton](https://arxiv.org/abs/1408.6297) distinguish
statistical and systematic effects in lens reconstruction. Here we
separate average error magnitude from ranking across candidate positions,
and persistent mismatch from propagated noise.

The D-307 site list already used both noise streams. Use every fixed
D-370 control disk twice, first freezing the fit from A and evaluating
B, then reversing roles. This is a selected development diagnostic.
The opposite draw is distinct but its selection is not independent.
Never use the evaluation stream to refit that direction. Repeated
regions, reverse orders and offsets sharing pixels and a common center
cannot supply independent sample counts. No detection claims, thresholds
or holdout access.

## Noise law and conditional calculation

The simulator in `scripts/s3_sensitivity.py` adds independent Gaussian
draws after optical integration. Per pixel the noise is
`sqrt(abs(mu)) * shot + sky_sigma * sky`, with both draws standard
normal. Its variance is `abs(mu) + sky_sigma²`. Verify the full images
from their stream keys and hashes, both crops, identical underlying
mean and disjoint ordered exterior E and held H masks. Distinguish the
simulator variance D from variance estimated using fitted light.

For each fitted transfer P, predictive covariance C and raw noncentral
minus central contrast U after exterior subtraction, freeze a = C⁻¹ U.
Work in the linear part of the control score, without template cost.
Measure signed error z = aᵀ(y_H − P y_E) on the opposite exposure.
Recreate the D-366 crossed entry and add the opposite held noise
using the original filter. Check native projections and scores too.
Use the following quantities per offset.

- V = aᵀ C a = aᵀ U is quoted variance. Split it into M, S and L by
  projecting the D-370 measurement, source and lens blocks on the same a.
- b = aᵀ(mu_H − P mu_E) is the projected smooth mean mismatch.
- N = aᵀ D_H a + (Pᵀa)ᵀ D_E (Pᵀa) is the variance of a fresh draw
  at the fixed underlying scene, masks and operator. Verify it against
  the full propagated covariance and check the signs of the two
  realized noise contributions against z.
- Q = b² + N is the conditional expected squared error. This calculation
  does not condition the new draw on a winning location. V describes
  the fit model, whereas Q conditions on the simulator truth. Their
  difference need not be a defect in the inference code.

## Rules fixed before calculation

Report z², Q, N and b² by their means relative to mean V. Report the
shares of V from the three fitted blocks. Average offsets within a disk,
then average disks equally within a galaxy before taking ratios.
Keep orders separate. Report undefined ratios explicitly.

For each disk compare V with z², Q and N via Kendall tau-b with exact
ties. Also compute tau-b using M, holding the filter fixed. This
measurement-only reference keeps the effect of filter amplitude.
For an additional scale check rank V/M against each target divided by M.
Retain exactly zero contrasts in the archive and means. Exclude them
from ranks and per-direction division, report their counts and fail
if a nonzero contrast has nonpositive V or M. Constant ranks or too
few values are undefined. Average disk coefficients equally. Any
undefined disk makes that aggregate undefined. No significance tests.

For each target report separately whether V ranks positively, whether
it beats M and whether the scaled ranking is positive. Require all
galaxy and order means and every single-disk omission to agree for a
consistent direction. Apply the D-366 numerical tie tolerance to these
comparisons and to means of target versus V. Disagreements are mixed.
A target is consistently better ranked only if all ranking checks
are positive. Require this for both observed and expected squared
errors for an incremental warning signal. Noise is a diagnostic only.
Even a pass requires fresh development confirmation. If mixed or
negative, keep the detector unchanged and separate systematic bias
from noise propagation before considering any reweighting. Never
tune weights on these controls.
