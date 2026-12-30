# D-471 · Separate transparent arithmetic design

**Paper design only.** Registration `d471-transparent-plan-v1`, base
`bd9fb7c`. [Design parameters](../../configs/p6_s3_d471_transparent_plan_v1.yaml)
· [Cost arithmetic](../generated/P6_D471_execution.md#prospective-arithmetic-only)
· [Original proposal](P6_D471.md). This is a prospective implementation
study. It cannot replace the [failed parity test](../generated/P6_D471_readiness.md).
No code execution, additional device budget, scientific authorization
or alternate winning method is part of this registration.

## Preferred alternative

Treat the execution of the same mathematical map as an explicit part of
the method. Implement the convolution and its adjoint with a public,
fixed association of FP32 operations on CPU and CUDA. Keep the original
U-Net, loss, detached nominations, interpolation, determinism and AdamW
settings. Use the same implementation for Disk, Rival, Swapped and
Paired. Guarded stays frozen with its numerical rejection guard.

For forward, dX and dW assign each destination its own reduction.
Traverse channel and kernel offsets in increasing lexicographic order
for forward and dX, and batch, row and column for dW and db. Include
zero padding, add bias after the forward reduction. Multiply and add
separately with round-to-nearest-even, no contraction, no fast math,
gradual underflow, no TF32, no atomics or precision-changing transforms.
A fixed adjacent-pair binary tree over the ordered terms, padded with
zeros to the next power of two, specifies grouping independently of
tile size. A streamed tree may carry partials between tiles only at
those same nodes. Record compilation flags, generated instruction
checks for our own code and floating-point state. The
[CUDA intrinsics](https://docs.nvidia.com/cuda/archive/13.0.0/cuda-math-api/cuda_math_api/group__CUDA__MATH__INTRINSIC__SINGLE.html)
and [contraction guidance](https://docs.nvidia.com/cuda/archive/13.0.0/floating-point/index.html#controlling-fused-multiply-add)
describe separate rounding. A compiler setting alone cannot certify it.

This changes evaluation order and may change the learned trajectory.
It could eliminate cross-device differences in these reductions,
including the bias sum. It cannot repair earlier differences in
normalization, guarantee accurate gradients, or establish improved
localization. A common inaccurate result is still unacceptable.

## Resource estimate

The [table](../generated/P6_D471_execution.md#prospective-arithmetic-only)
uses the original training and evaluation counts. For each padded
convolution the direct multiply count is batch × output area × input
channels × output channels × kernel area. Reverse requires the input
and filter contractions except for the unrequested image gradient.
Include both extra gradient passes on Paired and Swapped. Treat the
full padded multiply count as a workload model. Tree padding, bias
sums, loss, optimizer, transfers, synchronizations, reference checks,
replay, image generation and fitting also cost time. Do not materialize
the full patch-by-coefficient tensor.

The maximum mean time per learned step is remaining card seconds
after the nontraining allowance, divided by allocated cards and learned
steps. The required product rate assumes this entire interval can be
used. The CPU-only column shows a marginal ceiling. Use the joint column
for the displayed schedule, debiting all GPU session wall time as well
as separate CPU work. The difference between rows reflects the number
of cards charged per wall second. A larger apparent CPU margin after a
probe in a different allocation scenario does not create credit.
Each row assumes that card count for every subsequent session.
Mixed allocations require a session-by-session ledger.

No end-to-end cost is established. [Cold step timings](../generated/P6_D471_readiness.md#time-and-resources)
cannot predict sustained production speed. A conservative upper estimate
must include installation, compilation, full protected fits, serial and
parallel limits, bank scans, scoring, replay, monitoring, scratch and any
unused reservation. No removing checks, examples or competitors to fit.
The planned throughput and protected fit costs are unverified. There is
no basis to schedule this implementation within the remaining budget.

## Independent prerequisites before any use

* Obtain separate approval and freeze the implementation, builds,
  compiler flags, trace collection, new algebra commitments, precision
  and stopping policy before any execution. Verify provenance and
  redistribution rights. No replays of closed inputs.
* Independent index and arithmetic reviewers must compare forward,
  dX, dW and bias to integer-exact controls, bilinear and transpose
  identities, and an independent scalar FP32 tree emulator with
  specified rounding. Check clipping at edges, channel order, ties,
  structural zeros, signed cancellation, small normal and subnormal
  terms, finite values and adjoint identities. Require bitwise tree
  agreement and bitwise same-platform replay. Preserve independent
  FP64 references and the original elementwise thresholds for both
  cross-device and reference checks. Stop on any unresolved discrepancy.
* Require exact routes, masks and selected sites, unchanged sampling,
  skip sums, independent loss gradients, alternate-gradient isolation,
  both AdamW moments, ideal and stored updates and final weights. Gate
  the full graph, including normalization and interpolation differences.
  A passing convolution alone cannot qualify this candidate.
* Require independent cost and safety approval, then separately approved
  readiness and training under the original resource caps, lineage,
  rights, deduplication, leakage and blind freeze rules. Each stage
  must pass prospectively. No branch switches based on test scores.

## Single backend assessment

A pinned single backend could support a narrower within-platform study
of the effect of Paired supervision. It would require the same complete
reference checks, deterministic replay and full cost accounting for
every learner. It still cannot satisfy the existing cross-device gate
by itself. It does not solve the unexplained reference errors, and is
excluded as an alternative path to approval here. Its training step
ceiling is the same for a given allocation and workload. Saved timings
do not establish a speed-up.

## Scientific boundary

Keep the [original operating rules](../generated/P6_D471_design.md),
both physical baselines, final checkpoint rule, all paired challenges,
alarm and localization bounds, target lift, worst-cutoff comparisons,
failure handling and simultaneous uncertainty. No threshold, seed,
sample size, candidate or endpoint changes. The sole scientific target
is improved blind localization at the specified false-alarm cap and
distance. Even a synthetic pass would require separate rights-cleared
unseen Hubble or Webb sources with controlled injections, followed by
independently evidenced real lenses where available. No credit toward
real groups, no v3 access and no observational claim.
