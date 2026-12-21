# D-398 · Use the same light basis for reconstruction and halo templates

## Motivation and scope

[D-355](../generated/P6_arc_spline.md) changed the halo response
alone. The [wide search](../../scripts/s3_arc_eligible.py) retained
the linear hat basis inside the exterior predictor and propagated
covariance. [Tagore and Keeton](https://arxiv.org/abs/1408.6297)
investigate discretization and regularization errors. [Suyu et al.](https://arxiv.org/abs/astro-ph/0601493)
examine the prior in source inversion. Changing basis at fixed
coefficient penalty also changes the implied function prior. This
experiment evaluates the package together. It cannot assign changes
to interpolation alone.

## Protocol

Keep every D-385 image, original exterior-only geometry, peak, masks,
source lattice, blur, fitted count variances, gradient penalty and
finite cubic trial bank fixed. Reproduce both native scores on the
mean image. Rebuild both O and C with a cubic source basis and the
lens derivative of its own positive exterior refit. Do this separately
for each exposure before combining their quadratic scores on the
mean image. Preserve all exposure and trial identities.

Use source design peak times blurred cardinal basis and the unchanged
precision in peak units. The positive coefficients from the D-355
refit are already in counts. Use their negative spatial gradient in
the lens Jacobian without multiplying by peak again. With offset t
in grid units the negative cubic derivative is

    sign(t) times (2 |t| − 1.5 |t|²)              for |t| < 1
    sign(t) times (2 − |t|)² / 2                  for 1 ≤ |t| < 2
    zero                                         elsewhere.

Divide by spacing in angular units. Use zero padding. Check against
the derivative of the independently evaluated [spline](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.map_coordinates.html)
with coefficient prefiltering disabled. Verify the lens response by
perturbing the actual ray model with fixed source coefficients. Check
covariance factorization and an independent linear score solve. The
positive fit sets the local derivative and finite template. The joint
Gaussian prediction still allows signed light adjustments. This does
not replace the nonlinear geometry fit or its noise model.

Primary comparison uses the [D-397 screen](P6_arc_source_crossfit.md)
with a common fitted strength. Show the unit-strength comparison
separately. Apply the same vetoes to both and never select the
stronger result. Compute direct changes before profiling and retain
all controls. Record smooth-only and observed prediction errors on
the held pixels using the same units in each comparison. Never use
these errors to select fits. If the screen fails, identify whether
any reduction in smooth error translates to better nearest margins
before considering another reconstruction. Keep the holdout sealed.

## Reading the [results](../generated/P6_arc_source_cubic.md)

The cubic change reduces both prediction errors in every scene.
The nearest margin improves at 135499/114 and 38709/210 under the
profile rule. Only 135499/114 improves at unit strength. Neither
rule gains a nearest win. At 38709/210 the profiled nearest score
is zero before and after the change. A weaker competitor can
narrow the gap even while the winning position moves farther away.
The paired response falls at 135499/114 and some control peaks rise.
Reject the candidate and preserve the previous detector.

The rms error measures all held pixels. Localization depends on the
projection along specific patterns. Check which signed contributions
cancel at the nearest point before changing the fit again.

## Reproduction

The [producer](../../scripts/s3_arc_source_cubic.py) ran at 93017a5
with the original local development inputs. The [archive](../../results/p6/s3_arc_source_cubic_v1.json)
was committed at da2f7d4. Use the thread limits in the handoff.
The producer refuses an existing output. Run only the report when
the archive is present.

```sh
.venv/bin/python scripts/s3_arc_source_cubic_report.py
```
