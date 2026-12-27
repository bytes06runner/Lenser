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

## Findings

[Paired coverage and donor agreement](../generated/P6_arc_correspondence.md#paired-coverage)
show negligible off-grid loss. Padding left every disk's coverage
count unchanged. Switching to the simulator's smooth mapping
changed which disks cleared the rule. In particular it restored
coverage on the original failure while removing support elsewhere.
On the subset where both mappings give a unique, supported partner,
the exact donor usually changes. Inspect the displacement and
unsupported counts alongside that fraction. A telescope blurs
neighboring pixels together, and a best pixel is a summary of a
footprint. Disagreement is evidence of sensitivity to geometry.
It cannot tell us that every different pairing is physically wrong.

[Error accounting](../generated/P6_arc_correspondence.md#prediction-error)
also flags the predictive model. Even on controls, squared residuals
in the model's uncertainty units are far larger than expected.
Error relative to the clean validation image dominates both total
energies. This term includes noise from the donor and the lens fit.
Validation noise alone cannot explain the discrepancy. Sharing
detail reduces the log determinant slightly relative to separate
detail, but increases Q by much more. Its worse log score survives
every single-galaxy omission. Its small average squared-error
advantage changes sign under omission.

The supplied rays were never used to refit or rescore the image.
Grid boundaries did not explain the coverage failures on these folds.
We did not test whether padding changes refitted predictions.
It leaves the causal link between geometry and prediction unresolved.
A biased prediction, underestimated covariance and inaccurate ray
mapping can coexist. The smooth reference omits the injected halo
and even the controls depend on the simulator. No halo search,
signal-retention measurement or promotion.

The [inventory](../generated/P6_arc_source_inventory.md) closes this
roster to method selection. Start with the [independence gate](P6_D435_plan.md).
If an independent cohort becomes available, test geometry before
changing the amount of source detail.

## Reproduce

For verification with tracked files use full history through
a5dc412 and the generated reports in this checkout. The inventory
reads pinned development and training metadata only.

```sh
.venv/bin/python scripts/s3_arc_correspondence_report.py | diff -u docs/generated/P6_arc_correspondence.md -
.venv/bin/python scripts/s3_arc_source_inventory.py | diff -u docs/generated/P6_arc_source_inventory.md -
.venv/bin/python -m pytest -q tests/test_arc_correspondence.py
```

Optional replay needs the same local simulation inputs as
[D-433](P6_arc_detail.md#reproduce). Use a separate clean
checkout of e6f48bf before the D-434 archives were committed.
Run batches sequentially. The producer refuses to overwrite results.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
for batch in 0 1 2 3
do
    .venv/bin/python scripts/s3_arc_correspondence.py "$batch" || exit 1
done
```

For the additional native ray check use the same environment
and simulation inputs with the later verification code at b297f58.

```sh
.venv/bin/python -W error::RuntimeWarning scripts/s3_arc_correspondence_check.py
```
