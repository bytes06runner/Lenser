# Why does the same no-halo image produce competing peaks?

[Design](P6_D366_plan.md) · [D-366 tables](../generated/P6_arc_fit_noise.md) · [Review](../audits/P6_arc_fit_noise_review.md)

## D-366 · Cross two exterior reconstructions with two observations

Only previously inspected simulated controls enter the experiment.
The first stream fits a model from pixels outside the reserved regions.
The second stream repeats that fit with another noise draw. Each fitted
operator then predicts the hidden light twice, once from each stream's
exterior counts. All other fitted quantities remain fixed. No location
is selected. The appearance of a halo in a control is always a mistake.

The table mean measures what the crossed predictions have in common.
It includes both shared modeling error and the realized noise. Fit and
counts contrasts are half differences of marginal averages. The
interaction is a quarter difference of differences. The [plan](P6_D366_plan.md)
gives the equations. Projection uses every alternative location
relative to the center, once for each bank of trial halo patterns.
Held noise and the signed template cost are kept separate. The
covariance, filter and cost are restored to replay the observed score
differences, including offsets whose contrast vanishes.

Read each risk against a hypothetical fresh exterior draw with the
operator frozen. The mean-input column still uses a fit learned from
noisy data. The variance column measures how much new input noise
that particular operator would pass through. J measures disagreement
between fits on the same fresh input. The shift column measures how
far the realized table mean moves from the average mean-input residual.
It is a squared distance, not a decomposition into independent errors.

## Reproduction

Use the development assets and single-thread settings in the handoff.
The producer at 39ae63a requires the original inputs and an absent output
in a separate clean checkout. Never replace the existing result.

```sh
.venv/bin/python scripts/s3_arc_fit_noise.py
```

Replay the committed archive with the report at df0aec2. Add
`--verify-masks` to repeat the complete exterior fits with both hidden
fills. Both commands check the parent chain and require the corresponding local assets.

```sh
.venv/bin/python scripts/s3_arc_fit_noise_report.py
.venv/bin/python scripts/s3_arc_fit_noise_report.py --verify-masks
```

## What follows

The shared component led across galaxies and both trial banks. A change
of counts or fitted state alone does not explain these large shared
residuals. The observed table mean still contains realized noise, and
even the mean-input residuals condition on noisy fits. This motivates
checking the contribution of the signed source fit at fixed lens geometry.
It does not establish a source error or rule out a lens error.

## D-367 · Keep the weights and scale fixed while refitting light

[Vegetti and Koopmans](https://arxiv.org/abs/0805.0201) motivate a
joint lens and source treatment. [Vernardos and Koopmans](https://arxiv.org/abs/2202.09378)
show the importance of prior choices. Here the prior stays fixed.
Use each stream's variance and exterior peak as a reference, or anchor.
Holding the peak fixed matters because the gradient penalty acts on
coefficients measured in peak units. Use the source design at each
stream's fitted deflections, including its grid origin, rescaled to
the anchor peak. Refit signed source coefficients for both exterior
observations and the smooth mean. Check the held prediction by solving
directly for those coefficients. At the native geometry also solve
jointly for signed source and lens increments using the original lens
Jacobian. Check those predictions against the archived joint endpoints.

The crossed effects now vary geometry and counts within each anchor.
For each native mean input write the joint residual as the source-only
residual plus the signed change from allowing lens increments. Compare
their energies and twice their inner product in the same common pixel
scale and both original trial banks. The latter are frozen filters,
not scores under a new covariance. A shared error can survive here
because both inferred geometries or both light fits are biased.

[Results](../generated/P6_arc_anchor.md) and [review](../audits/P6_arc_fit_noise_review.md).
The shared term led under both anchors. Allowing lens increments
reduced error in trial contrasts more often than it reduced the
whole disk error. Neither direction holds everywhere. The comparison
is about a linear correction on control images. It says nothing
directly about recovery of an injected halo.

Reproduce the producer at 99d7d32 in a separate clean checkout with
the same local development assets and no output file. The report
at 34f7abc reads the saved result. Use the thread settings above.

```sh
.venv/bin/python scripts/s3_arc_anchor.py
.venv/bin/python scripts/s3_arc_anchor_report.py
```

## D-368 · Check the light paths and the background galaxy separately

[Angular structure in the lens](https://arxiv.org/abs/2310.10714)
can look like substructure. [Source assumptions](https://arxiv.org/abs/2202.09378)
affect which changes in the lensed image survive a fit. This motivates
a controlled substitution before changing either model. The D-354 ray
and brightness routines already establish the coordinate convention.
Here the target is the smooth control mean with no added halo.

For each native D-367 fit, replay its signed source prediction on the
exterior mean. Rebuild the design on the padded simulator grid. Keep
its blur, integration and crop fixed across the following comparisons.

- **Padded** uses fitted rays and signed gridded light.
- **Rays** changes the mapping to the simulated one and re-solves
  light on exterior pixels. **Centered** repeats this relative to
  the simulated source center to check finite grid effects.
- **Light** evaluates the simulated brightness at the fitted rays
  in absolute source coordinates. A lens fit can compensate for an
  error in light, so this hybrid may be worse even when the light is
  exact. It cannot isolate a physical cause on its own.
- **Both** is the forward-model check with both ingredients supplied.
  Keep the residual to expose any mismatch in units, origin or optics.

For a signed residual or its bank projection, the interaction is
both minus rays minus light plus padded. Square only after this
subtraction. This is a difference of differences with no division.
The [routing rule](../decisions.md) uses each arm's energy separately.
Geometry learned from noisy exteriors stays frozen. No supplied
values are deployable and no injected signals are measured here.

[Results](../generated/P6_arc_supply.md) and [review](../audits/P6_arc_fit_noise_review.md).
The forward calculation closed with both ingredients supplied.
Supplying rays helped consistently on one galaxy. Supplying light
sometimes lowered pixel error while increasing error in the halo
comparisons. Neither substitution consistently reduced the error
across galaxies. This does not establish a defect in the simulator
or rule out the effect of a different source prior. Retain the
current detector.

Reproduce the producer at c6a50bb in a separate clean checkout with
local development assets and an absent output path. Read the archive
with the report at c01aa42. Use the thread settings above.

```sh
.venv/bin/python scripts/s3_arc_supply.py
.venv/bin/python scripts/s3_arc_supply_report.py
```

## Proposed D-369 · Why do the trial banks disagree?

Keep each D-368 signed control residual fixed, restoring detector counts
with the common pixel scale. Compare the same ordered offsets, including
all disks and both anchors. Each bank changes both the projected trial
shapes and the covariance used to weight them. Separate those effects.

For bank b with lower covariance factor L_b and already whitened
template contrasts T_b, recover the unwhitened contrasts U_b = L_b T_b.
For every pair of banks b and c compute the signed vector
`(L_c^-1 r)^T (L_c^-1 U_b)` by triangular solves. Also check with a
direct covariance solve. Both matching pairs must reproduce the D-368
projections. Compare each plane of the resulting crossed table using
the D-366 signed effects before squaring. The mean is common by
construction of the contrast decomposition. To explain variation,
report the shape, covariance and interaction effects separately.
Report fit-bound flags, peaks and weight diagnostics alongside them.

Check each bank's change from Padded to Rays, Centered and Light
with the same residual pairing. Retain per-disk results and equal-disk
galaxy means. Check whether a reversal persists when only shapes or
only weights vary. Treat conflicting mechanisms as mixed. No per-site
choice, new prior or corrected score. A later image-only proposal
still needs paired controls and injected-signal preservation before
an independent development evaluation.
