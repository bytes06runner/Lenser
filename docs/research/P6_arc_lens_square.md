# D-432 · Can weaker suppression rescue the closest trial?

## Before checking

[D-431](P6_arc_lens_null.md) tests full suppression. Ask if partial
suppression could change the outcome. Let each exposure of the
pair have its own strength in the closed unit interval. Share that
strength across all trial positions. Allow different choices on
every disk and pair. This deliberately gives suppression more
freedom than a detector with a fixed tuning rule.

[Bridle et al.](https://arxiv.org/abs/astro-ph/0112114) discuss
marginalizing template uncertainties in cosmological inference.
For fixed nonzero discrepancy d, adding variance v along d to K
gives an inverse by the rank-one inverse identity. Write W = K⁻¹.

    (K + v d dᵀ)⁻¹ = W − a W d dᵀ W / (dᵀ W d)
    a = v dᵀ W d / (1 + v dᵀ W d)

Thus Native corresponds to zero, Null to the infinite variance
limit. For zero d the operator remains unchanged. With the
original transferred template, projection q and energy E are
affine in a. At full suppression the energy equals that of the
projected template in W by orthogonality. Interpolate the
**unnormalized products**, then average each over exposures.
This evaluates the original score under a changed precision.
It does not interpolate normalized scores or assume a fitted
discrepancy is a Gaussian random effect.

## Two-dimensional certificate

Use the D-431 pinned binary floats as exact rationals. Check
both uniform endpoints against the report. Search only the
existing injection maps. This is a necessary-condition test for
the nearest-location requirement. A possible win does not imply
the control, signal or replication requirements are met.

On a rectangle, q and E lie between their corner extrema. E is
positive. For each trial the squared positive score lies within

    [max(0,min q)² / max E, max(0,max q)² / min E].

Zero excludes a nonpositive target. A rival whose lower bound
strictly exceeds the target upper bound rules out the rectangle.
Verify such exclusions separately by multiplying the affine
forms. Require positive rival projections at every corner. At each ordered triple of corners i,j,k including repeats require

    q_rival(i) q_rival(j) E_target(k)
        > max(0,q_target(i)) max(0,q_target(j)) E_rival(k).

The same bilinear interpolation weights apply to every affine
form. Averaging the product over three independent corner draws
with these weights preserves strict inequality. Clipping the corner
projections before averaging can only increase the clipped target.

Otherwise look for a strictly winning target at corners and center.
If none, bisect the longer side, breaking equal lengths in favor
of the earlier exposure. Bound recursion at the D-430 depth.
Report any unresolved regions and flag small separations as in
[D-430](P6_arc_lens_path.md). Report each pair and the nearby group.
A witness is arithmetic only. No coefficient fitting, new scores
on controls, changes to Native, training or holdout.

## Additional verification after the primary result

A separate calculation suggested a stronger check for a rival
positive at every corner. For the whole square, bound its score
minus the clipped target score from below by

    q_r / sqrt(max E_r) − max(q_t,0) / sqrt(min E_t).

This is an affine function minus a convex one. By concavity, if it
is positive at every corner, it is positive throughout. The report
uses exact squared comparisons after checking signs. This check
keeps the projections at the same point, avoiding a pessimistic
comparison across incompatible positions in the square. It does
not change the original verdict or choose a suppression strength.

## [Result](../generated/P6_arc_lens_square.md)

Every nearest win is excluded. On 135499/113 B the original bound
needed subdivision. The shared-corner check settled the same pair
on the whole square. This rejects adjustment of the discrepancy
strength within this family. The arithmetic treats the saved products
as fixed. It makes no statement about other galaxies, different
templates, nonlinear refits or trial-dependent coefficients.

## Reproduction

Use the full history including the D-431 archive at 1c3f17a and
the [report](../../scripts/s3_arc_lens_square_report.py) at 3be0fa9.
The original interval test at f40605a gives the same rows before
the additional verification section. No new images are required.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_square_report.py | diff -u docs/generated/P6_arc_lens_square.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_null.py tests/test_arc_lens_square.py
```
