# D-420 · Which fitted uncertainty moves the search?

## Design before replay

[D-419](P6_arc_lens_factors.md) found a stable weighting effect on
nearby full margins. [D-405](P6_arc_shared_blocks.md) held the
measurement diagonal fixed across bases. Here the fits change across
matched scenes and that diagonal changes too.

[Tagore and Keeton](https://arxiv.org/abs/1408.6297) distinguish errors
from discretizing the source from observational noise.
[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) show why a
smooth lens fit and the reconstructed source can absorb perturbations.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) demonstrate how
source modelling can change an apparent substructure detection.
These motivate separating terms while retaining their interactions.

Use all D-419 development disks, both pairs and the original masks,
fits, noise keys, smooth light, halo signal and trial order. Estimate
each fit from exterior pixels alone. For the Cubic model, recover
the following from the existing [joint solve](../../src/lenser/arc_block.py).

- M is the diagonal of fitted hidden measurement variances. It includes
  sky and fitted brightness. It is distinct from realized pixel noise.
- S is covariance conditional on the lens minus M.
- L is joint covariance minus conditional covariance. This includes
  source and lens coupling.

Switch each block independently from injected fit I to no-halo fit C.
Check sums, finite symmetric positive semidefinite blocks at D-370
precision, positive definite combinations and conditioning. Never
clip or add jitter. For homogeneous endpoints use the original total
after verifying reassembly. For each transferred template T and
combination K check direct against whitened products for both smooth
residuals and direct halo separately. Normalize each trial by

    z(v) = mean(Tᵀ K⁻¹ v) / sqrt(mean(Tᵀ K⁻¹ T))

over exposures in the pair. Require positive energies, reversed
exposure agreement and D-419 projections, energies, rankings, ties
and bounds at both endpoints. Build all maps before spatial scoring.
Use clean hidden targets. Keep the original matched control fixed.

## Reading rules

Primary is the nearby nearest margin of the full map with injected
prediction and template. Repeat for both predictions and templates,
isolated halo light and all disks. Reopen every rival including zero.
Use exact order averaging as in [Shapley attribution](https://arxiv.org/abs/2207.07605).
For a score or margin take marginal changes along every permutation
of M, S, L. Check each path sum and the average against the full
weight switch. Cross-check by sharing each interaction equally
among its participants. Report pairwise differences at the injected
baseline and the third difference, with order-specific effects.

Average signed contributions across paths before absolute values or
squaring. For grid RMS use changes of all distinct trial differences
without zero. Average pairs per disk, disks per galaxy and galaxies
equally, rooting only at the end. Show disk variation, each galaxy
omission and both template contexts separately. Call a lead stable
only for the same largest magnitude across all orders, their average
and all omissions within that context. Treat ties at D-419 tolerance
as unresolved. Record nearest and repeated wins, ties, missing peaks,
matched control clearance, and D-417 strict common bounds for nearby
disks and 135499/114 with rivals 29 and 23. Require independent
optimization checks. No chosen scaling, tuning or promotion. These
hybrids measure sensitivity to fitted quantities on examined scenes.
They cannot establish calibration, physical causation or blind gains.

## Reading the [results](../generated/P6_arc_lens_blocks.md)

Look at Nearby II for the primary comparison. The absolute source
and lens effects on the nearest margin are close. Which is larger
changes with switch order and with the galaxy left out. The source
term leads in contrast RMS over the whole nearby grid for every
full context. A grid average and the competition for the best
location answer different questions. The all-disk comparison includes
places where the trial grid misses the halo neighborhood entirely.

At 135499/114 in the original context, switching S alone or L alone
makes the unscaled gap worse on both pairs. On 38709/210 the direction
of each of these changes reverses between pairs. Averaging can hide
these opposing movements. The measurement term has a smaller primary
magnitude than either fitted model term.

Every shared nearby interval in this experiment requires control S
and control L. With the original prediction and template, changing
them together opens a narrow interval even with M left alone. This
requires using known simulated light to remove almost the entire
smooth residual. With the alternate template and original prediction,
switching M on top of those changes closes the interval again
(compare ICICC with ICCCC). A small average effect can still move
a boundary between close alternatives.

No full unscaled map wins nearest anywhere. The isolated halo maps
keep their nearby wins, yet a telescope cannot supply that separation.
The need to switch S and L together for the interval could arise
from additive changes crossing a threshold. The feasible sets alone
do not establish a physical interaction. Retain the original detector.

## Reproduction

The [producer](../../scripts/s3_arc_lens_blocks.py) uses the local
development assets from D-419. The [report](../../scripts/s3_arc_lens_blocks_report.py)
needs only tracked inputs and full Git history. Verify the saved
results at archive `88d3d45` from the completed checkout with

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_blocks_report.py | diff -u docs/generated/P6_arc_lens_blocks.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_blocks.py
```

To reproduce the raw projections, use a separate clean checkout
of `4fb48be` without D-420 outputs, with those local assets and
the same thread settings. The producer refuses an existing target.
Each result records the seed, versions, parent hash and fit settings.

```sh
for batch in 0 1 2 3
do
    .venv/bin/python scripts/s3_arc_lens_blocks.py "$batch" || exit 1
done
```

## Which uncertainties are being switched?

In [the exterior fit](../../scripts/s3_arc_exterior_warning.py), the
measurement diagonal uses the sky variance and absolute predicted
brightness from the initial fit. The Cubic source is refitted using
those variances. In particular, M does not use the injected sky truth
or the final Cubic light estimate. The same Gaussian deviates can
lead to different shot amplitudes. The hidden measurement itself is
clean in this diagnostic.

The [source solve](../../src/lenser/arc_context.py) propagates fitted
source coefficients to the hidden pixels at fixed geometry. The
[joint solve](../../src/lenser/arc_block.py) propagates additional
lens variation after accounting for the source response. Each hybrid
changes the matrix used to weight pixels. No hybrid refits the
prediction or the transferred template. These dependencies prevent
reading a large switch effect as proof of a particular physical error.
