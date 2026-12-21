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
