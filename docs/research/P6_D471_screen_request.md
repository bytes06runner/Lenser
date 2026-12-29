# D-471 · Proposed synthetic localization experiment

**Awaiting owner approval. No deployment or training authorized.**
The [safety check](../generated/P6_D471_safety.md) qualified a guard
on controlled algebra. The [one-shot protocol](P6_D471.md), [fixed
parameters](../../configs/p6_s3_d471_proposal_v1.yaml), [decision
arithmetic](../generated/P6_D471_design.md) and holdout rules stand.

## What the experiment would test

Can a model learn to ignore the wrong bright spot by looking at a
matched example without a halo during training? If this helps, the
injected halo should win more often on new galaxies while smooth
images stay quiet. At inference the model sees just one anonymous
crop. The control image and true position are unavailable.

| Method | Why include it |
|---|---|
| Guarded, both masses | Frozen physical search over both template masses |
| Guarded, small mass | Tests the effect of searching just the target mass |
| Disk | Standard spatial training using the same network |
| Rival | Penalizes a strong incorrect peak on the injected image |
| Swapped | Uses a matched training schedule with the wrong galaxy's control |
| Paired | Sole candidate. Uses the same galaxy's smooth control to nominate a misleading peak during training |

Use the same initialization, update order and final checkpoint rule
for all learners. Keep both physical searches on the original grid.
Use the separate numerical guard on the frozen calculations, including
the auxiliary fits. Keep the coarse map descriptive. During training
require a measurable difference between paired and swapped gradients
on both trajectories. A failed fit or silent shortcut stops the screen.

## First approval requested

A private, separately registered readiness check only. No scientific
draws. Use fresh deterministic algebra tensors unrelated to any galaxy.
Measure CPU and GPU parity for fixed inputs, logits, loss components,
selected rivals, gradients and an optimizer update. Exercise the actual
training path with disposable weights, including the alternate-gradient
diagnostic and synchronization. Check the protected physics path's CPU
cost separately. Do not infer the time for new galaxy fits from the
[earlier Mac timings](../generated/P6_D471_mac_audit.md) or the tiny
control cases. If no conservative fit projection is possible, stop.

Before submission, freeze the execution image, exact dependencies,
allowed input hashes, parity tests, timing method and stopping limits.
Stay within the [original total budget](P6_D471.md#L391-L399), including
checks, setup, replay and all allocated devices. Set the readiness cap
at the existing fixture time ceiling, charging it to the total.
Cancel a queued job by the owner's five-minute limit and verify
cancellation. No duplicate submissions or automatic platform changes.
No existing job, fixture or control panel may be repeated.

## Separate decision before science

Return actual resource measurements and the remaining budget for
approval. Require independent review of rights, prior exposure, lineage,
split disjointness, duplicate and leakage checks, the registered runner
and the conservative all-in cost before any scientific draw. The current
proposal reserves no new allocation. Freeze all weights before calibration,
then thresholds and blind predictions before matching to truth.

Use the [specified sample sizes](../generated/P6_D471_design.md) with
the [registered decision targets](../../configs/p6_s3_d471_proposal_v1.yaml).
Count every injection. Require every arm to pass the upper false-alarm
bound. Require the candidate to pass the absolute recovery and target
lift bounds. Against every rival require the minimum gain and positive
simultaneous lower bounds on both adverse-cutoff localization and
nearest-site wins. Verify the lift-loss bound against each other learner.
Include failures, ties, paired discordance counts, calibration uncertainty,
runtime, all allocated resources and all specified subgroups. No
replacement candidate, retries, revised seed or tuning on the screen.

A pass could support only the specified synthetic comparison conditional
on these fits. It would leave [real-source qualification, geometry,
unseen Hubble or Webb injection testing and independent real-lens
evidence](P6_D471.md#interpretation-and-mandatory-observational-path)
as separate requirements. No claim about DeepLense, dark matter in
observations or real-world superiority follows from this check.
