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

## Interpretation

[Results and individual omissions](../generated/P6_arc_directional_risk.md) · [Independent checks](../audits/P6_arc_directional_risk_review.md)

The quoted variance ranks positively against opposite-exposure error
and conditional expected error in every galaxy and order, including
the omissions. The advantage over the measurement-only reference
changes sign. Ranking after normalizing by that reference is also
inconsistent. The incremental warning criterion therefore fails.
The measurement-only reference shares the full fitted filter. It is
a control for directional amplitude, not a separately fitted detector.

For the complete galaxy means the quoted variance exceeds fresh
noise variance but falls below expected squared error. Both directions
survive the omissions. The projected mean mismatch accounts for the
difference. Observed opposite-exposure errors also exceed the quote
on average in each galaxy and order, but one omission reverses this
comparison. A single global scale adjustment would ignore substantial
differences between regions. We made no such adjustment.

The smooth mismatch is persistent in expectation **at a fixed fit**.
Its sign and location may change under a different fit. Nothing here
establishes that it can be subtracted from an image without removing
a halo. These ratios concern squared errors in linear contrasts,
not positions, detection probabilities or physical brightness.

## Reproduction

The producer at e25b2bb requires a separate clean checkout without
its output, the development assets and [thread settings](../HANDOFF.md).
The report at 90c0dc0 rechecks the existing archive and its parent
chain. The descriptive omission table also gives the squared mismatch
share of expected error and the held share of noise.

```sh
.venv/bin/python scripts/s3_arc_directional_risk.py
.venv/bin/python scripts/s3_arc_directional_risk_report.py
```

## Proposed D-372 · Does the signed mismatch survive a different fit?

Begin with the existing D-366, D-367 and D-371 archives. The D-367
native mean-input projections in each fixed bank contain both fits
on the same simulator mean. Replay the matching D-371 bias first.
For each fixed bank compare the signed projected mismatch under the
other fit with the native one. Keep the bank, pixel order and offsets
fixed. Separate the shared signed mean from the half difference and
check energy closure. Report the change in squared bias from using the
other fit's projected mean error as a hypothetical correction relative
to zero correction. Retain the fresh noise floor and compare both
directions, all regions, equal-disk galaxy summaries and omissions.
Specify numerical ties, missing cases and routing before calculation.

This diagnostic uses simulator truth. It is deliberately different
from using an observed second exposure as a correction, which could
subtract the same halo twice. If signed mismatch fails to transfer,
do not try to learn a common subtraction. If it transfers, test
signal preservation with the archived paired injection responses
before proposing any image-only correction. Keep the holdout sealed.
