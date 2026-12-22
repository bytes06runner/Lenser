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
