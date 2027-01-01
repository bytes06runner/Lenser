# D-475 · Independent review and receipt audit

**Decision — NO-GO.** The authorized work is closed. No recovery test.
Use the [resource and control table](../generated/P6_D475.md) for all
measurements. The [earlier stop](P6_D474_review.md) stays unchanged.

## Prospective checks

Separate reviewers examined physics and numerical checks, resource
accounting and worker supervision, and provenance and isolation. They
approved the bounded engineering attempt only. These were separate
automated reviews, without external expert sign-off. They used public
inputs and static code. Preliminary private shell receipts were checked
by the operator separately, including the warning trace digest, negative
exit, corrected child identities, successful shell exit and aggregate
offline time before consumption.

|Scope|Evidence and decision|
|---|---|
|Registration|Startup tag `d475-startup-v1` at `a9a9b97`, [receipt](../../results/p6/s3_d475_start_v1.json) at `32601cc`. Physical tag `d475-physical-v1` at `9001a57` before the [attempt](../../results/p6/s3_d475_cpu_v1.json) at `1f97985`. Each tag and main matched remotely before its use.|
|Environment|The deliberate missing-root child returned the recorded Astropy warning. The [bootstrap](../../scripts/s3_d475_env.py) checked separate writable home, temporary, configuration, cache and compiler paths. Clean controller and worker probes matched their cold receipts. No new warning exception.|
|History|The offline inventory initially looked for a private raw record in Git. The corrected check requires the failure in its committed redacted review. Both passes were charged. The [manifest](../../configs/p6_s3_d475_manifest_v1.json) reproduced and the [additive split](../../configs/p6_s3_d475_split_v1.yaml) passed the registry check. Previous reservations and recorded hashes remain excluded.|
|Rights|The installed version and licence notice hashes matched the [local assessment](../data_cards.md#d-475--isolated-physical-check). No third-party images, external weights or new redistribution rights. The check covers the permitted recorded history only.|
|Blind path|The worker tree matched the cold projection. The renderer changed only its own source address. Workers received anonymous crops in digest order with distinct processes and private directories. Separation is enforced by reviewed code under a single account. There is no adversarial operating-system sandbox.|

## Independent post-run checks

The original physics reviewer was interrupted after prelaunch approval.
A separate reviewer completed the public physics review. The resource
and provenance reviewers independently checked the timeout and ledger.
The [reader](../../scripts/s3_d475_report.py) and [independent tests](../../tests/test_d475_archive.py)
check the [review receipt](../../results/p6/s3_d475_review_v1.json).
No new simulation, scoring or truth join occurred during the review.

- **Physics.** The public flags and maxima meet the frozen signed
  deflection, zero-amplitude, unit-flux, grid, optical and sampling
  requirements on the excluded circular controls. Recomputing sky
  electrons per pixel plus read variance from the registered observation
  agrees with the public variance. Code checks paired shot allocation
  and analytic marginals. These checks share the adopted cosmology and
  optical assumptions. They do not validate a telescope or a population.
- **Serial evidence.** The public histories show successful fits and
  agreement of the reported replay winners. The private reader also
  compared each worker message and checkpoint, reconstructed both
  planes' reductions from saved moments and checked the redacted
  representation. It read no image arrays, partner identities or
  injection records. The public file alone cannot reproduce the private
  moment arithmetic. The scalar check shares fitted moments with the
  production path and does not independently fit the lens.
- **Timing.** The [watchdog](../../scripts/s3_d475_cpu.py) measured the
  live span before checking for a completed output. Adding the controller
  setup to concurrent launch, staging and waiting exceeds the exact
  integer bound. The earlier floor is smaller. The partial record has
  no accepted job or committed timestamp. The concurrent processes
  were killed and reaped in cleanup. Neither completion timing nor
  an individual worker bottleneck is identifiable. The serial trace
  cannot stand in for the missing swapped-worker comparison.
- **Cost.** The monotonic intervals reconcile through receipt
  acknowledgement. The complete reservations remain charged. Sampled
  memory, peak sums, observed scratch plus stored allowance and CPU
  accounting are inside their limits up to termination. Snapshots can
  miss transients. No evidence establishes end-to-end cost for
  noncircular morphologies, solver tails, full verification, storage
  at completion or sustained operation.

The [scientific screen](../research/P6_D472_screen.md) remains blocked.
No claim about localization, false alarms, comparative performance or
real lenses follows. No repeat or acceptance based on rounding.

## Manuscript review

The independent claims review flagged the treatment of the clean
abstention gate, numerical underflow, planned sample restrictions,
composition of CDM predictions and post hoc findings. The
[corrected evidence key](../generated/P6_D475_evidence.md) marks the
inapplicable clean test and separates the aggregate risk statistic
from class refusals. The [secondary index](../../scripts/s3_d475_index.py)
transcribes the archived CDM refusal denominators for the residual
networks from the original review. These are secondary evidence only.
It also checks the binomial upper tail with integer arithmetic and
separates planned subset omissions from nonfinite results. No private
predictions were needed.

The [draft](../research/P6_D475_outline.md) keeps post hoc interpretations
out of the abstract. It names the single architecture in the retraining
diagnosis and identifies the approximate signal model. The repaired
historical export repeated the visible aggregate counts. Earlier
individual verdicts were unavailable. Human verification, asset
clearance and anonymous submission checks remain outstanding.
