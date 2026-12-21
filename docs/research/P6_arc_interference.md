# D-373 · Does the recurring error resemble a halo response?

[Signed control mismatch](P6_arc_bias_transfer.md) · [Paired maps](P6_arc_response.md)

[Erler et al.](https://arxiv.org/abs/1809.06446) constrain contaminant
and signal responses separately in astronomical matched filters. Their
cluster application does not establish performance for subhalos.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) illustrate the
sensitivity of a lensing candidate to source reconstruction. Here
the test is whether a recurring direction can safely be removed
without a signal constraint. Trial scores are correlated. Euclidean
overlap is a diagnostic, with no likelihood or optimality claim.

## Fixed before replay

Join every development control and separately fitted injection in
D-361 wide_cubic to D-372 by galaxy, site and stream. Check the
ordered grid, control digest and native mean mismatch. D-372 supplies
the opposite fit's smooth mismatch y in the native control bank,
relative to the central trial. Append the missing zero at the front.
This is simulator information. Hold y fixed across the pair.

Compare these operations on complete score maps v.

- Unchanged.
- Subtract y from both. The paired response cancels the subtraction
  exactly by construction. Check that identity. This cannot show
  safety for an estimated amplitude.
- Project. Remove y times the least-squares slope of v on y after
  subtracting each vector's central value.
- Sensitivity only. Estimate the slope after removing each vector's
  full grid mean instead. Still subtract the central-zero y so the
  central trial is unchanged. This tests dependence on the metric.

No strength search. Reject undefined slopes. Compute signed cosine
and squared overlap in both metrics for the direct injected term s
and paired score difference p. Also compare s to the smooth injected
term in its own bank. Replay p as s plus changes in smooth mismatch,
noise projection and negative half template energy. Each projected
response uses the same linear map as the scores. Trial coordinates
are shared, filters can change. Squared overlap measures relative
contrast energy removed, with no conversion to lost physical light.

Use the D-361 screen against unchanged scores separately per operation.
Every control maximum must stay level or fall. For every injection whose
disk center is within the inherited tolerance require a strictly closer
winner and no loss of signed direct or paired response at the nearest
trial. Fixed subtraction leaves the direct term unchanged. Check nearest
rank and margin to the strongest rival, including for the responses.
Keep the center in each search. A central nearest trial is protected
mechanically. Flag it. Use machine precision ties, count tied winners
as failures of strict improvement and reject ambiguous nearest targets.
Report all disks, with location used only for evaluation. No independence
claim across offsets, disks or streams. A failed screen bars promotion.
Even a pass would require an image-only error estimate and separate
development galaxies. No holdout access or changes to the detector.

## Reading the replay

[Generated tables](../generated/P6_arc_interference.md) · [Review](../audits/P6_arc_interference_review.md)

The gap between the nearest trial and the strongest rival narrowed
in every nearby comparison under each correction. It stayed negative.
The identity of the strongest rival can change, so a narrower gap
can coexist with a more distant winner. Equal subtraction also
raised some control peaks. Estimating amplitude instead protected
the control maxima here but reduced signed responses and the count
of winners inside the existing tolerance. Both projection metrics
gave the same screen decisions in aggregate. The energy fractions
depend on which metric is used.

The tolerance, rival gap and response-only wins are additional
descriptions after replay. The screen above is unchanged. Nearby
disks come from a subset of the galaxies. The archived control and
injected score maps use separate fits in common trial coordinates.
No physical light loss, false-positive rate, detection probability
or new localization success follows from this exercise.

## Reproduction

Use the [thread limits](../HANDOFF.md) and full repository history.
The producer ran at d2111d0 with the output absent. The archive was
committed at ba78e4d. Recheck it with the expanded report at 1a18891
or later. Run only the report command with the archive present.

```sh
.venv/bin/python scripts/s3_arc_interference.py
.venv/bin/python scripts/s3_arc_interference.py --report
```

## Proposed next check

D-374 should distinguish wrong amplitude from wrong pattern. Adapt
the [D-364 feasibility test](../decisions.md) to the new signed
control mismatch. For each nearby pair, test whether any nonnegative
multiple of the fixed D-372 direction subtracted equally from both
maps can give a unique nearest winner without raising the paired
control peak. Check partial through full subtraction separately.
Then intersect all nearby requirements with every control constraint.
Record incompatible rival bounds and decompose those contrasts into
smooth mismatch, direct response, noise and template cost. Revisit
the physical model if even per-pair amplitudes cannot work. Treat
feasibility as a diagnostic only. Do not select or deploy a weight.
