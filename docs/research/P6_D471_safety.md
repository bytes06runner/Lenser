# D-471 · A separate numerical guard for the frozen detector

## Question and scope

Can the caller stop a failed fit before constructing the nuisance
operators while leaving the frozen detector's valid answers intact?
The [original stop](../audits/P6_D471_numerics_review.md) and its
[record](../../results/p6/s3_d471_numerics_v1.json) remain in force
as historical evidence. This is a prospective engineering check using
new algebra controls. It estimates neither the incidence of failures
on galaxy images nor any localization improvement.

The [policy](../../configs/p6_s3_d471_safety_v1.yaml) pins the parent
commit, archived failures, control roster, numerical stack and time
limit. The [runner](../../scripts/s3_d471_safety.py) checks the tag,
tracked sources including the scoring pin, package versions and clean
tree, and publishes a new result exclusively. The inherited seed
identifies the proposal. No random calls, image files, fixture execution,
model training, GPU or scientific sampling are part of this check.

## Numerical boundary

The [guard](../../src/lenser/d471_safety.py) uses private bindings for
the original measurement path. The original sources, objects and module
globals are never patched. In private copies, each arithmetic expression
and function result passes through a check which returns the very same
object. In-place updates receive a readback. Removing these observers
must restore the original parsed function. The guard checks completed
arrays before use and skips reading uninitialized allocation buffers.
The small address check covers neighbour offsets and the flattened
source-grid index before the validity mask. Sparse checks include stored
values, normal equations, accessible triangular factors, solved
coefficients, residuals, norms, all moments and score branches.
Masked arrays are refused. External libraries and compiled interpolation
kernels are checked at their visible boundaries. Internal registers,
unexposed work buffers and hardware floating-point flags are outside
the guarantee.

Require every actual least-squares return to report success with a
recognized positive termination status. Require success and zero status
for bounded minimization. Validate trial parameters and callbacks,
raw solver arrays, dimensions, feasible parameter bounds and available
diagnostics. Reconcile the ordered log with the initialization, both
component histories and both null summaries. Empty component histories
are valid only when no such attempt was made. Preserve both null
digests and feed the original initial solution to the detector.

For optimizer coordinates y, gradient g and scaled bounds l and h,
the projected step is y − clip(y − g, l, h). An infinite g at a fixed
coordinate can give an exactly zero projected step. Finite y and g can
also overflow during subtraction. Check the raw pair and difference
before clipping, then the projected displacement and norm. Positive
infinity is legal solely for unbounded source-node upper limits and
their bound representations. Preserve all finite detector arithmetic,
including the original solve tolerances. See the [solver references
and earlier rounding analysis](P6_D471_numerics.md).

## Prospective comparison

- The [control code](../../src/lenser/d471_safety_controls.py) runs
  genuine SciPy optimizers on fixed convex systems with distinct
  Jacobian entries. Compare unguarded and guarded parameter arrays,
  derivatives, termination, counts and diagnostics by exact fingerprint.
- Separately use an indexed matrix, periodic columns and controlled
  optimizer returns. The callbacks and downstream projections are real.
  Costs select no extra components, equal or strictly worse discards,
  partial retention and all attempts. Continued and initial solutions
  differ deliberately. The reference uses the original code objects
  with only solver globals rebound. Check solver inputs and options,
  outputs, recorded diagnostics, joint and null summaries, moments,
  mass maps, bank reductions and leader sets exactly. Require one
  operator entry per valid path. Unit checks also cover ties and
  rejection of incomplete field banks.
- On the branch with an accepted component and an equal-cost discard
  in each plane, corrupt one optimizer call at a time. The independent
  roster covers exhaustion, inconsistent status and success, infeasible
  returns, bad trials, nonfinite residuals, parameters, derivatives,
  costs and optimality, truncated discarded fits, fixed-coordinate
  gradients and nonzero nulls. Every failure must match the expected
  call, stage and reason, leave the attempted fit marked unsuccessful
  and enter operators zero times. Require the complete historical
  failure-name set. These are new tests of the same failure modes.
- The [unit tests](../../tests/test_d471_safety.py) include finite
  operands producing hidden overflow, malformed histories, sparse
  failures, forged pass flags and refusal to overwrite. During
  development a small valid component path and convex controls served
  as unit checks. The registered batch is an engineering regression
  check on known failure modes, with no claim of statistical independence.
- Record matrix multiplication warnings separately as in the
  [fixed reference](../generated/P6_D471_numerics.md). Check their
  materialized results directly. Every unexpected warning, nonfinite
  numerical result, check mismatch, missing case, timeout or incomplete
  run vetoes advancement. Expected deliberate failures must be caught
  at their prescribed stage. Preserve partial evidence and stop.

## Decision boundary

Even a pass permits only a proposal for the [original bounded
comparison](P6_D471.md#approval-and-sequence). No certification of GPU
parity, cost, data eligibility, source independence or historical fits.
Keep both cancelled jobs and both earlier fixture protocols closed.
Require owner approval before further execution. V3 remains sealed.
The independent observational validation requirements stand.
