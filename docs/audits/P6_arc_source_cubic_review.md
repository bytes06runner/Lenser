# D-398 · Cubic prediction review

The design reviewer verified the negative derivative, radial and
slope chain rules and the separate count and peak units. Unpenalized
lens columns can be rescaled without changing the fit, so a score
replay alone would miss some derivative mistakes. Tests compare
the derivative to independent sampling near knots and beyond the
grid, and perturb each lens parameter separately in detector counts.
The producer also checks a joint direction at each real fitted
state, reproduces the exterior brightness fit and original score
components, and checks triangular against direct solves.

A separate reviewer recomputed both [screens](../generated/P6_arc_source_cubic.md)
using the archived terms without project imports, checking exposure
and grid identities. Both failures, margin counts, the radius loss
at 38709/210 and weaker paired transfer at 135499/114 agree. The
independent check used archived errors. It did not rerun the
full reconstruction. Source prior effects and frozen geometry limit
interpretation. No sealed data were required.
