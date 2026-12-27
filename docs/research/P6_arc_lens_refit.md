# D-427 · Which part of a new control fit displaces the peak?

## Before reading the margins

[D-426](P6_arc_lens_reference.md) rejected control transfer despite
smaller average error. [Tagore and Keeton](https://arxiv.org/abs/1408.6297)
study uncertainties in source reconstruction. [Nightingale et al.](https://arxiv.org/abs/2209.10566)
illustrate sensitivity of lens searches to modelling assumptions.
[D-407](P6_arc_exterior_repeat.md) measured grid changes in individual
scenes. Here the target is the competitive margin of the receiving
injection after the reference is subtracted.

Use the D-407 Cubic control scores C with the prediction index first
and the complete scoring filter second. Within a pair exposures are
matched in archived order. The filter includes template, transfer,
covariance and normalization. Keep the receiving map and every
trial fixed. With a receiving and b opposite, form

    D0 = 0
    DP = C_aa − C_ba
    DK = C_aa − C_ab
    DV = C_aa − C_bb

Add each to Same and separately to HP from D-426. From Same the
final map must equal Cross. From HP it must equal Shift. Check the
entire vectors and ordering, both native controls, location labels
and D-426 V effects. Confirm the sign reversal of each order-mean
map contribution when reversing direction. Competitors can change,
so the margin effects need not reverse. Use the strongest rival
including zero. Use the original signed units and tie rules.

Primary is Nearby II B. Report every context, the full roster and
galaxy omissions. Show individual primary leaders, gaps, repeated
nearest wins and transitions against each starting map. Keep both
addition orders of prediction and filter and their mean. Average
these effects equally over the two starting maps to split the D-426
V contribution. This is a nested attribution, with the outer filter
difference U left intact. Check that both inner sums reproduce each
outer path. Report signed means and mean absolute effects, using
absolute values after the specified path average and before pooling.
Average directions per disk, disks within galaxies and galaxies
equally. Require the same mean magnitude lead across orders, both
starting maps, their averages and omissions before prioritizing a
component within a context. Compare the mean absolute margin effect
with the D-407 control contrast RMS ordering, keeping the statistics
distinct. Do not choose a hybrid. No new data, fits, training,
calibration, blind evaluation or holdout.

## [Findings](../generated/P6_arc_lens_refit.md)

Under the original receiving filter, changing just the reference
filter loses every nearby nearest win from both starts. Switching
just the prediction preserves some wins. Both changes together
recover no repeated nearest win. These are comparisons against a
simulated reference with a clean hidden target.

The filter leads in mean absolute margin change when both nearby
galaxies are represented. Omit 38709 and add prediction first, and
prediction has the larger effect. The overall nearby control RMS
ordering also reverses under this omission. The primary comparison
fails the stability rule. The joint switch gives a stable filter
lead, but uses control uncertainties unavailable in a blind search.
Keep both mechanisms in view. A filter bundles the transferred
pattern and the pixel weighting. Separate those while keeping the
control prediction fixed in each contrast.

Use the D-407 and D-420 development archives and full history.
The [report](../../scripts/s3_arc_lens_refit_report.py) at 504f804
or later joins D-409 locations before comparing the maps.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_refit_report.py | diff -u docs/generated/P6_arc_lens_refit.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_refit.py
```
