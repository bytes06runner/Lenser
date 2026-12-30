# D-471 · What can the archived derivatives tell us?

**One decisive test proposed.** [Design awaiting approval](P6_D471_primitive_plan.md)
· [Saved evidence and ceilings](../generated/P6_D471_execution.md)
· [Independent review](../audits/P6_D471_execution_review.md)
· [Separate transparent design](P6_D471_transparent_plan.md).

The original [readiness failure](../generated/P6_D471_readiness.md) and
[unresolved backward diagnostic](P6_D471_backward.md) stand. Both are
closed. This is a read-only analysis of their summaries. No tensors
regenerated, derivatives evaluated, detector modified or readiness
decision reopened. There is no localization result.

## What the records actually identify

The [receipt comparison](../generated/P6_D471_execution.md) shows the
same container digest, T4 type, Torch package, CUDA build target and
cuDNN version code. Only the backward device result records the Torch
source revision. The [runner](../../scripts/s3_d471_backward.py#L44-L75)
reads `torch.version.cuda`, not the installed driver or loaded CUDA
runtime patch. Neither receipt identifies the driver, exact loaded
library hashes, plan handle, actual engine, knob settings, workspace by
operation, per-call numerical notes, pointer alignment or reduction order.
The local service logs inspected had no per-execution descriptor trace.

The [recorder](../../src/lenser/d471_backward.py#L80-L106) writes
a network node list named `plan`. After each forward convolution it
queries the backend selector. The returned Mkldnn and Cudnn labels
are predictions of dispatch for those arguments. There is **no trace of
the dispatched backward engine**. The [isolated derivative calls](../../src/lenser/d471_backward.py#L197-L218)
use shared CPU operands and request input and parameter gradients
where applicable. The reported [bias summands](../generated/P6_D471_backward.md)
cannot reconstitute a spatial derivative. Even a matching container
cannot recover the original execution or its operands.

## Pinned implementation and vendor evidence

Use the source revision in the [backward receipt](../../results/kaggle/p6_s3_d471_backward/v1/results.json).
The following is a conditional source trace, not observed library calls.

1. The [precision context](../../src/lenser/d471_spatial.py#L316-L335)
   requests deterministic operations, benchmark off, autocast off and
   IEEE FP32 for the CUDA convolution. [ATen backward selection][dispatch]
   reads the context and reselects the backend with backward enabled.
   On the cuDNN path [ConvShared][shared] handles contiguity and requests
   backward-data (dX) and backward-filter (dW) separately. [Bias][bias]
   falls back to a reduction over batch and the spatial axes if missing.
   A bias discrepancy is weak evidence about either convolution plan.
2. The [API switch][switch] normally selects the [graph path][paths].
   The launcher inherits the environment and records no readback of
   that switch. The alternate [legacy deterministic path][legacy]
   requests its default algorithm and, for FP32 without TF32, FMA math.
   Even its [data][legacydata] and [filter][legacyfilter] defaults are
   not evidence of use. The graph path and legacy API version are
   separate from the installed library version.
3. On the graph path, [scalar mapping][types], [parameters][params]
   and [convolution descriptor][precision] imply a FLOAT compute request
   for the FP32 tensors, cross-correlation and the given padding.
   [Filtering][filter] removes candidates marked nondeterministic under
   determinism, input down-conversion, and tensor-core candidates for
   float when TF32 is disabled. The predicate does not explicitly ban
   every reduced-reduction or transform note. Nothing here identifies
   the actual precision of every intermediate.
4. [Cache keys][key] include operation and alignment. A [cache hit,
   heuristic list or fallback][select] may supply a candidate. [Plan
   construction][try] can skip or reject candidates. Only [execution][exec]
   binds the plan to the variant pack. Listing candidates or profiling
   an operation by name cannot select the successful call retrospectively.
5. NVIDIA describes the [engine][engine] as a group of kernels and
   supplies [numerical notes][notes] including reduced precision
   reduction, FFT and Winograd. A noted transform is possible here.
   None is observed. The [release notes][release] and
   [support matrix][support] identify no specific defect for these
   archived calls. Vendor [floating-point examples][fp] explain FMA
   and changed grouping. [PyTorch accuracy guidance][torch] does not
   enable attribution. A direct-reduction bound cannot cover arbitrary
   transformed intermediates. Exact instruction order, accumulator
   widths and partial-reduction trees remain unknown even with an
   engine name.

## Two different tests, two different sets of rows

The [archive reader](../../scripts/s3_d471_plan_evidence.py) groups by
layer, derivative and shared versus native operands. Shared means
identical input tensors and incoming gradient for both devices.
Native means each device's own operands. Native dX is joined to the
unique receiving edge. All conditional counts reconcile. These are
overlapping checks, not independent samples or statistical trials.

* At `decoder_2_2`, dX exceeds the conditional model in both views
  and still meets the original element tolerance. The native edge appears
  at `decoder_2_1.incoming`. The dW and db rows instead fail cross-device
  tolerance while staying inside the direct model. On common inputs
  the local CPU reference comparison has breaches there and the CUDA
  comparison has none. For `decoder_2_0` shared dW both devices have
  reference breaches. A GPU-only attribution would miss this distinction.
* `decoder_2_0` dX and `encoder_3_2` dW illustrate why a large
  error-to-bound ratio does not imply a large absolute error. A tiny
  local scale can produce a large ratio. We lack the location of the
  peak ratio and cannot infer a structural zero from it.
* Across the archived rows the two tests flag disjoint rows. That is
  descriptive. It does not preclude propagation of small differences,
  or explain the other batch. The printed indices and values are
  selected by [absolute discrepancy or tolerance failure][diff], while
  the [conditional calculation][bound] retains a count and peak ratio
  only. In particular, neither printed dX error index for
  `decoder_2_2` is an offending coordinate under the assumptions below.

### Conservative exclusion of displayed indices

Let S be the exact sum of absolute products, r the recorded local
FP64 reference, A the separately computed FP64 sum of absolute products,
k = 2n + 2, u = k·2⁻²⁴ and v = k·2⁻⁵³. Assume the two [direct FP64
contractions][oracle] cover identical terms with ordinary rounding,
no exceptional arithmetic and error bounded by vS/(1−v). The triangle
inequality gives |r| ≤ S/(1−v) and A ≥ (1−2v)S/(1−v).
Hence A ≥ (1−2v)|r|. The registered envelope adds the FP64 allowance,
divides by (1−v) and adds a positive normal-minimum term. Thus a
**strictly smaller** stored absolute residual than

    [u/(1−u)] (1−2v) |r|

rules out that index as an excess. The reader compares exact rational
representations of the stored floats. For the observed lengths the
omitted inflation more than covers rounding in the handful of FP64
bound operations. It checks k ≥ 32 and v < 0.1. This argument assumes
nothing about CUDA summation. An unexcluded index is unknown, never
a confirmed offending location. This deduction changes no gate.

## What would actually add evidence?

The proposed exact-by-construction primitive with live plan evidence
addresses a narrower question. In that
test ordinary direct summation cannot change the answer under any
grouping. The [proposed contract](P6_D471_primitive_plan.md) preserves
both derivative directions and records the actual normalized-error
locations. [Backend logging][log] is optional in the library. The
[pinned frontend][front] can describe plan tags and notes, but its
[logging][frontlog] can be compiled out. Logs cannot replace the live
descriptor and buffer match. The instrumentation gate remains unmet.

Stop here pending approval. If supported capture cannot be established,
do not spend a submission. The stronger engineering alternative is a
separately governed deterministic implementation with an independent
numerical oracle, subject to the [cost and correctness gates](P6_D471_transparent_plan.md).
No change to the small-halo endpoint or subsequent real-observation
requirement.

[dispatch]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/Convolution.cpp#L1984-L2058
[shared]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/ConvShared.cpp#L584-L635
[bias]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/Convolution.cpp#L2247-L2257
[switch]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/ConvUtils.h#L74-L86
[paths]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v8.cpp#L1259-L1338
[legacy]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v7.cpp#L535-L568
[legacydata]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v7.cpp#L357
[legacyfilter]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v7.cpp#L442
[types]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/cudnn/Types.cpp#L8-L13
[params]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/ConvShared.cpp#L102-L135
[precision]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v8.cpp#L119-L137
[filter]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v8.cpp#L140-L167
[key]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v8.cpp#L169-L220
[select]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v8.cpp#L1029-L1089
[try]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v8.cpp#L955-L982
[exec]: https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v8.cpp#L387-L418
[engine]: https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/api/cudnn-graph-library.html#cudnn-backend-engine-descriptor
[notes]: https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/api/cudnn-graph-library.html#cudnnbackendnumericalnote-t
[release]: https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/release-notes.html#cudnn-9-27-0
[support]: https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/reference/support-matrix.html
[fp]: https://docs.nvidia.com/cuda/archive/13.0.0/floating-point/index.html#dot-product-an-accuracy-example
[torch]: https://docs.pytorch.org/docs/2.11/notes/numerical_accuracy.html
[diff]: ../../src/lenser/d471_backward.py#L46-L59
[bound]: ../../src/lenser/d471_backward.py#L230-L238
[oracle]: ../../src/lenser/d471_adjoint.py#L163-L183
[log]: https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/reference/troubleshooting.html#error-reporting-and-api-logging
[front]: https://github.com/NVIDIA/cudnn-frontend/blob/b8c0656e6f6c84fc194f4d57329b55d609eff596/include/cudnn_frontend_ExecutionPlan.h#L71-L85
[frontlog]: https://github.com/NVIDIA/cudnn-frontend/blob/b8c0656e6f6c84fc194f4d57329b55d609eff596/include/cudnn_frontend_Logging.h#L42-L64
