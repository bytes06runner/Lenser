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
