# D-385 · Fit dependence on common pixels

[Protocol](../research/P6_arc_anchor_effects.md) ·
[Results](../generated/P6_arc_anchor_effects.md) ·
[Fixtures](../../tests/test_arc_anchor_effects.py)

The producer regenerated the original development fits and matched
the D-377 native scores and terms. It required reciprocal D-384
exposure identities, matching grids, disjoint optical supports,
identical noiseless inputs across anchors and equal mean pixels.
The report joined the injection and control masks by digest and
verified grid distances against the prior development geometry.
The extra known position was excluded from trial templates.
A no-halo control is paired by site, not assumed to be the same
observed image as the injection.

Whitened scores were checked against direct solves with weights on
both image regions. The same prediction was applied to data and
templates in every intervention. Noise in the mean was shared
between fits. The change covariance calculated from the weight
difference was checked against the expanded cross-covariance formula.
Neither calculation includes the variability of nonlinear refits.

Code review checked pairing, factor order, the sign convention and
the reading rule. The report checks marginal allocations against a
subset expansion, reversed labels, reversed factor order and every
pairwise contrast. It distinguishes unique reversals from changes
in tied winner sets. The additional regional table is descriptive.
Fixtures cover differing masks, identical operators, common offsets,
interactions, ties and contaminated controls.

A separate calculation without project imports reproduced D-384
endpoint rankings, D-377 signal closure, the nearby component
ordering, signed reversals and the matched control checks. It
checked the archived change covariance for definiteness. Raw
detector weights were not archived, so the independent calculation
could not reconstruct that covariance from scratch. Both reviews
used the same previously examined development sample.
