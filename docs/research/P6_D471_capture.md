# D-471 · Decision on live cuDNN capture

**NO-GO. Close the registered primitive without a submission.** The exact
hosted build lacks verified support for the required observer. This is
a failure to establish a prerequisite. It says nothing about whether
cuDNN computed a wrong derivative. Historical [readiness failed](../generated/P6_D471_readiness.md)
and [attribution remains unresolved](P6_D471_backward.md). Both batches
stay closed.

From [440be5d](https://github.com/bytes06runner/Lenser/tree/440be5d)
· [Registered capture requirements](P6_D471_primitive_plan.md#link-each-output-to-the-executing-plan)
· [Earlier evidence](P6_D471_execution.md)
· [Independent review](../audits/P6_D471_capture_review.md)
· [Joint budget](../generated/P6_D471_budget.md).

## What the exact build would have to show

| Required evidence | What the review established | Decision |
|---|---|---|
| Hosted build identity and toolchain | The [receipts](../generated/P6_D471_execution.md) identify the same private image digest, GPU type, wheel, CUDA build target and cuDNN version. Only the backward result records the Torch revision. The public build search did not match this digest to a manifest with the required headers, dynamic entry points and loaded libraries. | Unverified |
| Permission and compatible observer | The SDK has public queries. No reviewed evidence demonstrates permission and a working live observer on that exact hosted build. | Unverified |
| Executed plan and buffers | Neither receipt nor the retained service logs link each live plan to the operation graph, engine settings, variant tensor IDs, actual storage, attempts, statuses and synchronized completion. | Missing |

### Image and provenance

The [readiness receipt](../../results/p6/s3_d471_readiness_v1.json)
and [backward receipt](../../results/p6/s3_d471_backward_v1.json)
supply the return image field. Compare `results.returned.docker_image`
to the [pinned policy](../../configs/p6_s3_d471_backward_v1.yaml).
The review compared the digest suffix against public tag names via
`git ls-remote --tags https://github.com/Kaggle/docker-python.git`
and checked [published releases](https://github.com/Kaggle/docker-python/releases).
The [public GPU release examined](https://github.com/Kaggle/docker-python/releases/tag/v174-GPU-151618ddd491958a87b4badd21e5e9fb646f408ad4582dcdde1c331f53864d71)
has a different digest. Tag names can change and do not enumerate
every private build. No inference of image nonexistence follows.

Kaggle's [publishing script](https://github.com/Kaggle/docker-python/blob/f8720c5cce950e1111503a9a15cde5bf9d2393aa/push#L26-L28)
explains the namespace. Its [recipe](https://github.com/Kaggle/docker-python/blob/f8720c5cce950e1111503a9a15cde5bf9d2393aa/Dockerfile.tmpl#L1-L14)
inherits a base runtime, includes [build tools](https://github.com/Kaggle/docker-python/blob/f8720c5cce950e1111503a9a15cde5bf9d2393aa/Dockerfile.tmpl#L48-L58)
and describes [image markers and mounted driver libraries](https://github.com/Kaggle/docker-python/blob/f8720c5cce950e1111503a9a15cde5bf9d2393aa/Dockerfile.tmpl#L162-L173).
The saved Lenser and Torch revisions cannot identify that image recipe
or the runtime-mounted driver. The [SDK terms](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/reference/eula.html)
and [platform terms](https://www.kaggle.com/terms) are separate.
No specific permission for the proposed observer was established.
This review makes no finding that the platform bans such use.

### Why ordinary logs would leave the question open

At the [pinned call site](https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v8.cpp#L387-L418),
the expected x, y and w roles are dX, G and W for the input gradient
and X, G and dW for the weight gradient. The [candidate loop](https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/aten/src/ATen/native/cudnn/Conv_v8.cpp#L955-L982)
can continue after failure. A successful outer call cannot exclude
extra attempts. The archive's `plan` lists network operations.

NVIDIA's [Execute](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/api/cudnn-graph-library.html#cudnnbackendexecute)
takes a finalized plan and a variant pack. [Attribute queries](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/api/cudnn-graph-library.html#cudnnbackendgetattribute)
need valid handles and typed results. [Error callbacks](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/api/cudnn-graph-library.html#cudnnsetcallback)
and [API logging](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.27.0/reference/troubleshooting.html#error-reporting-and-api-logging)
can supply messages, pointers and statuses. Even a pointer can be
reused. The evidence would need to tie each call to the lifetime,
offset, layout and byte commitment of the actual tensors. The
[Torch observer](https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/torch/csrc/profiler/standalone/execution_trace_observer.cpp#L422-L488)
records operator and storage information. The reviewed [CUPTI domains](https://docs.nvidia.com/cupti/13.0.0/api/group__CUPTI__CALLBACK__API.html)
also fail to establish that complete binding. Even a later trace would
describe its own calls and could leave internal summation order unknown.

The precondition requires affirmative evidence **before** submission.
No exploratory launch, instrumentation code, primitive oracle, mock,
fallback, resubmission or new readiness check follows.

## What the separate transparent design could cost

The [registered design](P6_D471_transparent_plan.md) fixes how each
product and sum rounds. The [joint ledger](../generated/P6_D471_budget.md)
uses the original proposal, charges the entire prior reservations
and makes the proposed cost test a conditional debit only. No budget
was spent by this review. Remaining project budget is distinct from
current platform availability.

Let A be allocated cards, R learned passes, S mean seconds per full
update, N updates per pass, B the card-hour allowance outside learning,
C the CPU-only overhead, I protected images and P their effective
wall seconds per image after scheduling. Count each GPU session against
both ledgers. With no overlap credit and R protected passes too,

- card-hours = B + A × R × N × S / 3600
- CPU wall hours = C + card-hours / A + R × I × P / 3600.

This assumes constant allocation across subsequent sessions. Mixed
allocations require a separate debit per session. Use the full projected
reservation where it exceeds the measured work. Include future separately
approved readiness, compile time, transfers, verification, scoring,
monitoring and unused reservations within the overhead or add their
excess. Include all learners, both extra reverse passes on the affected
trajectories, full optimizer and synchronization in S. Charge generation,
bank scans and reference checks. Include every attempted protected fit
and both fine banks in P. The full repeat row tests sensitivity to replay
scope. Repeated overhead beyond the allowance adds further cost.

The [illustrations](../generated/P6_D471_budget.md#illustrative-joint-costs-after-the-hypothetical-charge)
straddle the break-even points. Slower training can exhaust card time
even when CPU time fits. Slower protected fitting can exhaust CPU time
even when card time fits. A full repeat of the faster example breaches
both balances under the earlier dual allocation. The [cold Paired step
and projection timings](../generated/P6_D471_readiness.md#time-and-resources)
cannot estimate sustained custom arithmetic or protected fit cost.
The [Mac crop timing](../generated/P6_D471_mac_audit.md#resource-check)
predates the complete guard. No reliable upper runtime bound exists.
A padded product tensor would also require substantial device memory.
Stream tree partials and measure device peak separately from host memory
and scratch, including packages, receipts, checkpoints and failure logs.

There is an independent accuracy risk. With the same supplied gradient,
both devices agree within tolerance but [some stored weight changes](../generated/P6_D471_budget.md#existing-optimizer-evidence)
miss the ideal reference. Rounded weight storage can affect a small
difference. The comparison alone does not isolate that cause. Keep
both update checks. Faster or identical convolutions cannot clear them.

## One feasibility test for owner approval only

**Request scope.** Authorize preparation, independent review, registration
and at most one private fixed-algebra cost test of the transparent
`decoder_2_0` filter gradient (dW). No such code or inputs exist from this
review. This is a different calculation from the closed cuDNN proposal.
It needs no access to cuDNN plans. The [shape](../generated/P6_D471_budget.md#reservations-and-workload)
comes from the last skip concatenation in the [model](../../src/lenser/d471_spatial.py#L24-L47)
and the saved parameter size. This high-resolution convolution has a
long reduction at every weight on every reverse pass. It could rule out
an unaffordable implementation without building the network. It accounts
for only part of the work.

1. Before any execution, separately freeze the exact build, licence and
   dependency checks, arithmetic source and compiler flags, independent
   index map, fresh deterministic algebra recipe, byte commitments,
   timing script, cancellation mechanism and review. No historical
   tensors, scientific draws, network, optimizer or data attachments.
   Require original [numerical rules](P6_D471_transparent_plan.md#independent-prerequisites-before-any-use)
   for this operation. Reject any unverified prerequisite.
2. Use one committed full-size dense operand pair with distinct channels
   and signed, bounded dyadic products. Include small fixed control
   blocks for edge padding, cancellation, ties and underflow. Require an
   independent exact sum and FP64 reference, a scalar emulator of the
   specified FP32 tree, CPU/GPU bit equality to that tree and repeat
   equality. Require the original elementwise cross-device and reference
   tolerances. Check all destinations, finiteness, unchanged operands
   and generated instructions. Report any rounding differences against
   the exact result separately. Stop on any failed check.
3. One active T4, charge up to two allocated, one CPU worker, 4 GB scratch.
   Keep a single 900 s ceiling from issuance including queue, setup,
   verification, timing, evidence export and shutdown. Follow the
   [queue controls](P6_D471_backward.md#resource-and-scientific-boundaries) from issuance.
   Start cancellation by 200 s if still queued and verify before 300 s. Budget cancellation
   time inside the overall deadline too. No submission without control
   of those limits. No retry or device substitution.
4. Use the correctness and replay calls as the only warmup. Then time
   one fixed block of 32 serial full-size calls on preallocated device
   buffers. Synchronize at both boundaries. Include all streamed tree
   stages and launches. Record elapsed wall time, device events, checks
   on all outputs, cold/setup time, memory, scratch and actual allocation
   separately. Preserve each output in a preallocated slot for
   verification after timing. No selective exclusion or timing sweep.
5. Use the [dual allocation, single pass row](../generated/P6_D471_budget.md#conditional-ceilings-after-the-hypothetical-charge)
   for the planned serial schedule. If mean synchronized time per call
   reaches the exact training wall allowance divided by reverse passes,
   reject this schedule as a conservative screen. Use the unrounded
   formula. Sustaining that time would exhaust the training allowance
   on dW alone. One block cannot establish a sustained lower bound or
   rule out other implementations. A lower time leaves the remaining
   operations unpriced. It cannot qualify the full implementation.
   Missing evidence or a timeout ends the test as inconclusive.

**Stop after this decision.** No automatic next experiment. Full graph
accuracy, independent review, conservative all-in cost, separately
approved readiness and separate training approval remain necessary.
Preserve every [scientific decision rule](../generated/P6_D471_design.md).
The target remains blind small-halo localization at fixed false-alarm
rate and positional tolerance. Real-image injections on unseen,
rights-cleared observations and independently supported real lenses
remain distinct later validations. The v3 holdout stays sealed.
