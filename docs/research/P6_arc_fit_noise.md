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
