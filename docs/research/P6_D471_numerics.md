# D-471 · Fixed arithmetic and failure propagation

## Scope before execution

[Owner-requested prerequisite](../../configs/p6_s3_d471_numerics_v1.yaml)
after [Mac parity](../generated/P6_D471_mac_audit.md) at `9a8004a`.
Run the frozen control batch once at `d471-fixed-algebra-v1` on
the Mac stack. No training, observation, reserved input, simulated
scene, stochastic call or reuse of the closed fixtures. The only
historical numerical evidence read is the public warning summary.
The original solver and all decision thresholds stay fixed.

**Decision.** Require arithmetic and failure propagation together.
Any failed control stops advancement. Do not launch a new GPU job,
draw a science sample or claim a performance comparison on failure.
A pass would allow only prospective device and resource checks. The
owner's conditional full-screen approval requires all original gates,
including independent sign-off.

## Independent calculation

[Fixed panel](../../src/lenser/d471_numerics.py). Recover expression
locations from the archived warning log summary and verify them against
the registered files. Check the native subpixel basis in both angular
widths (the rigid fit uses seven columns), both axes, joint and contiguous
refit products, gradients, squared norms, projected residuals and final
bias, centre and robust variance contractions. Exercise every retained
rank from empty through the largest possible joint Jacobian width.
Construct a known orthonormal basis using signed Walsh columns on a
subset of pixels. Separate columns for each mass and position in
the final reduction. This covers contraction classes and dimensions.
The old optimizer states, ranks and operand bytes are unavailable.

Compare every output of float64 matrix multiplication with scalar
Python multiplication accumulated with `math.fsum` outside BLAS. On the
bounded integer and binary-fraction projection path require exact equality.
The Walsh entries have magnitude one sixteenth on their support. Each
projection uses two such factors. With bounded integer inputs the
absolute partial sums of the scaled products stay below the exact
integer limit for binary64. Require exact agreement also on zero fields.

Elsewhere compare componentwise against the sum of absolute products
times γ(2n+2), where γ(k) = ku/(1-ku), u = 2⁻⁵³ and n is the inner
dimension. This budgets a rounded multiply and add per term plus
reference rounding under ordinary finite binary64 arithmetic. It avoids
dividing by an almost cancelled sum. Test each contraction on its own
actual inputs. Also apply the existing score tolerances, positivity,
decision sign and tied leader checks to the fixed moment reductions.
Check operands, products, scalar references, derived arrays and normalized
outputs for NaN and either infinity. Preserve matrix warnings separately.
A correct fixed result with a warning cannot certify prior optimizer
iterations or internal machine instructions.

## Fit controls

[Status probe](../../src/lenser/d471_status.py) uses small fixed convex
problems and the installed SciPy solvers. Obtain real success and
budget-exhausted codes. Least squares expects a positive status,
L-BFGS-B expects zero. Position each termination code in otherwise valid
synthetic return records. Cover initial fits, first and last attempted
components on both planes, both null solves and a nonzero null amplitude.
An empty component list means no attempt. Include it as a valid control.
The detector-plane control is auxiliary but the solver executes it,
so [rule seven](P6_D471.md#L348-L355) still requires reporting
any failed attempt. Even a candidate later discarded must be accounted for.

Independently inject NaN and signed infinities into the objective,
solution or Jacobian of a successful result at the optimizer return
boundary. Use the unchanged refit return handler. An instrumented stop
at the very first operator construction in the unchanged
[acceptance path](../../src/lenser/arc_null.py#L48-L55) records whether
the control passed that predicate. It never calculates a sky prediction.
Require invalid inputs to stop before that call and valid controls to
reach it. An injected fault is a test of the caller, never evidence that
an optimizer emitted that fault in a real fit.

## Software references

- [SciPy least squares termination](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html)
  and [bounded minimization](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-lbfgsb.html).
  Verify the installed release conventions directly in the control batch.
- [NumPy issue 29820](https://github.com/numpy/numpy/issues/29820)
  records a similar macOS symptom on another version. It supplies no
  diagnosis of these historical operations.
- [Python scalar summation](https://docs.python.org/3.13/library/math.html#math.fsum).
  The reference sums rounded products and has finite precision
  for arbitrary real numbers.
