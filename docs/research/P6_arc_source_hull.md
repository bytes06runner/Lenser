# D-392 · Could recombining the archived search maps recover a nearest win?

## Before the calculation

[D-391](P6_arc_source_pool.md) excluded mixtures of two precision
scores at each starting fit. Extend the question to all measured
scores from [D-387](P6_arc_source_design.md). We deliberately allow
more freedom than a real search. The trial index nearest the
injection is supplied for this upper bound only.

Use one record per site. Start with the original parent fits, then
allow all D-385 combinations of predictor, covariance and template,
then the full D-387 crossing. Require ordered scores, trial
identities and paired controls, and reproduce D-391's two-map
limits. Report all sites. Only nearby injection sites define
the primary question. Controls have no true location.

For map i and rival j form Aᵢⱼ = qᵢ(nearest) − qᵢ(j). A convex
mixture uses the same nonnegative weights summing to unity at all
locations. Bound its best possible minimum margin via

    max over x of min over j (xᵀ A)ⱼ = min over y of max over i (A y)ᵢ.

This is the [finite matrix game duality](https://www.cs.cmu.edu/~yangp/15-451/recitation9.pdf)
with x over maps and y over rivals. Check feasible objectives on
both sides, the best single map, monotonicity as maps are added
and the upper bound from a single common rival. Preserve the
D-391 tolerance. A negative upper bound rules out a unique nearest
win in this family. A positive margin uses simulator truth and
does not describe a deployable estimator.

If even the full family misses nearby sites, use the earlier
[D-375 error separation](P6_D375_plan.md) on these same fixed
fits to check what would be possible after removing simulated
smooth residuals, direct noise, or both. Retain the penalty.
Otherwise check feasibility under common weights with paired
control and signal constraints. Never use these optimized
weights as predictions or evaluate a holdout.

## Reading the [limits](../generated/P6_arc_source_hull.md)

All nearby sites have a competing trial that wins against the nearest
on every full-family map. That strict ordering alone rules out any
convex blend with location-independent weights, even if an oracle
chooses different weights for each image. The result covers the
listed finite maps. New reconstructions, new trial patterns and
nonlinear scoring can fall outside the bound.

The full-family gap is smallest at 38709/210 where trial 9 beats
the nearest trial 10. At 135499/114 there are many common rivals.
Follow the error-separation branch and preserve these disagreements.
