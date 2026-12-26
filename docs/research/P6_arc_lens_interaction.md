# D-421 · Do the source and lens effects add up?

## Before computing new contrasts

[D-420](P6_arc_lens_blocks.md) found that both fitted model terms
had to change to permit a shared residual interval in these scenes.
A threshold can require both changes even when their effects add
exactly. We will test the score maps before interpreting that outcome.

[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) examine
source and potential degeneracy and absorption by smooth models.
[O’Riordan and Vegetti](https://arxiv.org/abs/2310.10714) show how
lens complexity can generate spurious detections and affect sensitivity.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) show how an
apparent perturber can depend on source representation. These effects
motivate measuring genuine halo response separately. None of those
studies calibrates this diagnostic.

## Frozen comparison

Use only the pinned development archives via the D-420 report. Keep
the previously examined disks, both exposure pairs, prediction,
transferred template and measurement diagonal. The primary context
III keeps all of those fitted quantities from the injected scene.
Repeat all combinations with the matched no-halo fit C supplying
each of those choices. Reconstruct normalized maps before consulting
positions. Split direct injection h from smooth residual m.

For each component and trial write B for neither covariance change,
S for the conditional source switch alone, L for the lens increment
alone and J for both together. Changes borrow terms from the control.
Form A = S + L − B after normalization. Verify J − A against the
change of each conditional effect and check recomposition for h + m.
The covariance adds, but inversion and score normalization need not.
A is an artificial map. There is no implied new covariance.

Track the nearest trial j against the strongest other position or
zero. For a change X to Y, hold the best exact rival of X fixed,
averaging exact ties. The margin change is the direct and smooth
target changes minus their changes at that rival, less the nonnegative
cost of allowing a new rival on Y. Check the reverse identity too.
Distinguish J versus A from the separate effect of maximizing each
map by comparing gap(A) with gap(S) + gap(L) − gap(B). Include
B to A and B to J. Reuse D-420 endpoint rankings and constraints.

## Reading rules

Report signed and absolute changes, location and repeat counts,
zero and tie handling, and matched control clearance. For halo
preservation compare direct target score, reopened direct margin
and lost or gained direct nearest wins, relative to B and A. Use
D-419 replay tolerance for changes. Never treat unchanged win
counts alone as proof of preservation. Average pairs within disks,
disks within galaxies and galaxies equally. Include all and nearby
groups, galaxy omissions and per-pair details.

Apply D-417 strict bounds and independent best-gap checks to h + u m
against zero and all alternatives, and separately require clearance
of the matched original control scaled by the same u. Compare A and J,
then isolate the interaction on h alone and m alone by crossing the
two components between A and J. Check both pairs separately and
together, nearby omissions and 135499/114 including rivals 29 and 23.
A feasible A means additive score changes suffice for that bound.
A difference between J and A implicates nonadditivity in the score,
without establishing a physical cause. No selected fraction, threshold,
new fit, detector change, blind search or holdout.
