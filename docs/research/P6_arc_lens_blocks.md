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
