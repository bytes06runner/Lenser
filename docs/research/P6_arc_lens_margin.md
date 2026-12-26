# D-415 · Does recovering the target score recover the location?

## Protocol before calculation

[D-414](P6_arc_lens_cross.md) isolated a change in paired advantage.
It could affect the target and its rivals in the same direction.
[Nightingale et al.](https://arxiv.org/abs/2209.10566) show how
candidate lists can depend on lens modelling. [Gross and Vitells](https://arxiv.org/abs/1005.1891)
distinguish a local excess from a search across locations. We do
deterministic score accounting only. We neither fit a significance
threshold nor assume the trials are independent.

Use the pinned D-414 projections and the D-413 roster with the
inherited positive leader, tie, zero and regional rules. Form all
maps before reading the nearest position. No fits, model changes,
new data or access to the localization holdout.

For receiving pair a let J be the original injected map. Add the
injected S minus J change from pair b, with b equal to a for S and
the other pair for X. Using the notation of D-414, the change at
each trial equals

    d = D_CC + prediction + filter + direct = D_II + direct

where direct is the difference of direct halo projections under the
injected filters. For nearest j and strongest original rival k, each
term contributes its value at j less its value at k. Append the zero
rival with zero contributions. Average contributions across original
ties. Subtract the switching cost, the strongest new rival score
minus the new score at k. Check against both free margins, the D-412
switch for S and the D-413 X map, at D-414 tolerances. Report signed
and absolute differences and retain every original and new rival.

## Simulation-only intervention

Replace the prediction in the added change only by its matched
control prediction. Leave the receiving J, trial banks, injected
filters, direct halo terms and the no-halo map unchanged. Thus

    d_fixed = D_CI + direct

which removes the prediction change at the injected filter. This
differs from subtracting the symmetric prediction attribution when
there is interaction. Verify this identity pointwise. Reopen the
entire grid and zero. This artificial map requires a no-halo twin.
It cannot be used on the sky or establish a bound on other methods.

Show nearest paired lift, nearest margin, unique nearest and regional
wins, matched control maxima and distinct regional wins for J, S, X
and both artificial maps. Count gains and losses separately and
test whether any nearest gain repeats across both directions on the
same disk. Use all and nearby strata, equal pair, disk and galaxy
weighting in turn, and all galaxy omissions for signed mean margin
changes. Report raw counts as dependent directions. A higher paired
score alone never counts as localization. Keep the original detector.

## [What the replay showed](../generated/P6_arc_lens_margin.md)

The gain at the nearest trial relative to its matched control rises
in every nearby direction when we fix the prediction in the added
change. Those gains have identical averages for S and X by construction.
Swapping which pair supplies the change only reorders the gains.

The nearest location still never wins. At 135499/113 A, fixing X
restores a positive paired advantage but the strongest competitor
pulls further ahead. Even when the old rival loses ground, another
location or zero can take over. The nearby mean margin recovery
for S changes sign under omission. The nearby mean recovery for X
stays negative. A distinct regional win for fixed X at 135499/114 A
does not repeat. Keep the original detector.

The original J already contains a prediction error and a fitted
filter. Replacing a prediction only in the extra term leaves both
in place. This result rules out that particular rescue on these
selected scenes. It does not establish an intrinsic resolution limit.

Reproduce from the project root with the [D-414 inputs](P6_arc_lens_cross.md)
at archive 25fb6ca and the [report script](../../scripts/s3_arc_lens_margin_report.py)
at c991a93. Compare stdout with the generated report.

```bash
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_margin_report.py
```
