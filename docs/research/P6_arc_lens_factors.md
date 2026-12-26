# D-419 · Halo pattern or pixel weighting?

## Question and evidence before replay

[D-404](P6_arc_shared_transfer.md) compared reconstruction bases within
a scene. [D-405](P6_arc_shared_blocks.md) separated sources of
covariance and found galaxy dependence. [D-418](P6_arc_lens_conflict.md)
swapped whole filters across scenes, including separate choices for
the smooth and direct terms. Here we split each joint filter itself
into its transferred physical template and pixel covariance. A single
choice of both applies to both terms of each map.

[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) show how
regularization can couple the source and the inferred perturbation.
[Suyu et al.](https://arxiv.org/abs/astro-ph/0601493) show why the
source distribution matters in choosing regularization.
[Erler et al.](https://arxiv.org/abs/1809.06446) discuss contamination
in matched filtering for a different astronomical application.
These motivate checking response and weighting separately. They
supply no calibration for this experiment.

## Fixed design

Use the pinned D-414 development roster and both fresh pairs A and B.
Restore the original exterior fits with the same masks, grids, smooth
light and noise keys. Shot amplitudes can differ across the matched
twins. The hidden light is clean and shared across exposure pairs.
Overlapping disks and repeated draws are dependent. Use short local
batches as in D-414. No new images, thresholds, training or holdout.
Stop on a mismatch. Verify projected maps before reading positions.

I means a fit to the injected scene, C a fit to the matched control.
Within each pair cross the prediction p, template t and weighting w.
Use the original joint Cubic operator to transfer the halo bank
from the exterior. K is the full fitted covariance of held errors.
The weight switch changes K only. A template switch changes both
the fitted bank and its transfer. For each trial and exposure,

    T_t = bank_t[hidden] − operator_t bank_t[exterior]
    q(v) = T_tᵀ K_w⁻¹ v
    E = T_tᵀ K_w⁻¹ T_t
    z(v) = mean(q(v)) / sqrt(mean(E))

Use the diagonal for trial energies. Save projections separately for
smooth residual b − µ_p and the direct halo h. Recompute energy at
every cross. Check positive definiteness, finite positive energies,
direct and whitened solutions, swapped exposure order and D-414
diagonal identities for every component. The original matched
no-halo reference is always the smooth CCC map. Do not call any
hybrid an observed detector.

## Reading rules

Primary outcome is the nearest signed margin of the full map
z(b − µ_p) + z(h) versus the strongest other trial or zero. Start
with prediction I. Switch t and w from I to C in both orders.
Repeat with prediction C. Average the two conditional effects for
each factor. Report both paths and interaction. Check the sum against
the endpoint difference. Compare mean absolute contributions after
order averaging, alongside signed means and the D-404 all-trial
contrast RMS. Average pairs within disks, disks within galaxies and
galaxies equally, averaging squares before rooting for RMS. Report
all and nearby groups, each galaxy omission, and all disk results.
Require the same magnitude ordering for both switch paths and all
omissions before describing a stable lead within a group. Retain
near ties as unresolved at D-414 replay tolerance. A larger change
does not establish error, a physical cause or improved detection.

Reopen all trials for each map. Include ties, missing positive peaks,
zero rivals, control maxima, nearest wins and repeated wins. Compare
direct-only maps separately. For 135499/114 report the nearest gap
to rivals 29 and 23 as direct intercept and smooth slope. Reuse the
D-417 strict bounds and independent gap check on each map against
zero, all positions and optionally the original matched control scaled
by the same retained fraction. Verify D-418 matched-filter bounds
and winners. Give each nearby pair and their common interval, galaxy
omissions and both-pair results for every disk. These bounds diagnose
conflicting rivals using truth. Do not select a fraction or a detector.

## What the [replay](../generated/P6_arc_lens_factors.md) resolves

With the original prediction, weighting changed the nearby full
margin more than the pattern in absolute terms. The same ordering
holds for grid contrasts and the alternate prediction, including
the omission checks. It fails to generalize across the entire disk
set. On the isolated nearby halo signal, even the margin ordering
depends on which galaxy is included.

A large change is not a reliable correction. With prediction I the
average signed weighting effect hurts at 135499/114 and helps at
38709/210. None of the full maps wins nearest in the nearby group.
The direct halo maps win on the same subset across filter choices.
The smooth residual can still overwhelm those peaks.

With prediction I and no change to the pattern, borrowing only the
control covariance (IIC) opens a narrow common interval against both
rivals, both pairs and the other nearby disks, including the control
check. This also requires artificially removing nearly all the smooth
residual. The control pattern alone (ICI) leaves the conflict in
place. Borrowing the whole filter (ICC) closes the common interval
again. A control weighting is necessary among the tested common
solutions and insufficient on its own at the actual residual level.
The previous D-418 result covers matched patterns and weights only.

The comparison isolates the influence of switching fitted quantities.
It cannot tell us that the weights are miscalibrated, that the
physical halo profile is correct or that a real observer could
make these substitutions. Retain the original detector.

## Physical interpretation and replay

The pattern is the predicted change in brightness after bending the
source light, applying the telescope blur and subtracting the change
predicted from outside the hidden patch. It depends on the fitted
galaxy even with a fixed physical halo. The weighting is a matrix,
so it can downweight correlated errors across pixels. It includes
a fitted hidden measurement variance as well as uncertainty in the
reconstruction. The draws share Gaussian deviates across scene twins.
Their shot amplitudes and fitted variances need not agree.

There are precedents for taking both dependencies seriously.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) found an apparent
perturber in a cluster arc that did not persist under a different
source model. [Nightingale et al.](https://arxiv.org/abs/2209.10566)
found that changing the smooth lens mass model changed the candidate
list in a Hubble survey. These are checks on modelling assumptions.
Neither study measures the nearest-grid margin used here.

The [producer](../../scripts/s3_arc_lens_factors.py) at `217a1fe`
reads the development assets required by D-414. Run the following
only in a clean checkout of that producer with the local inputs in
place and no D-419 outputs. The seed, parent hashes, pair labels and
configuration are in each archive's provenance. Keep the archives
intact in a checkout of the completed experiment.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
for batch in 0 1 2 3
do
    .venv/bin/python scripts/s3_arc_lens_factors.py "$batch" || exit 1
done
```

To check just the archived results, use the same thread settings in
a checkout containing the [report script](../../scripts/s3_arc_lens_factors_report.py)
and full Git history. The script verifies the D-419 archive against
`6a30083` and the D-414 inputs against their earlier pin.

```sh
.venv/bin/python scripts/s3_arc_lens_factors_report.py | diff -u docs/generated/P6_arc_lens_factors.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_factors.py
```
