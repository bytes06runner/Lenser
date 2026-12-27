# D-428 · What changes inside the reference filter?

## Freeze before replay

[D-427](P6_arc_lens_refit.md) found that a change of filter alone
was enough to displace all primary nearby wins. The lead in mean
magnitude depended on the comparison. Keep both predictions.

[Erler et al.](https://arxiv.org/abs/1809.06446) discuss contamination
of astronomical matched filters. [Tagore and Keeton](https://arxiv.org/abs/1408.6297)
study statistical and systematic errors in lens reconstructions.
[O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714) examine
the effects of angular lens structure. A fitted pattern and the
uncertainty of the fit can both vary between observations. The
following crossed calculation measures sensitivity to the fitted
objects. It cannot identify a physical mass-model error.

## Matched inputs

Use only the original D-407 development controls for the replay.
Restore both fresh pairs A and B with the same draws, exterior
pixels, clean hidden light, fit digests, grids and exposure indices.
Keep the original Cubic operator. The new inputs are the off-diagonal
pattern and weight combinations unavailable in D-407. Save all
exposure projections and energies. Require agreement with every
relevant D-407 prediction and whole-filter cross. Stop on changed
identities, invalid covariances, nonpositive energies or mismatch
between whitening and direct solves. Use the original short local
batches. No new images or detector. The injection maps come from
D-426 without refitting.

For prediction p, pattern t and covariance w, independently taking
A or B, use the same paired normalization throughout.

    T_t = bank_t[hidden] − operator_t bank_t[exterior]
    q = T_tᵀ K_w⁻¹ (b − µ_p)
    E = diag(T_tᵀ K_w⁻¹ T_t)
    C_ptw = mean(q) / sqrt(mean(E))

Here b is the smooth image in the hidden region. Changing t changes
the transferred physical pattern. Changing w changes pixel weights
in both projection and normalization. Recompute both for every cross.

## Evaluation

Use the receiving direction a and opposite b from D-427. At each
prediction p, start with the receiving filter aa and switch to bb
by changing t then w and in the reverse order. Apply the corresponding
control difference C_aaa minus C_ptw to both D-427 starts. Keep
the injection map fixed. Report nearest winners, repeats, losses
and gains relative to the starting filter for each prediction.
Use every rival including zero. Check endpoints against D-427,
including the prediction-first and filter-first paths. For any
numerical near tie use the inherited rule.

Split the nearest margin at each fixed prediction by averaging the
two inner paths. Check that the sum recovers the filter effect along
each D-427 path. Average signed effects over both prediction owners
and both starts to recover the nested order mean. Also show the
individual paths. Average absolute contributions after the specified
path averages, then average directions per disk, disks per galaxy
and galaxies equally. Retain the primary nearby II B, all other
contexts, the full roster, individual results and each omission.
A stable magnitude lead must survive both starts, prediction owners,
switch orders, their averages and every omission within a context.
Show how often a single switch displaces the nearest point even if
the magnitude order varies. No choice of hybrid, fitted scale,
threshold, new training, performance claim or holdout access.

## [Findings](../generated/P6_arc_lens_metric.md)

Within the reference filter the weights dominate nearby absolute
margin changes across both paths, starting maps, prediction owners,
their averages and galaxy omissions. The ordering survives the
alternate nearby contexts. It fails the stability requirement on
the full roster. This says nothing about which term should be
trusted on a new galaxy.

In Nearby II B with Same and Receiving, switching only weights loses
every starting win. The pattern change loses some and gains another.
Neither change preserves a repeated win. This result is conditional
on having the simulated twin. It does not overturn the mixed
prediction-versus-filter comparison in D-427. The different
question here is what happens *within* the filter.

Test a fixed weighting rule built separately from each scene's
exterior fits. A common covariance is a candidate, with no access
to a no-halo counterpart when making a score. Keep the original
direct response, paired response, control and location checks.

## Reproduction

The [producer](../../scripts/s3_arc_lens_metric.py) at 7bc4c58 needs
the original local D-407 development assets. Use a clean checkout
with no D-428 outputs and never replace existing files. Configuration
inherits earlier fit metadata including steps411 for provenance.
Only codes428 and order428 specify this cross. There is no new
finite perturbation step.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
for part in 0 1
do
    .venv/bin/python scripts/s3_arc_lens_metric.py "$part" || exit 1
done
```

For archive verification use the same limits, full history and
the [report](../../scripts/s3_arc_lens_metric_report.py) at be6b41a
or later. It checks the archives against 35f7646.

```sh
.venv/bin/python scripts/s3_arc_lens_metric_report.py | diff -u docs/generated/P6_arc_lens_metric.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_metric.py
```
