# D-426 · Can a control score reproduce the misleading background?

## Before calculating

[D-425](P6_arc_lens_response.md) found that baseline reconstruction
error can dominate a known signal. In [proper image subtraction](https://arxiv.org/abs/1601.02655),
Zackay, Ofek and Gal-Yam account for differing image responses and
noise. [Nightingale et al.](https://arxiv.org/abs/2209.10566) examine
lens-model dependence in substructure searches. Here the calculation
is in trial score space. Subtracting scores from different filters
need not remove the background. No optimality or new detector is
assumed. [D-413](P6_arc_lens_repeat.md) used changes of a filter
within one scene. Here the reference is a simulated no-halo twin.

## Matched comparison

Keep all D-425 filters, locations, draws and clean hidden targets.
For pair a let F be its full map, M its control prediction residual
under the receiving filter, and C_a the native control score using
the actual all-control filter. Pair b is the opposite pair. The
two sets of noisy exterior fits share clean hidden light. Form
maps before reading positions. Use no rescaling or selected trials.

    HP = F − M
    U = M − C_a
    V = C_a − C_b
    Same = F − C_a = HP + U
    Cross = F − C_b = HP + U + V

U measures a filter change with the same control residual. V is
the total native control variation across exterior refits, including
prediction and filter changes. Verify U vanishes under the original
all-control filter. Check that V reverses sign, and the average of
Cross over directions equals that of Same. Use HP + V as a diagnostic
fourth corner. Reconstruct all maps independently from the raw
D-420 exposure projections and check against D-425.

Primary is nearby original II B. Include the joint switch, remaining
contexts, all disks, both directions and galaxy omissions. Compare
prediction of M by zero, C_a and C_b using RMS over all signed
trial contrasts. Average squares before rooting, using equal pairs
within disks, disks within galaxies and equal galaxies. Verify the
centered formula against explicit pairwise differences. A uniform
offset still matters against zero. Also report uncentered RMS.
Require Cross error below zero-predictor error for both metrics
and all omissions to call the primary forecast consistent.

Show individual leaders, margins, wins and losses versus HP for
Same and Cross. Compare F and HP as references. Report repeated
wins and the Cross nearest win above the control difference V
including zero. A positive control difference can still be a false
alarm. Separate nearest-margin changes by U and V, include zero
and reopen rivals after each addition. Report both paths, the
order mean, signed and absolute effects with the D-425 stability
rule. Show all primary directions even when no positive winner
exists. The opposite control must preserve every HP nearest win
and repeat, and recover a repeated nearest win above V over F,
before considering a follow-up using a predicted background.
These gates only guide research. Even success requires an
image-only method and independent development tests. No training,
new fits, tuning, or holdout access.

## [Findings](../generated/P6_arc_lens_reference.md)

The opposite control predicts the nearby background better than
zero in both RMS measures, including galaxy omissions. This does
not extend to every all-disk comparison. In the CC B context the
raw error slightly increases when leaving out 38709.

The same-pair control gives more primary nearest wins than HP,
but loses the HP win at 135499/114 B. The opposite-pair control
fails to preserve any primary HP win. It also fails the repeated
clearance requirement. The occasional Cross win in other contexts
does not repeat. The [screen](../generated/P6_arc_lens_reference.md#follow-up-screen-on-nearby-disks)
therefore blocks development of a subtraction based on this transfer.

Variation of the native control across exterior refits moves the
nearest margin more in absolute terms than switching filters on
the same pair. It includes both the prediction and the scoring
filter. Examine the existing D-407 crosses to separate them.
Averaging both directions would cancel V exactly and obscure this
failure. No independent observation or control prediction was made.

Use full history, the D-420 archives at 88d3d45 and the
[report](../../scripts/s3_arc_lens_reference_report.py) at 7eff310 or later.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_reference_report.py | diff -u docs/generated/P6_arc_lens_reference.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_reference.py
```
