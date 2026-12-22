# D-413 · Can a second fit predict the misleading peak?

## Questions frozen before replay

[Tagore and Keeton](https://arxiv.org/abs/1408.6297) found that noise
realizations can shift inferred lens parameters. [Ephremidze et al.](https://arxiv.org/abs/2502.18571)
show how a source model can affect a substructure candidate. A peak
that repeats might be a shared error or a genuine distortion.
[D-372](P6_arc_bias_transfer.md) used the simulated mean with fixed
filters. [D-407](P6_arc_exterior_repeat.md) tracked winners across
refits. Here the filters may change, but the position being checked
cannot move to follow the second fit.

Use every pinned [D-411](P6_arc_positive_response.md) scene and
fresh pair, with [D-409 geometry](P6_arc_refit_radius.md).
A and B each average two exposures. Their exterior noise is independent.
They share the same clean hidden measurement, optics, light and trial
grid. The injected and control scenes use matched exterior noise
deviates with potentially different shot amplitudes. The two directions
reuse data. This is a development diagnostic, not a blind repeat
observation or an exterior-only predictor.

## Fixed forecasts

For each scene separately compute each score from mean observed
projection divided by square root of mean energy. Select all positive
joint J leaders on A using the inherited tie rule and repeat with
roles reversed. Include zero as the null. Show missing positive
leaders explicitly, with no location or conditional error. Keep
tied positions separate and average their losses within direction.

At each selected position record both J scores and both changes
D = S − J from [D-412](P6_arc_lens_rivals.md). S drops the lens
term from the transferred pattern while retaining the same fit
and covariance. After selection split D into direct halo and smooth
projections. The primary forecast of smooth D on A is observed D
on B at that position. Check sign agreement including ties and
absolute error against predicting zero change and the mean D over
the entire B grid. Also test the observed total change and, separately,
whether J on B predicts the smooth J score itself. A change of filter
need not remove the underlying error. Report the same forecast errors
over all trials as a selection check.

Average directions with data within a disk, disks within galaxy
and galaxies equally. Report coverage. Separate controls and
injections, all and nearby, and omit each galaxy in turn. Require
lower mean absolute error than both reference forecasts for smooth
D at leaders in every group and omission, with every galaxy
represented, before investigating an exterior-only forecast of D.

## Signal protection

Stress test the unscaled map X_A = J_A + D_B over the entire grid.
Compare with J_A and S_A, reverse roles, never fit a coefficient.
This is a score perturbation with no calibrated statistical units.
The signs follow the definition of D. Do not subtract J_B, which
includes the shared halo. Inputs must exclude the truth, matched
control and component split. Only afterwards inspect the nearest
trial, fixed-filter direct projection, paired injected minus control
lift, nearest margin against every rival and zero, control maximum
including zero, nearest wins and unique wins inside the inherited
radius. Preserve sign as well as magnitude. A decreased direct score
or paired lift at any nearby target, a higher control maximum, a lost
regional win or no improvement in nearby nearest wins blocks adoption.
A passing forecast alone cannot justify changing the detector.

## Secondary check planned after the paired result

The primary comparison failed the nearby control check and the
safety check. Since averaging exposures can hide single-fit errors,
repeat the same question with one exposure predicting one other
exposure. This descriptive extension cannot overturn either gate.

Use every ordered pair of distinct [D-407 noise keys](../../configs/p6_s3_arc_exterior_repeat_v1.yaml)
within each disk, including within and across A and B. Use individual
observed projections divided by the square root of individual energies.
Select J leaders before opening the component split. Reuse the exact
forecasts, baselines, tie rules, zero, target and protection measures.
Average eligible ordered comparisons within disks. Show missing leaders,
equal-galaxy averages, omissions, per-disk counts and signal reversals.
Each exposure recurs in multiple comparisons. These are dependent
diagnostics using the same clean hidden patch. No new galaxies or
independent detector-noise measurements are introduced.

## Interpretation

The [paired result](../generated/P6_arc_lens_repeat.md) distinguishes
two questions. The other joint score often predicts the height of the
smooth peak. Predicting the effect of dropping the lens response is
harder. At nearby control leaders the opposite change loses to zero
on average. Each nearby galaxy omission fails against at least one
baseline. With [individual exposures](../generated/P6_arc_lens_single.md)
the nearby average improves over both baselines but the advantage
again depends on the galaxies included. Across the whole nearby
grid the individual-exposure forecast loses to zero in both scenes.

The correction reduces the nearest score advantage over the matched
control in every nearby direction in the primary replay. In some cases
the direct projection increases at the same time. The rest of the
change includes the way the fitted prediction and the filter change
between the control and injection. A smaller score difference does
not establish a loss of light. Nearby regional wins drop and nearest
wins do not improve. Keep J and do not build an exterior predictor
from this switch.

There is a narrow algebraic limit. For a common positive multiplier
t, the change in nearest paired lift is t times the injected D minus
control D contrast on the opposite fit. Reducing t can shrink a loss
but cannot turn it into a gain at that fixed trial. This statement
does not extend to the identity of the winner or a different pattern.
Averaging X over both directions reproduces average S exactly.
Repeated comparisons use overlapping disks on the same images.

## Reproduce

From the repository root, compare stdout to the respective linked
reports. The main design is at 749de26 and the single-exposure
addendum at b8d15fa. Both final report scripts are available at f541d93.
The [D-411 input pins](P6_arc_positive_response.md) remain unchanged.

```bash
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_repeat_report.py
.venv/bin/python scripts/s3_arc_lens_single_report.py
```
