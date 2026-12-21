# D-394 · Does fitting the strength remove the persistent rival?

[D-393](P6_arc_source_terms.md) left a wrong location ahead of the
nearest trial after taking out both direct noise and smooth error.
[D-376](P6_arc_template_strength.md) tested separate exposures.
Use the same strength calculation on the shared mean measurement
and the full D-387 crossing, including conditional covariance swaps.

[Erler et al.](https://arxiv.org/abs/1809.06446) discuss contamination
of template responses. [Tsang et al.](https://arxiv.org/abs/2401.16624)
motivate distinguishing profile and resolution from a simple
amplitude. The present operation scales a fixed template. It cannot
infer halo mass or change the simulated light paths.

## Before looking at the fitted scores

Use all archived trials, preserve paired controls and use the inherited
nearby subset. Recover the D-393 unit scores for observed and isolated
maps. For each trial maximize a q − a² E/2 at a nonnegative strength a.
Here E is the positive squared template norm, q is the signed linear
response, and the isolated version keeps only the signal projection.
The optimum score is max(q,0)²/(2E). A zero template requires zero
projection and gives zero. Check dominance over both the null and unit
scores and invariance under positive template rescaling.

Show unit and fitted unique nearest wins, ties for first, control
peak increases and D-392 feasible margins for the full family after
profiling each location on each map. Blending before profiling is
a different operation. For every nearby isolated common rival at
unit strength, give nearest minus rival ranges for q, penalty,
unit score and profiled score. A persistent strict advantage after
profiling implies better positive normalized response within each
such map. Avoid interpreting these values as cosines across fits.
Test whether the rival also dominates at every shared positive
strength via the signs of both linear and penalty differences.

These are repeated diagnostic calculations with truth supplied
for evaluation. Larger fitted peaks would require new calibration
for a search, as discussed by [Gross and Vitells](https://arxiv.org/abs/1005.1891).
Keep controls free of location labels and leave the detector intact.

## Reading the [results](../generated/P6_arc_source_alignment.md)

At 135499/114 the nearest trial pays a smaller penalty. Its projection
onto the isolated signal is weaker, and the advantage in cost is too
small at unit strength. When each trial gets its best strength, the
same rival wins on every map. A sufficiently large shared scale can
reverse a pairwise comparison because the quadratic penalty eventually
dominates. This says nothing about beating the full grid or the null.

There is a new observed nearest win at 38709/210 on a subset of maps.
The other nearby sites show no such win. At 135499/113 the optimal
blend margin is indistinguishable from zero. Avoid treating a tie as
a detection. At the more distant 38709/86 the previous occasional
nearest wins disappear. Every observed control maximum increases
relative to its own fixed score. The isolated control has no signal,
so fitting simply replaces a negative penalty by zero. The observed
control increase alone cannot estimate a false alarm rate.

The [earlier single-exposure study](../generated/P6_arc_template_strength.md)
also found a persistent isolated mismatch. Check whether the new
observed wins depend on which exposure supplies each fitted quantity
and whether a symmetric rule can preserve an advantage over controls.
