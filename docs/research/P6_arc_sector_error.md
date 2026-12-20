# Can other regions predict a reconstruction mistake?

[Original windows](../generated/P6_arc_sector_error.md) · [Restored exterior](../generated/P6_arc_sector_pairs.md) · [Review](../audits/P6_arc_sector_error_review.md)

D-327 and D-328 use previously inspected D-307 simulation sites.
The test concerns the sign and size of a prediction error on hidden
pixels. It leaves the detector, position search and thresholds unchanged.

## Why hide regions?

[Batson and Royer](https://arxiv.org/abs/1901.11365) motivate separating
prediction inputs from validation pixels. Our sites were selected earlier
and reuse fitted models, so no unbiased risk or independence claim follows.
[Suyu et al.](https://arxiv.org/abs/astro-ph/0601493) discuss regularized
inversion of source light. [Ephremidze et al.](https://arxiv.org/abs/2502.18571)
illustrate how source modelling can mimic substructure in a different
cluster lens. These motivate checks on both controls and injections.

## What the predictor sees

Keep the original target and possible partner masked. Reserve diagonal
sectors within the original exterior and remove overlapping optical
footprints from the fit. An opposite sector need not show the same
source pixels. Normalize and reconstruct from the remaining exterior E.
Use the inferred lens to project the fitted source's smoothed light and
remaining detail into image columns M, including blur. With the signed
linear exterior prediction operator A, form B = M_H − A M_E and
r = y_H − A y_E on reserved pixels H. No partner update is applied.

Compare zero correction, the row sum of B (the D-281 self principle
adapted to these masks), and B_V β on a validation sector V. Fit β on
other reserved pixels T by minimizing

    (r_T − B_T β)ᵀ C_TT⁻¹ (r_T − B_T β) + ‖β − 1‖²

using the predictive covariance C. D-327 rotates V through all sectors.
D-328 trains only on the opposite sector, first reusing the fit, then
returning unused sectors and their unused blur guards to the exterior.
Every prediction precedes the use of simulated components.

## Reading the tables

On controls compare corrected residuals for the observation, the
smooth target minus the noisy exterior prediction, and the smooth
target minus the smooth exterior prediction. Even the last uses a
correction learned on noisy data. Whiten within each fit using C_VV.
Weight windows equally within site and sites equally within each
galaxy and noise stream. Use raw counts squared across fits because
their whitening differs.

For a simulated brightness change δ, let s = δ_H − A δ_E. With fit
and basis fixed the corrected change is s_V − G s_T, where G is the
derivative of B_V β with respect to r_T. Project onto s_V after
whitening and divide by its squared norm, pooling inner products.
The paired diagnostic instead projects the separately refitted
injection-minus-control residual onto the injection fit's s_V in
raw counts. The seeded Gaussian draws are shared within a pair,
but the shot term scales with brightness (scripts/s3_sensitivity.py).
Refitting and signal-dependent noise can both move this projection.
A small denominator can amplify it. Neither projection measures a
probability or a fraction of physical light.

## Reproduce

From the repository root with the local environment and parent inputs,
read the archives without rerunning the measurements.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_sector_error_report.py
.venv/bin/python scripts/s3_arc_sector_pairs_report.py
```

Only for numerical replication in separate clean checkouts with local
simulation assets and absent output paths, use
`caffeinate -i .venv/bin/python scripts/s3_arc_sector_error.py` at
`6fc1cfc` and `caffeinate -i .venv/bin/python scripts/s3_arc_sector_pairs.py`
at `1532d39` with the recorded parent. Each linked archive carries
the inherited configuration, seed, exposure digests and input hashes.
