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
