# D-471 · Proposed single convolution backward test

**Design registration only. No execution approval.** Base `bd9fb7c`,
tag `d471-primitive-plan-v1`. [Policy](../../configs/p6_s3_d471_primitive_plan_v1.yaml)
· [Archived evidence](P6_D471_execution.md) · [Exactness and budget](../generated/P6_D471_execution.md#prospective-arithmetic-only).

## Decision this can change

Can ordinary reordering of exact binary32 products explain **every** returned
input derivative on a fresh, directly representable convolution?
The null requires equality to the exact result at every dX element.
One nonzero discrepancy in a fully identified call falsifies that model
for that call. Equality leaves the actual kernel arithmetic undetermined.
Neither outcome assigns a historical cause or establishes a remedy.

Selection uses the archived results and is frozen before fresh inputs.
Choose `decoder_2_2` by the earliest flagged isolated input derivative
in reverse graph order. It has both a data-derivative bound concern
and separate filter and bias parity concerns. One operation observes
these at the same geometry. No selection by worst ratio or outcome.

## Locked primitive and fresh operands

Use one CPU call and one CUDA call to the
[pinned schema](https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/native_functions.yaml#L1724)
with arguments `G,X,W,[16],[1,1],[1,1],[1,1],False,[0,0],1,[True,True,True]`.
These calls comprise one paired test. No forward model, autograd
trajectory, warm-up, tuner, alternate algorithm, replay or other layer.
Use contiguous FP32 NCHW for X and the incoming derivative G, shape
(32,16,56,56), OIHW for W, shape (16,16,3,3). Use the [pinned
environment](../../configs/p6_s3_d471_backward_v1.yaml) including image,
package locks, deterministic settings, no autocast, TF32 or benchmark.
Inherit only the platform, dependency, precision, tolerance and resource
fields. Never load the old inputs, seeds, hashes, network or launcher.
This deliberately fixes layout for the prospective call. Historical
pointer alignments, cache state and full strides are unknown.

No random draws. For each tensor T, use the consecutive bytes of
SHAKE256 of ASCII `lenser/d471/primitive/plan/v1/` followed by its
case-sensitive name X, G or W. Decode successive unsigned little-endian
16-bit words in row-major order, one word u per entry. Integer numerators
are u mod 3 for X, (u mod 127) − 63 for G and
(1 − 2 × (u mod 2)) × (1 + floor(u/2) mod 1023) for W.
Use the following zero-based overrides in order.

* Set X[2] to numerator 1 across all channels in the patch centred
  at (26,29) with row and column offsets −1 through 1. Copy X[2] to X[3].
  Zero G in lanes 0 and 1. Set G[:,0] to zero.
* Set G[0,1,0,0] to 37 and G[1,2,27,28] to −53. Their off-support
  dX entries have identically zero products. Zero G[2] and G[3],
  then set G[2,0,26,29] to 61 and G[3,0,26,29] to −61.
  Thus filter-output channel 0 and its bias sum cancel exactly.
  The remaining lanes exercise dense signed arithmetic on other channels.
* Scale X, W and G by exact powers of two with exponents −4, −13
  and −18 respectively. Reject byte, support, finite-value or range drift.
  Before any device access require nonconstant asymmetric filters,
  positive absolute-product sums for every dW tap and db in output
  channel 0 (distinguish structural zeros), and at least one nonzero
  entry from dense lanes for each derivative. Stop on failure. No redraw.

With offsets i,j in {−1,0,1}, outside values zero and the centred
filter convention (store taps at [i+1,j+1]), the integer reference
before rescaling is

    dX[n,c,r,s] = sum(o,i,j) W[o,c,i,j] G[n,o,r−i,s−j]
    dW[o,c,i,j] = sum(n,r,s) G[n,o,r,s] X[n,c,r+i,s+j]
    db[o]       = sum(n,r,s) G[n,o,r,s]

Use signed int64 for all operations. The respective powers of two
are −31, −22 and −18. The [worst absolute sums](../generated/P6_D471_execution.md#prospective-arithmetic-only)
are strictly below the binary32 precision limit. Each direct product,
each partial sum for **any** parenthesization and each final value is
exactly representable. Nonzero magnitudes are normal and far from
overflow. Direct fused multiply-adds also remain exact. This argument
does not bound a transform, rescaling with intermediate rounding, or a
different precision. Treat signed zeros as equal and preserve raw bits.

Require an independent implementation using integer scatter from each
output site versus integer gather at each destination, with distinct
index logic. Compare **all** outputs and absolute product sums exactly
and verify the integer inner-product identities for X and W. Check
impulse footprints including the padded corner by hand-derived slices.
No Torch, convolution API or floating reduction in either oracle.
Require CPU primitive equality before CUDA. Commit both generators,
oracle implementations, raw input and oracle commitments, byte order,
container policy, observer source and independent review in a new
implementation tag after approval and before submission. Any discrepancy
blocks the sole probe. The proposal generates no tensors.

## Link each output to the executing plan

Use a fresh process with one worker and one stream. Enable
[API logging](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/reference/troubleshooting.html#error-reporting-and-api-logging)
before loading the runtime (`CUDNN_LOGLEVEL_DBG=3`, private
`CUDNN_LOGDEST_DBG`). Request frontend info and a separate private
frontend log. No assumption that the installed build emits it.
Preserve a sequence ID, process, thread, stream, device, invocation
window and synchronized success. Record driver, CUDA runtime and
build versions separately, actual library versions and binary hashes,
device capability, relevant environment overrides, deterministic and
precision readbacks. Reject drift, unavailable required instrumentation
or a different backend. No forced engine.

Require a job-local, pass-through observer at the public
[`cudnnBackendExecute` boundary](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/api/cudnn-graph-library.html#cudnnbackendexecute)
in the test process only. Capture finalized descriptors synchronously
while valid, use [public attribute queries](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/api/cudnn-graph-library.html#cudnnbackendgetattribute)
and forward the original unmodified call exactly once. No changes to
the installed wheel, library, tensors, return status or workspace.
**Instrumentability is a blocking precondition.** A test-process-only
pass-through wrapper using the public cuDNN ABI is a candidate. Before
submission require documented platform permission and licences, a
matching image manifest and wheel/library evidence for the required
public headers, compiler and dynamic entry points. Independently review
an existing compatible trace or documented working observer establishing
live plan and typed descriptor access for that build. Confirm against
the image's public build records or an already authorized identical
environment. This capability is unverified. Mock traces may check the
parser but cannot establish live binding. If support cannot be verified
beforehand, keep the submission blocked. No separate trial, process
attachment, private library inspection or device preflight run.
A reconstructed graph, profiler kernel name or frontend log alone
cannot replace the executed plan.

* Track descriptor creation, type, attribute assignment, finalization
  and destruction by handle and generation. Require a single
  backward-data operation or a single backward-filter operation per
  corresponding plan. Verify identity by operation-specific tensor roles
  and the [typed descriptors](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/api/cudnn-graph-library.html#cudnn-backend-operation-convolution-backward-data-descriptor).
  At each execution query plan → engine config → engine → operation
  graph, actual operation type, mode, strides, padding, dilation,
  dimensions, tensor strides, data and compute types, alignments,
  alpha and beta (require 1 and 0), global index, knobs, numerical
  and behavior notes, workspace and descriptor lifetimes. Distinguish
  an empty successful query from unavailable metadata. Retain plan
  serialization digest if supported. Serialization and frontend logging
  are optional. Log the status, typed value, requested and returned
  counts for every required field. Require success and exact cardinality
  against the pinned schema, including one descriptor per link, one
  operation, all three UIDs and corresponding pointers, and complete
  lists for knobs and both note types. Preserve zero-length lists.
  Rejected builds and skipped candidates are separate from executions.
  Any failed or extra execution invalidates the capture even if a later
  fallback succeeds. Unknown descriptor types or omitted records stop it.
* Bind variant-pack UIDs to exact tensor roles and buffers using the
  [pinned mapping](https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v8.cpp#L387-L417).
  For dX require x=dX, y=G, w=W. For dW require x=X, y=G, w=dW.
  Require an unambiguous address, offset, lifetime and layout match to
  the hashed tensors. Stop on an unaccounted copy. Retain failed statuses
  and require exactly one successful execution in each direction, a
  successful stream synchronization, unchanged input bytes and finite
  outputs. Bias is a separate reduction. Never assign it a plan by
  association. An engine ID or name cannot reveal its reduction tree.
* Save the entire operands and outputs, integer references and
  absolute sums. Include signed differences, sign changes, exact and
  original tolerance failures, and full conditional flags by coordinate.
  Keep separate flat and multidimensional argmax records for absolute
  error, normalized tolerance and conditional ratio, lowest flat tie.
  Use the historical [conditional formula](../../src/lenser/d471_backward.py#L230-L238)
  with exact rescaled absolute sums. Archive all failure paths. Keep
  raw pointers and logs private, publish only stable pseudonyms, hashes
  and reviewed descriptor fields.

## Interpretation and stop

Missing telemetry, inconsistent references, unexpected status, unsupported
configuration or resource overrun leaves the test inconclusive. Preserve
any partial evidence and stop. On valid capture, compare CUDA dX with
the exact integer oracle rescaled to FP32. Report whether a nonzero
mismatch exists, its support and magnitude. A nonzero value on an
all-zero-product site is especially informative. Report dW and db as
secondary controls regardless of outcome. They cannot substitute for dX.
Retain the original CPU/GPU and reference tolerances and all failures
separately. An exactness failure below the old tolerance still rejects
the direct-only hypothesis. A positive transform note characterizes
the engine. Absence of a note cannot identify its summation order.

One private submission maximum subject to separate written approval.
Charge the [entire cap](../generated/P6_D471_execution.md#prospective-arithmetic-only),
including all allocated cards and setup from issuance. Use the original
queue supervision, intervene by 200 s if queued and confirm cancellation
before 300 s. No retries, fallback or superseding jobs. Stop after this
test whatever the answer. Neither readiness nor science can pass here.
No data attachments, galaxy draws, optimizer, historical replay or v3.
Preserve the [licence and package rules](../data_cards.md#d-471--readiness).
