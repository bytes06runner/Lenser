# D-374 · Is the repeating pattern right at a different strength?

[Previous replay](P6_arc_interference.md) · [Earlier interval test](../generated/P6_arc_common_bound.md)

[Erler et al.](https://arxiv.org/abs/1809.06446) distinguish suppression
of a contaminant from preservation of the desired response. Here the
direction is supplied by the simulated no-halo mean. Its amplitude is
unknown. [O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714)
study how lens structure affects substructure searches. [Ephremidze
et al.](https://arxiv.org/abs/2502.18571) examine sensitivity to source
modeling. Either effect could change the shape of the residual. This
test can reject a direction without identifying which physics caused it.

## Plan fixed before comparison

Use the D-373 replay, D-361 wide cubic scores and D-372 opposite-fit
pattern in the native control bank. Keep the complete paired roster,
ordered trials, center at zero in the pattern, and inherited nearby
eligibility. Use the known position only to ask about feasibility.
Apply the same scalar times the same pattern to both maps. This
leaves the paired difference unchanged by construction.

For injection scores I, control scores C, pattern y, nearest trial j
and each rival k, intersect the following half lines in strength t.

- Strict nearest win requires t (y[k] − y[j]) > I[k] − I[j].
- No higher control maximum requires t y[k] ≥ C[k] − max(C) at every
  trial including the center.

Convert each stored binary score to a rational before differencing.
Keep strict boundaries, constant contradictions and ties. Report
the strongest rival bounds and any parallel obstruction, with trial
indices. Split nearest-minus-rival score into smooth mismatch, direct
injection, noise and negative half template energy. Check numerical
closure separately from exact ranking on stored scores.

Test the closed unit segment and the full nonnegative ray per nearby
pair, first on ranking alone and then with its own control. Intersect
all nearby rankings and separately all control constraints for a
common strength. Check whether control constraints allow any positive
strength. As a direction-only diagnostic also allow either sign with
no controls. Failure there rules out even changing the sign along
this line. Report all failures. Do not choose a strength or change
the detector. Feasibility alone would give no image-only prediction,
no blind localization claim and no estimate of detection probability.

## Outcome and scope

[Generated bounds](../generated/P6_arc_signed_bound.md) · [Independent checks](../audits/P6_arc_signed_bound_review.md)

Every nearby pair has a lower bound above its upper bound. Even
choosing the sign and size separately with knowledge of the answer
cannot make the nearest trial win. The contradiction occurs before
imposing the controls. The controls alone allow a common positive
strength, although full subtraction raises some peaks.

The blocking terms differ across pairs. At site 210 in galaxy 38709
the direct signal favors the nearest over the lower-bound rival in
both streams, while the smooth error favors that rival more strongly.
At site 113 in galaxy 135499, stream A, the noise term opposes the
nearest against both limiting rivals. In stream B the smooth term
does so while the noise term helps. These are score contributions
conditional on fixed fits. Neither a physical cause nor the behavior
after refitting can be inferred from the sign alone.

This excludes rescaling the archived pattern for exact nearest wins.
Closer positions and positions inside tolerance remain distinct
outcomes. The result applies to reused simulations and a discrete
grid. It does not establish that the lens equation is wrong.

## Reproduction

Run with the [thread limits](../HANDOFF.md) at d728341 or later with
full Git history. This is an archive analysis like D-364. It replays
D-373, checks its parents and prints a report. No new images, refits
or results files are needed.

```sh
.venv/bin/python scripts/s3_arc_signed_bound.py
```

## Proposed next step

D-375 should test whether even exact removal of the smooth term
could recover the location on these wide cubic maps. Adapt D-326
to this bank. Re-rank every trial with the direct signal and template
cost retained, crossing presence or absence of smooth residual and
direct noise. Include every control and preserve the fitted operator.
Track rival changes, distance, tolerance and nearest wins separately.
Compare the contradictory D-374 rivals to the new winners. D-362
studied the incremental pixels. Use the full score here. If the
signal and cost alone still favor rivals, revisit the physical
template and metric before attempting further error subtraction.
This uses simulation truth for diagnosis only.
