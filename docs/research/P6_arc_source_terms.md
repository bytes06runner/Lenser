# D-393 · Which error terms keep the nearest trial out of reach?

Use the conditional branch of [D-392](P6_arc_source_hull.md).
The [D-375 replay](../generated/P6_arc_wide_rerank.md) removed
error terms on individual noisy fits. Here both fits score the
same mean image, and we examine the attainable margin across
complete and mixed maps. Do not compare counts as repeated tests.

At fixed fitted operators retain signed injected term plus negative
half-energy. Add each combination of direct noise and smooth
mismatch. Check against explicit subtraction from the measured
map. Require zero signal on controls, unchanged costs, recovery
of D-392 for the full score, consistent identities, and the same
simplex checks for each intervention. Report best single maps
separately from any blend. Track common rivals and matched control
maximum changes. Compare controls map by map without selecting
weights on controls or defining a true location for them.

If removing smooth mismatch alone leaves a common rival, a
correction restricted to that term need not suffice. If both
removals leave a deficit, audit the signal response and template
cost at the persistent rivals. Preserve noise-dependent fits.
These counterfactuals cannot be used at inference.
