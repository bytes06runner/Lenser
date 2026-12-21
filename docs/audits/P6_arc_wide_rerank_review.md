# D-375 · Audit of the wide-map error comparison

[Pre-run protocol](../research/P6_D375_plan.md) · [Tables](../generated/P6_arc_wide_rerank.md)

## Verification

A separate reviewer used the Python standard library and the
[D-361 terms](../../results/p6/s3_arc_eligible_v1.json) with the
[D-373 records](../../results/p6/s3_arc_interference_v1.json) without
importing the producer. The independent winners by galaxy, site and
stream, nearest and tolerance counts, off-region misses, increases in
control peaks and shared winners agree. Both calculations found no
winner ties and verified closure of the original scores and vanishing
fixed-rival interactions to numerical precision.

Static review identified a possible change of winner if a small
component discrepancy survived a score tolerance check. The producer
now checks reconstructed peaks and the injected rank, distance and
leading rivals against the archived scores. It requires unique
winners for radius credit and prints per-view flags and grouped
summaries. Re-review confirmed these changes at 917f5c0.

Tests include near ties, cost sign, a zero template, invalid energies,
incorrect control terms, switched rivals, absent radius groups,
missing and reordered streams, D-374 contradictions and closure
errors small enough to pass a simple numerical comparison.

## Scope

Only saved development maps were used. The smooth term contains the
projected no-halo mean under the fitted operator. The direct noise
term includes propagated exterior noise. Removing it leaves the
noise dependence of the fit and templates intact. Controls keep their
own fit and negative template cost. A rise in a control peak is a
screen concern. With no calibrated alarm threshold it cannot be called
a false detection. Deleting simulated terms cannot qualify as a method
available from an observed image. These selected regions do not
establish a population effect.

## Replay

At 917f5c0 or later, use the thread limits in the [handoff](../HANDOFF.md)
and full Git history for archive checks. The command writes to stdout.

```sh
.venv/bin/python scripts/s3_arc_wide_rerank.py
```
