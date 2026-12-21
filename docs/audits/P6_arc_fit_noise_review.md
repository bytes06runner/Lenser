# Control noise and fit review

## D-366

Static review checked the cell order, interaction, native covariance,
cost sign, conditional risk and branch rule. It identified two gaps.
The producer blanking check stops at the input array, so the report
now repeats the full fit with both missing and zero fills. That
`--verify-masks` run matched every state, including operators and
covariances. The route now rejects incomplete galaxy metrics.

An independent calculation using the original development inputs
reconstructed the first sorted control disk in both streams. It checked
blanking, the crossed cell errors, fresh-input risks, operator
disagreement, interaction and projected effects. A separate aggregation
of the archive agreed with the [site and galaxy leaders](../generated/P6_arc_fit_noise.md).
Only one site received the independent raw replay. The producer's
native replay covered every control. The shared component is conditional
on these selected simulations and cannot establish a cause.

## D-367

The design review checked the fixed peak and weights, signed source
penalty, geometry switch and joint replay. A synthetic end-to-end
test now exercises the producer with known endpoints. The producer
also compares the linear predictions with direct coefficient solves.

A separate reviewer recomputed the [summary](../generated/P6_arc_anchor.md)
from the committed archive, including the parent digest, control
identities, crossed effects, energy closure, feedback counts and
unique leaders. The reviewer agreed with the route and located the
bank A exceptions at the same disk under both anchors. This arithmetic
review did not independently rerun the raw fits. The geometry gap is
measured on mean input, with geometry learned from noisy data.
Switching anchors repeats sites and adds no independent galaxies.
