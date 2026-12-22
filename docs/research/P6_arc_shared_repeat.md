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
