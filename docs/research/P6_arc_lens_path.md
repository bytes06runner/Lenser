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
