# D-430 · Can partial precision mixing reach the nearest trial?

## Before checking the interval

[D-429](P6_arc_lens_pool.md) rejected a common covariance. This
calculation tests the full continuous path between the two inverse
covariances. [Linear pooling](https://arxiv.org/abs/2008.05854)
motivates examining weighted combinations. A mixture of inverses
is generally different from the inverse of a mixture. We cover
only the former, with a common coefficient for all exposures and
positions in a map. We give each disk and pair freedom to succeed
separately. Failure even with that freedom rules out a shared value.

Let a in [0,1] be the coefficient on the pooled precision. Native
has coefficient 1−a. Both endpoints use the same residuals and
patterns within each exposure. Projection q and energy E are linear
in precision. Use the pinned D-429 exposure values and form exact
pair averages of their stored binary floats. The paired score is

    z(a) = q(a) / sqrt(E(a)).

Require positive endpoint energies. Verify both endpoints against
D-429. The function q²/E is convex for E positive by the
[quadratic-over-linear inequality](https://web.stanford.edu/~boyd/cvxbook/bv_cvxslides.pdf).
The squared positive part is also convex. On any interval its
maximum occurs at an endpoint. For a positive rival throughout,
the minimum is at an endpoint or the interior root of

    2 q' E − q E' = 0.

This expression is affine. Work with exact rational comparisons.
At a rival crossing zero, its lower bound after clipping is zero.
If the target is nonpositive throughout, zero rules out a strict
win. Otherwise certify failure if any rival's lower bound strictly
exceeds the target upper bound. For a positive target at a midpoint,
check for a strict nearest win against every rival and zero.
If neither outcome is established, bisect through depth 16.
An unresolved part makes the result inconclusive unless there is
a verified win. No selection or fitting of a coefficient.
Independently check every positive-rival exclusion by bounding the
squared score difference after clearing positive denominators.
Report the comparison against zero separately. Strict arithmetic
uses the archived endpoint products, with no uncertainty model for
the input floats. Flag small positive separations near the original
tolerance. A strictly losing target cannot pass the original unique
positive winner requirement.

Use all D-429 development disks and both paired directions. Report
the individual blocking rivals, margin bounds, subdivisions and
unresolved cases. Distinguish nearby from the full roster. Check
whether the direct target is positive and smaller at Pool. If so,
convexity excludes exact preservation of that positive score for
any nonzero coefficient. That strict inequality cannot establish
failure within numerical tolerance for arbitrarily small changes.
The location bound uses the full observed score, independent of this
direct-response diagnostic. No new fit, detector or holdout access.

## [Exclusion on the archived maps](../generated/P6_arc_lens_path.md)

The whole segment fails on every pair, including every nearby
comparison. No subdivision was needed. At 135499/113 A and
38709/210 A the nearest score stays nonpositive. In the other
nearby comparisons a positive rival stays ahead. At 135499/114
trial 25 blocks the nearest trial 30 in both directions. These are
sufficient blockers. Another position can have an even larger score.

The direct signed response at each nearby target is positive at
both endpoints and strictly smaller at Pool. Every nonzero mixture
therefore has a smaller direct score than Native in exact arithmetic.
The location exclusion does not rely on that loss. The conclusion
does not cover mixing covariance before inversion, different
weights for each trial or a different physical pattern.

Do not search this segment. A different test would constrain a
specific error direction while preserving nominal template response.
[D-402](P6_arc_exterior_warning.md) already showed the limits of
using disagreement as a warning. Such a test must account for
misalignment and reduced information even at unit nominal response.

Replay with full history and D-429 inputs at bfc1127 using the
[script](../../scripts/s3_arc_lens_path_report.py) at a71bcf3 or later.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_path_report.py | diff -u docs/generated/P6_arc_lens_path.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_path.py
```
