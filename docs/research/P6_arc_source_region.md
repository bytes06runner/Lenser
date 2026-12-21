# D-401 · How fragile is the shared feasible region?

[D-400](P6_arc_source_feasibility.md) found a positive conditional
optimum for cubic reconstruction. Check the whole set of common
retained fractions before interpreting this result. All fractions
are properties of simulated projections at frozen fits.

## Fixed tests

Intersect the unit square with the linear inequalities of every
nearby injection. Start with the paired-control case, then require
each nearest response to exceed the maxima of all available controls
under the same basis and fractions. The latter is an exploratory
check of cross-scene separation on a common score scale. These
scores have no external calibration. Retain the null and every
location constraint. Verify paired inequalities against D-400.

Clip each polygon edge at a sign change. A positive area and a
strictly interior witness are required for a positive verdict. Check
with a direct optimization of the worst gap. Verify invariance to
constraint order and re-evaluate the witness by explicit profiling
of every trial, including all controls. For a feasible polygon give
the ranges of each coordinate, area as a fraction of the square and
the largest possible radius of an axis-aligned square that fits
inside. This radius measures common absolute tolerance to errors in
both fractions. Include domain boundaries. It is a supremum, and
the area is geometric, without any implied probability distribution.
Check the equal-fraction diagonal separately. Distinguish an
infeasible native arm from a thin but feasible cubic arm.

If a gain depends on residuals of a specific sign, test whether it
can survive changing that sign in the *direct noise term only* while
retaining the same fractions in both versions. Apply that check
jointly across the original and reflected noise with all controls.
This reflects one realized projection and keeps noise-dependent fits.
It is neither a new observation nor a draw from a calibrated law.
Do not promote a cancellation to a detector.

For the inscribed square use the [Chebyshev center construction](https://web.stanford.edu/~boyd/cvxbook/bv_cvxslides.pdf#page=104)
with coordinate-wise perturbations bounded by r. For each normalized
gap a + b u + c v the smallest possible gap in the square is
a + b u + c v − r (|b| + |c|). This follows by minimizing over
each coordinate separately.
