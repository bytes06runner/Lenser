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

## What the [report](../generated/P6_arc_lens_interaction.md) shows

**The primary scaled result does not require a nonlinear score effect.**
In context III, adding the separate score changes gives a narrow
shared interval even against the matched control. Using the joint
map widens it. Restoring the interaction on the direct term alone
also allows an interval. Restoring it on the smooth term alone
closes the interval. The limiting rivals come from 135499/114.
The upper constraint moves from pair A to pair B between the
additive and joint maps. Other contexts differ, so this finding
does not extend to every choice of fitted components.

**At full residual strength, the joint score changes the gap without
solving the search.** Compared with A, J helps the nearby mean under
each galaxy omission. The gain in the original context comes mainly
from moving the smooth residual relative to the existing rival.
The competing location stays the same there. In contrast, going
from B to J incurs a cost from moving rivals and the net change
reverses sign depending on which nearby galaxy is omitted. Even
the source switch alone has a better mean full gap than J here.
None gives a full nearest win.

**The halo response is not protected.** B, A and J give the same
nearby direct wins. Yet J lowers the isolated target score in some
pairs relative to B and reduces its separation from the best
competitor in others. A change in this normalized score does not
measure a loss of physical light. A positive average or a wider
interval cannot certify safe subtraction. The scaling test uses
information only available in simulations and would require removing
almost all the smooth residual.

## Reproduction

The [report script](../../scripts/s3_arc_lens_interaction_report.py)
uses the D-420 projections committed at `88d3d45`. Earlier archives
supply inherited geometry, provenance and endpoint checks. No new
fit or noise draw is needed. Use a checkout with full Git history
and the project environment.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_interaction_report.py | diff -u docs/generated/P6_arc_lens_interaction.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_interaction.py
```
