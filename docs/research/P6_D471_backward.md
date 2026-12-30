# D-471 · Single-use backward diagnostic

[Failed readiness check](../generated/P6_D471_readiness.md) ·
[Fixed policy](../../configs/p6_s3_d471_backward_v1.yaml) ·
[Reference](../../src/lenser/d471_adjoint.py) ·
[Diagnostic](../../src/lenser/d471_backward.py)

Scope from `78b01a1`. Freeze these files at `d471-backward-v1` before
measurement. This is an instrumented comparison of derivative arithmetic
on fresh numbers. It does not open another readiness attempt. The old
receipt lacks operands, so the exact historical cause cannot be recovered
by inspection or inferred uniquely from a new example.

## Implementation evidence

Read the official [numerical accuracy note](https://docs.pytorch.org/docs/2.11/notes/numerical_accuracy.html)
and [reproducibility note](https://docs.pytorch.org/docs/2.11/notes/randomness.html).
Finite sums depend on grouping. Deterministic kernels on a given system
can differ across systems. The [cuDNN guidance](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/developer/misc.html)
also limits repeatability to particular routines and hardware. This
motivates the comparison but explains no particular difference by itself.

The PyTorch release used by the original private job resolves to
`70d99e998b4955e0049d13a98d77ae1b14db1f45`. Verify the runtime build
before collecting CUDA evidence. Primary source inspection covered

* [Convolution dispatch](https://github.com/pytorch/pytorch/blob/v2.11.0/aten/src/ATen/native/Convolution.cpp#L2047-L2058)
  and [the separate bias sum](https://github.com/pytorch/pytorch/blob/v2.11.0/aten/src/ATen/native/Convolution.cpp#L2247-L2257).
  The cuDNN path requests input and kernel derivatives. A missing
  bias derivative is reduced over batch and image axes. The
  [oneDNN path](https://github.com/pytorch/pytorch/blob/v2.11.0/aten/src/ATen/native/mkldnn/Conv.cpp#L944-L966)
  can compute weights and bias together.
* [cuDNN engine filtering](https://github.com/pytorch/pytorch/blob/v2.11.0/aten/src/ATen/native/cudnn/Conv_v8.cpp#L143-L169),
  [CUDA maximum pooling](https://github.com/pytorch/pytorch/blob/v2.11.0/aten/src/ATen/native/cuda/DilatedMaxPool2d.cu#L120-L138)
  and [bilinear interpolation](https://github.com/pytorch/pytorch/blob/v2.11.0/torch/nn/functional.py#L4867-L4879).
  Deterministic non-CPU interpolation takes the
  [indexed decomposition](https://github.com/pytorch/pytorch/blob/v2.11.0/torch/_decomp/decompositions.py#L4056-L4095).
  A recorded backend selection does not reveal the internal summation tree.
* [AdamW](https://github.com/pytorch/pytorch/blob/v2.11.0/torch/optim/adamw.py)
  uses decoupled decay and the [single-tensor Adam path](https://github.com/pytorch/pytorch/blob/v2.11.0/torch/optim/adam.py#L405-L547)
  with fusion and foreach disabled. At the first step the real-arithmetic
  change is −lr × (decay × weight + g / (|g| + epsilon)). Near zero the
  normalized term can amplify a small input discrepancy. Test this
  against the measured change and a separate identical-gradient update.

## Fixed procedure

Use one bounded Mac sanity check and, if its integrity checks pass,
one CPU/CUDA comparison on the original pinned Kaggle environment.
The Mac alone cannot test these two backends. It has a different Torch
release. Derive seeds from the first unsigned big-endian word of
SHA-256 of `lenser/d471/backward/v1/` plus the platform key. PCG64
produces integer patterns and dyadic fan-in scaled disposable coefficients.
Targets are rounded offsets on the frozen coordinate grid. The geometry
bytes alone are reused. Check all array commitments. No previous batch,
science input, renderer, bank, trained parameters, holdout or training loop.

1. Trace the original U-Net graph in grad mode. Require the traced and
   direct forward results to match. Keep deterministic FP32 without
   autocast or TF32, the Paired loss, detached nominations, alternate
   gradients and one discarded AdamW update. Record the native ReLU
   masks, pool indices, graph inputs and derivatives. Start an additional
   backward calculation with the same captured CPU logit derivative
   on both devices. No alternate parameter step enters the comparison.
2. Compute independent full CPU FP64 forward and reverse paths using
   explicit shifts, small matrix products, row-major first maxima,
   interpolation weights and their transposes and split/add skip paths.
   Use the independently differentiated loss. Propagate the shared
   CPU derivative separately through the FP64 graph. Check the loss
   again against each device's own logits.
3. Cut each operation out of the graph. Reapply it to identical CPU
   operands and incoming derivatives on both devices. Also compute
   direct FP64 reductions on each device's captured operands. Compare
   input, weight and bias derivatives. Sum independently predicted
   contributions at skip junctions. The data input needs no derivative.
   For each native parameter, split the signed gap at its selected index
   into operand effect (difference of direct references) and the residual
   difference of the two local reductions. Compare both AdamW moments,
   step and final parameters with the FP64 result and with identical
   supplied gradients.
4. Preserve the old per-element test |other − reference| ≤ 1e−8 +
   1e−6 |reference|, CPU as cross-device reference. Discrete choices
   must agree exactly. Report both the earliest bit-level numerical
   difference and earliest tolerance failure in each direction using
   recorded graph order and its reverse. Derivatives of one operation
   are peers. Traverse weights before biases for witness selection only.
   Within a tensor select the largest absolute discrepancy among
   violations, or the overall maximum when none violate, first flat tie.
   Save the operand vectors of the first failing native and shared
   parameter reductions for independent accurate summation. Record
   coordinate, direction, size, sign changes and optimizer effect.

## Interpretation fixed before measurement

For direct, normally rounded products and sums of n terms, report a
conservative diagnostic envelope using γ(k,u) = ku/(1−ku), k = 2n+2,
unit roundoffs 2⁻²⁴ and 2⁻⁵³ and the FP64 sum of absolute products
inflated for its own error. Include a small normal-minimum allowance.
The envelope covers a direct reduction model only. For interpolation
and AdamW the corresponding operation-count scales are screening
diagnostics. Unknown transformed algorithms can invalidate such an
explanation. These scales never change the original pass rule.

* Stop before a device run on any local integrity failure, unresolved
  local numerical excess, incorrect copy or failed loss reference.
* A defect needs a demonstrably wrong primitive on matching operands
  with a verified reference and a specific implementation error. An
  envelope miss alone does not identify a defect.
* Attribute a fresh discrepancy to expected rounding only if parity
  failures reproduce, an identical-operand reduction at the first
  failing parameter operation reproduces the gap, independently summed
  witnesses support the local error model, switches and nominations
  agree, all integrity and diagnostic bounds hold and the observed
  optimizer effect is accounted for. Require agreement of the reviewers.
* Otherwise report unresolved and stop. In particular, a switch change,
  shared-gradient optimizer mismatch, excess or missing evidence blocks
  a simple accumulation explanation. A measured trace is no pass.

## Resource and scientific boundaries

Local bound 270 s, one thread. Use the original installation locks,
[licence record](../data_cards.md#d-471--readiness) and private
[deployment policy](P6_D471_readiness.md#external-supervision-and-decision).
One submission only, maximum 900 s including queue and setup under the
internal cap. Start queue supervision at issuance. Poll every 10 s,
intervene by 200 s if still queued and verify cancellation before
300 s. One visible T4, at most two allocated, one worker, 4 GB scratch.
Charge the full cap against the [previous balance](../generated/P6_D471_readiness.md).
No retries, threshold changes, training, screening, real imagery or
holdout. Unchanged blind localization, false-alarm and independent
observational gates. Separate owner approval remains mandatory.

## Outcome after registration

**UNRESOLVED. Stop.** [Measured trace](../generated/P6_D471_backward.md)
· [Independent review](../audits/P6_D471_backward_review.md).
The earlier [readiness failure](../generated/P6_D471_readiness.md)
stands. The comparison below concerns only the new fixed patterns.

* **Forward.** Normalization by division gives the earliest recorded
  numerical difference. The initial encoder convolution is the first
  tensor outside tolerance. Supply identical local operands and the
  first breach moves to `encoder_0_2`. Both devices agree with the
  reference on activation masks and pool indices. They nominate the
  same positions.
* **Backward.** The derivative at the scores differs within tolerance.
  The head weight derivative also stays within tolerance. Its peer
  `head.bias` fails. The discrepancy survives both supplying a shared
  score derivative and isolating the operation on identical operands.
  The [saved sum](../generated/P6_D471_backward.md)
  shows the input difference contributes little. Adding in flat order
  reproduces the native CPU value. This identifies the local reduction
  as the main source of that gap. It does not identify either kernel's
  internal ordering. The native bias update agrees exactly.
* **Limits of attribution.** In reverse graph order, the isolated
  input derivative of `decoder_2_2` already exceeds the conditional
  model on CUDA. The derivative received at `decoder_2_1` also exceeds
  it. These tests concern overlapping arrays. The cross-device tolerance
  can still hold where the conditional scale is much smaller. A kernel
  that transforms the convolution before reducing could have a different
  scale. Backend dispatch alone cannot identify such an algorithm.
  Neither a primitive error nor a complete rounding explanation follows.
* **Update.** The largest step difference occurs in a different layer.
  Evaluating the first-step formula on each measured small gradient
  recovers nearly all of this difference. Identical supplied gradients
  yield cross-device steps within tolerance. Both devices still differ
  from the ideal FP64 step on some coordinates. A stored change computed
  by subtracting FP32 weights and the ideal real-valued step are distinct
  quantities. Agreement across devices alone cannot certify accuracy.

The veto in the [registered rule](#interpretation-fixed-before-measurement)
applies. No correction, revised threshold, new readiness check or further
run is justified. Attributing the unexplained derivatives would require
independent evidence of the actual convolution algorithm, its arithmetic
and the operands at the excess coordinates. The archive records backend
families and summary errors there. It saves complete summands only for
the selected parameter reductions. The earlier batch lacks those
witnesses entirely. Leave both closed. No result about halo recovery,
false alarms or real galaxies follows.
