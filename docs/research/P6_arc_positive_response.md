# D-411 · How does the brightness constraint change a halo response?

## Cost pilot frozen before calculation

Follow the [build sheet](P6_D411_plan.md) and [D-407](P6_arc_exterior_repeat.md).
Use only its first shard, first record, first fresh pair, first exposure
and first three grid columns in parent order. No location selection.
Check the unmodified Cubic projections over the entire grid. Hold
the positive fit's geometry, variance, peak scale, covariance, and
finite bank fixed. Perturb exterior counts only, with steps ±1 and
±1/2. Compare the signed source-only solve with finite nonnegative
solutions. No holdout or retraining.

For the same quadratic program, solve on the free source coefficients
and pivot coefficients that violate primal or dual feasibility.
[Kim and Park](https://faculty.cc.gatech.edu/~hpark/papers/SISC_082117RR_Kim_Park.pdf)
discuss block principal pivoting for nonnegative least squares.
Independently recompute projected residual gaps from the augmented
design. Stop on an unresolved solve. Check the original constrained
solver on the pilot. Time the fit, perturbations and peak process
memory. Use the pilot for feasibility only.

## Full protocol after the [cost pilot](../generated/P6_arc_positive_cost.md)

Keep both D-407 fresh pairs A and B, both scenes and every disk.
Partition each original shard by alternating sites within it, keeping
paired records in one batch. Run sequential local batches on four
single-threaded workers. No GPU training. No replacement draws or
positions. Abort on changed parent products, unconverged solves or
inconsistent masks. Cache the unperturbed free-face factor. Use
the original pilot steps on every column. Stop after 100 pivot
iterations, on infeasibility or a polished gap above 1e-12. Retain
D-407 numerical equivalence checks at 1e-7 absolute and relative.

### Does the simulated signal weaken?

On each control **after** scoring, add the true clean injected minus
smooth exterior light to the control counts. Keep the control noise
draw and amplitude fixed, including shot noise. No new lens fit or
change in variance. This is a counterfactual measurement requiring
the simulator, distinct from comparing independent fitted scenes.
Use raw hidden signal minus the resulting shift in predicted light.
Compare signed source-only with positive source-only. Also retain the
raw and signed joint residuals. Primary quantity is the norm of the
remaining signal after whitening with the fixed Cubic covariance,
divided by the raw whitened norm. Report aligned signed response
separately to catch changes of direction. Neither is flux or a
detection probability. A larger norm can mean distortion.

For frozen hidden covariance C the source term H K⁻¹ Hᵀ is bounded
above by C as a quadratic form. Check by Cholesky of the difference.
The whitened response error is therefore bounded by the sum of the
square roots of twice the endpoint gaps, divided by the step length.
This also bounds projections onto unit directions. Divide by raw norm
for ratios. Mark a difference within its error plus 1e-7 in the
unnormalized whitened norm unresolved. Give each exposure a row,
use pooled squared norms within disk, weight galaxies equally for a
summary and omit each in turn. Separate nearby from the entire roster.
Report both signs, centered versus one-sided slopes, step halving,
active face changes and the unit response. Check every perturbation's
multiplier and remainder closure and the coefficient energy inequality.
Optimization bounds exclude floating point and finite step errors.

### Does the change help the search?

Compute the template bank without simulator labels first. Keep the
original positive prediction in the residual and the full Cubic
covariance fixed. Change only template transfer. Compare original
signed joint, signed source-only and positive source-only at unit
forward step. Preserve clean held D-407 scores, zero direct noise,
smooth and direct components, exposure mean numerator divided by
root mean energy and the reverse-order check. For each method show
target score, strongest competitor including zero, peak position,
offset, nearest and regional wins, matched control maximum and
paired lift. No truth-selected mixture.

Bound each normalized signed score under optimization error by
twice the combined whitened data norm times the combined template
error divided by the measured combined template norm, with all
exposures scaled by the same root count. This follows by the triangle
inequality for unit vectors. Reject an uncertain denominator and
flag margins within summed errors plus 1e-7. Stop promotion if
controls rise, wins are fragile or depend on a single galaxy.

## Implementation and interpretation

[He et al., section 2.4.2](https://arxiv.org/pdf/2403.16253#page=5)
enforce nonnegative source pixel fluxes and Gaussian amplitudes in
strong lens modelling. This supports the physical motivation for
a constrained light fit. That work models foreground emission too.
It does not predict how the current template should rank candidate
positions. [Nightingale et al.](https://arxiv.org/abs/2209.10566)
give examples of candidate detections sensitive to assumptions
about the lens mass. Use the separate lens switch here to avoid
crediting the source constraint for a change in lens response.
Neither paper supplies a matched benchmark for these disks.

The template for trial j is the raw finite hidden perturbation minus
the corresponding exterior-induced prediction change. The signed
and positive source-only responses share the same exterior counts,
frozen blurred cubic design, normalization, gradient penalty and
variance. The positive response uses both a polished unperturbed
solution and a polished perturbed solution. Score every template
against the original D-407 residual. The optimization bounds apply
conditional on that residual. They do not bound the error of the
galaxy model itself.

For each fixed control let d be the known clean change in hidden
light, and r the same change after subtracting the motion in the
prediction. Whiten both with the same triangular covariance factor.
For an exposure stack, the norm ratio is ‖r‖/‖d‖. The aligned ratio
is dᵀr/(dᵀd). The first can grow even when the second falls. Values
above unity can indicate amplified error. The control probe keeps
noise amplitude fixed. In contrast, the D-407 injected image uses
the same underlying random numbers, with shot amplitude appropriate
to the injected image. Keep the fitted scene contrast separate
from the controlled response probe.

The source energy check uses the full Hessian, including coordinates
fixed at zero. An unperturbed free-face factorization is reused for
the first iteration only. A pivot forces a new factorization. The
full numerical solve uses sparse factors. A dense QR cross-check
on the original augmented design would require excessive memory.
The small solver test compares against both QR and an independent
nonnegative least-squares implementation.

## Reproduction and archive layout

Use a clean checkout of the listed producer before the destination
results exist, with its original local D-307 development assets.
Keep the same environment and thread limits throughout. The report
reads the pinned result files without running an image reconstruction.
The pilot producer is f05b129 and its archive is 752e934. The full
producer is 9adb3c8. Checking out the pilot alone cannot replay the
later batches.

```bash
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
# Pilot checkout only
caffeinate -i .venv/bin/python scripts/s3_arc_positive_pilot.py
# Full producer checkout only
for batch in 0 1 2 3
do
  caffeinate -i .venv/bin/python scripts/s3_arc_positive_response.py "$batch" || exit 1
done
```

Each exposure record contains raw projection components, energy
and observed response. The probe stores raw norm and residual norm
with its projection on the raw unit vector per method. Diagnostics
follow the step order in the provenance. Each step stores gap, pivot
iterations, changed coefficients, active coefficients, norm of the
remainder in hidden counts and the whitened error allowance.
The slope array gives full and half opposite differences, forward
and backward halving differences and centered halving difference.
Per-step vectors and contraction slack are checked during production.
Recomputing them requires replaying the image fit.

## What the [full results](../generated/P6_arc_positive_response.md) support

There is a small change in the recovered direct signal. Giving each
galaxy equal weight, both the norm and the projection onto the original
disturbance decline slightly. The sign of the overall change reverses
when galaxy 40818 is left out. In the nearby subset the pooled norm
falls slightly on each disk. The signal ratios and ranking margins
use different scales and must be interpreted separately. The per-exposure ratios are
conditional on the fixed control geometry and noise. Neither ratio
measures the fraction of actual light lost.

The active coefficients change for many perturbations. The constrained
response differs measurably from the linear approximation, yet the
winning trial or absence of a positive winner is identical in every
paired source-only comparison. The nearest trial never wins. Some
no-halo peaks increase. Preserve the existing detector and stop
short of a held-noise evaluation of this replacement.

Changing whether the fitted lens contributes to template transfer
moves the nearest-versus-rival margin more, including on the nearby
disks and after omitting each galaxy. At 135499/114 the original
joint template leads inside the old radius on both pairs. Both
source-only variants put their leader outside. Removing lens
response therefore has a cost here. This ordered comparison cannot
show that the fitted lens parameters are wrong or that the effect
will carry to new galaxies.

### Replay from committed archives

The [first](../../results/p6/s3_arc_positive_response_v1_0.json),
[second](../../results/p6/s3_arc_positive_response_v1_1.json),
[third](../../results/p6/s3_arc_positive_response_v1_2.json) and
[fourth](../../results/p6/s3_arc_positive_response_v1_3.json) batches
were archived together at dcb52b9. Run these from the project root
and compare stdout with the generated Markdown files.

```bash
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_positive_cost.py
.venv/bin/python scripts/s3_arc_positive_response_report.py
```
