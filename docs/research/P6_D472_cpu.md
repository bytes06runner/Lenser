# D-472 · Fixed CPU algebra and resource registration

**One engineering check. No scientific authorization.** Start from
`2998681`. Tag `d472-fixed-cpu-v1` must be on the clean implementation
before its sole invocation. The [policy](../../configs/p6_s3_d472_cpu_v1.yaml)
and tagged source define every input byte recipe, constant, loop order,
failure rule and environment. The [proposal](P6_D472_proposal.md) and
[inherited science contract](P6_D471.md) fix the question. D-471 stays
closed. Only the immutable geometry, protected comparison and safeguards
are reused. No reading old images, optimizer controls, models, historical
predictions or v3. No GPU or learned scientific parameters.

## What the method could change

A circular perturber changes deflection around its centre. A brightness
residual can be strongest away from that centre. Before blur its local
linear response is −∇S(β)·δα. Image gradients also include the lens
Jacobian, optical convolution, pixel integration and noise. Our
measurements of an arc cannot recover the source gradient directly.
Suppose a knot makes the wrong site bright in both twins. The injected
and smooth contrasts then have a shared component. Subtraction inside
a training loss can reduce that component's influence. The direct
injected contrast still rewards getting the single-image order right.
If neighbours, detector noise or intrinsic curvature dominate, the
signed affine score may have insufficient information. A regression
or reconstruction improvement earns no scientific credit.

### Evidence boundary

This was a targeted method review. [Metadata](../../results/p6/d472_literature_20261231.json)
and [verified references](P6_D472.bib) are separate from the paper.
The following comparisons motivate the check.

- [Tagore and Keeton](https://arxiv.org/abs/1408.6297) show that grid,
  regularization and interpolation affect reconstruction. The direct
  crop path avoids a fitted-source residual. It still sees nuisance
  light. [Nightingale et al.](https://arxiv.org/abs/2209.10566) and
  [O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714) show how
  model flexibility and angular structure change subhalo inferences.
  The simplified mass law does not cover all such confounding.
- [Despali et al.](https://arxiv.org/abs/2111.08718)
  map the dependence on resolution, source and position. Keep the
  physical field and all misses. Smoothing cannot restore optical
  frequencies lost to the PSF.
- [Scale-normalized derivatives](https://arxiv.org/abs/1709.08603)
  and [sampled Gaussian filtering followed by central differences](https://arxiv.org/abs/2405.05095)
  already exist. Traces and contractions are scalar rotation invariants
  in the continuum. A square grid only gives exact symmetry expectations
  for the dihedral group up to roundoff. No arbitrary-angle guarantee.
- [Conditional variance regularization](https://arxiv.org/abs/1710.11469)
  uses grouped observations to suppress style dependence. Here the
  astrophysical intervention changes the desired response. Forcing
  invariance to it could erase a halo.
- [Ostdiek et al.](https://arxiv.org/abs/2009.06639) and
  [Tsang et al.](https://arxiv.org/abs/2401.16624) already study
  spatial segmentation. Mass, concentration, catalogue matching,
  image resolution and the denominator matter. Conditional localization
  and system detection cannot substitute for an unconditional located hit.
  The [reviewed DeepLense code](P6_D471.md#external-checks-and-rights)
  outputs class scores. [Image classification and super-resolution](https://arxiv.org/abs/2512.06642)
  also have different endpoints. No imported code, weights or data.
  No external benchmark result.
- Relative to Lenser's earlier [pairing and smooth-error studies](P6_D471.md#why-this-experiment),
  the proposed change is the interaction of same-site spatial differences
  under a common affine estimator, with a donor swap and a single blind
  input. No claim that this is new to the field.

## Estimator and independent calculation

Inherit the [observation, fine grid, masks and loss constants](../../configs/p6_s3_d471_proposal_v1.yaml)
and [feature scales and ridge](../../configs/p6_s3_d471_close_v1.yaml).
The observation has +x along columns, +y along rows. Pixel centres use
the midpoint of the crop as origin. Use one asinh transform of electrons
divided by the square root of the background variance including read
noise. Divide the optical FWHM by pixel pitch and √(8 log 2) for σ.
Feature smoothing uses normalized sampled Gaussians, radius ceil(6s),
half-sample reflection including the edge pixel, horizontal then vertical.
This is a feature operation after acquisition. It leaves the observation
law and Guarded optics alone. Use centred one-step gradient, second
difference and four-corner mixed difference, normalized by s or s².
Use the [original channel order](P6_D472_proposal.md#one-proposed-method)
including squared trace and the full symmetric traceless contraction.

For raw feature vector f write X = [1,fᵀ]. Pool the population mean μ
and standard deviation σf over all training pixels of both image types
without weighting. With D = diag(1/σf) define

    A = [[1, −μᵀD], [0, D]]
    X A = [1, (f−μ)ᵀD]
    θraw = A θ

The standardized slope penalty is λ‖w‖², equivalent to
λ‖D⁻¹wraw‖². No intercept penalty. An interpolated site difference
has a zero leading column, so its transformation cancels the mean.
The primary path accumulates raw augmented moments of [X,y], applies
diag(A,1) on both sides by congruence, adds ridge and solves by
Cholesky. Transform the gradient by Aᵀ. In standardized coordinates
each weighted row contributes α(dᵀθ−y)², gradient 2αd(dᵀθ−y), and
Hessian 2αddᵀ. Ridge adds twice λ times the slope projection to
the Hessian. The unpenalized intercept is identified by the pixel rows.

Pixels receive weight 1/(2 N_class) over the complete pooled fit.
Only injected pixels in the closed disk around the continuous position
are positive. Keep t at the nearest fine site, first on a truth tie.
Average strictly outside sites within each injection, then average
injections. For injected contrast a and smooth contrast c, both at
the recipient's t and j, F(d) is the weighted mean squared distance of
dᵀθ from the inherited margin. Add nothing to the common loss for Disk.
Add the full auxiliary coefficient times F(a) for Rival. For Paired
and Swapped use that coefficient times [F(a)+F(a−c)]/2 with the matching
or exchanged donor respectively. No detached smooth score in these
coupled regressions. No donor information at inference.

For a common mask and a permutation π, the sums of squared individual
margins and the linear terms stay fixed. The changed part is proportional
to −2 Σ mᵢ(sᵢ−sπᵢ) where m and s denote scalar contrasts. With a
two-recipient exchange the inner sum is (m₁−m₂)(s₁−s₂), which can be
nonzero. Under different masks the term Σ s² and the linear smooth
term can also change. The rational control tests both cases. This
comparison identifies a whole training intervention, never a unique
physical cause. Compare both objective gradients at each solution.

The [independent path](../../src/lenser/d472_reference.py) was derived
separately. It uses a different convolution, merges block-centred
scatters by QR with a between-mean correction, applies square-root
weights to actual standardized rows, reduces one pixel factor per
block, appends contrast and ridge rows and solves triangular systems.
A third pass differentiates actual residuals without normal equations.
The [primary path](../../src/lenser/d472.py) never stores a full data
matrix. Both paths are FP64. A small nonzero rational solve checks both.
Record raw and standardized rank before ridge and the singular values'
condition ratio after augmentation. The independent stationarity check
divides the gradient norm by twice (largest singular value squared
times parameter norm plus unity). The moment check uses infinity norms
of the system, parameters and right-hand side.

## One attempt

- Freeze the exact [panels and checks](../../src/lenser/d472_checks.py)
  by tag. Generate deterministic integer-byte and polynomial/trigonometric
  test arrays locally with a separate namespace and role keys. The
  protected stress functions use dimensionless crop fractions and
  electron-equivalent amplitudes. No simulated galaxies or telescope
  observations. Record hashes before fitting and check ordered streams.
- Exercise analytic sky and PSF conversions, constant and polynomial
  identities, reflected corner mass, rotations and reflections, grid
  ordering and coverage, bilinear interpolation, exact disk, tie and
  tolerance boundaries, negative controls, nonzero exact solve, unequal
  masks, swap algebra, channel rank, class counts, condition and residuals.
  Compare both solutions, objectives, analytic derivatives, finite
  differences of the quadratic, signed blind scores and discrete choices.
  Use the policy's elementwise absolute plus relative envelope against
  the independent reference. Require paired gradient separation in at
  least one coordinate at each fit beyond the configured multiple of
  the summed allowances. Resolve the leader from zero and the runner-up
  from the leader. Exact tied maxima cannot locate a halo.
- Replay the complete miniature estimator and independent checks. Reverse
  anonymous prediction order. Require byte-identical restored scores
  and fingerprints. Run a fresh frozen NumericalGuard on each stress
  function and reverse the panel order on replay. Check all attempts,
  both mass banks, operator count and exact repeat. Preserve only the
  inherited protected-stage matmul warning exception with finite
  materialized checks. Any other warning, failed auxiliary fit,
  nonfinite or ambiguous result, resource breach or missing evidence
  stops advancement. Save partial evidence, never resubmit.
- From a clean tagged checkout with the numerical thread variables in
  [the launcher](../../scripts/s3_d472_cpu.py) set to unity, the sole
  invocation is `caffeinate -i .venv/bin/python -I -B scripts/s3_d472_watch.py --once`.
  The external wall watchdog starts before the supervised process.
  Keep a receipt reserve and a persistent single-use lock. Include setup
  in the full debit. Sample memory and scratch, retain process peak RSS,
  report filesystem sampling limitations. Both receipts are mandatory.

## Cost and release

Apply the [prospective calculator](../../scripts/s3_d472_budget.py)
to the saved receipts and [prior ledger](../generated/P6_D471_close.md#joint-scheduling).
Price the slowest full training-block cycle including QR and verification
and the slowest prediction cycle including transfers through serialization.
Scale separately to the complete training roster and all exposures
including future physical controls. Each protected exposure includes
one guarded reconstruction shared by both banks. Price the slowest
complete protected call. Charge full replay and the separate policy
safety factor. Charge failed attempts and stop on an invalid fit.
The reserve must cover generation, staging, compilation, ingestion,
checks, thresholds and final archiving. Count cached electron crops,
score transfers, temporary space and audit allowance. Stream features.

The factor is a planning stress case, without statistical coverage.
Publish the observed range and the break-even protected latency.
Incomplete calls cannot price the missing downstream work. Require
numerical pass, learning and joint resource headroom, substantiated
remaining costs, licence, ancestry, physical fidelity and leakage gates
before a full GO. The [prospective screen](P6_D472_screen.md) is
separate. No performance estimate or approval follows automatically.

### Final clock evidence

Export NUMBA_NUM_THREADS, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS,
VECLIB_MAXIMUM_THREADS and MKL_NUM_THREADS as 1. The watchdog has
a separate interrupt deadline and tears down the private process
group even on abnormal exit. Save its last stdout line and shell exit
code in the analysis receipt. Require matching receipt hash, post-write
elapsed time strictly within the limit and normal successful exit.
Neither worker nor wall JSON can grant a pass in isolation.
