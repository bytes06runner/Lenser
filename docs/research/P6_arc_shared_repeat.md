# D-406 · Would another measurement of hidden light change the winner?

## Protocol before replay

The [D-405 review](../audits/P6_arc_shared_blocks_review.md) found no
consistent weighting repair. Following the [D-371 noise model](P6_arc_directional_risk.md),
condition on each selected development scene, both original exterior
fits and the two original endpoint patterns NN and CC from D-404.
Study the positive residual r only. The hybrid covariances have no
calibration. No fitting, candidate selection, threshold or holdout use.

Compute the exact conditional distribution over fresh hidden-pixel
noise on the same mean of two exposures. Following the simulator's
[observation function](../../scripts/s3_sensitivity.py), let D be the
diagonal of absolute clean counts including the injection plus sky
variance. New detector noise is independent across pixels and draws.
For each trial, average the two fitted weight vectors and divide by
the square root of mean energy to give a column of W. Because both
fits score the same measurement, average weights before forming the
noise covariance. With center m equal to r less direct held noise,

    r_new = m + Wᵀ n,        n ~ Normal(0, D/2)
    K = Wᵀ (D/2) W
    Var(r_j − r_k) = K_jj + K_kk − 2 K_jk

Use only endpoints. Verify original signed projections and the
direct held noise from D-404. Independently verify every gap variance
using differences of pixel weights. Keep the covariance between
candidate scores. Do not compare two independent error bars.

For each injection target the nearest trial. For each control target
each observed positive r winner in its own endpoint. Keep ties and
controls without a positive winner visible. For each target report
the observed strongest rival and strongest mean rival, holding each
fixed in turn. Give the exact conditional probability of beating
each rival, plus a conservative upper bound on the probability of
winning the full grid with a positive score. Take the minimum of the
marginal probability of a positive target and every pairwise win
probability. Preserve degenerate variances and negative means.
These are strict Gaussian comparisons before numerical tie tolerances.

As a complementary numerical check, draw 8192 independent projected
Gaussian noise vectors per scene and endpoint using a symmetric square
root of K and an explicit PCG64 stream keyed by the inherited seed,
experiment, galaxy, site, scene and endpoint. Reject negative eigenvalues
beyond scaled roundoff. Check reconstruction of K. Count unique positive
target wins against the entire moving grid and existence of any positive
leader. Use inherited numerical tie tolerance. Report Monte Carlo
standard errors and exact bounds, including when no draw wins.
Report each site and separate nearby and all injections. Do not average
independent draws as additional galaxies or compare endpoints as paired
draws. This is a conditional noise check, never a forecast for a new
galaxy, a calibrated detection rate, or an independent test of the
exterior fit.

## Reading the [noise check](../generated/P6_arc_shared_repeat.md)

With the selected disks, fits and covariance held fixed, repeating
the hidden measurement gives the nearest point very little chance
to win. At 135499/114 the nearest score is usually positive but a
rival dominates. At 38709/210 in the Native endpoint, positivity
itself is the tightest constraint. The largest expected rival need
not give the tightest bound because each contrast has its own
variance. A log-scale check added after seeing numerical underflow
reports the limiting condition even for very small probabilities.

The simulated frequencies count numerical unique wins over the full
grid. The upper bounds use strict signed comparisons. They do not
assume the rivals are independent. Sampling error can make a measured
frequency exceed a true bound. A zero plug-in standard error at a
boundary does not mean the probability is known exactly.

Neither calculation resamples the visible galaxy or re-estimates its
geometry. It cannot tell us if the exterior errors persist in another
complete exposure. The same development galaxies and selected positions
are reused. The bound is specific to the nearest grid trial, which is
stricter than a location anywhere within an angular tolerance. Leave
the detector, pooled scores and sealed holdout intact.

## Reproduction

The [producer](../../scripts/s3_arc_shared_repeat.py) at 9e86c7f
recorded the [noise laws](../../results/p6/s3_arc_shared_repeat_v1.json)
at 9c13a11. From the project root with full Git history and the
[handoff](../HANDOFF.md) thread limits, replay the seeded report with

```sh
.venv/bin/python scripts/s3_arc_shared_repeat_report.py
```

Only rerun the producer in a separate clean checkout of its commit
with the original development inputs and an absent destination.
