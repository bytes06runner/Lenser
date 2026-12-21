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
