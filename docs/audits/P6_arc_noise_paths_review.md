# D-382 · Coupled noise audit

[Results](../generated/P6_arc_noise_paths.md) · [Checks](../../tests/test_arc_noise_paths.py)

Static review checked the signed-source operator, incremental lens
term, shared cross covariance, projection of the physical response,
signs and archived endpoint mapping. A separate dense joint solve
on a fixture verifies the lens increment without subtracting the
same constructed operator twice. Tests include exact cancellation
and reinforcement. The covariance-only arm excludes realized noise
and never participates in a winner table.

An independent calculation on the archive confirmed rival identities,
endpoint agreement, signed allocations, mixed effects from shared
draws and nearby winners. The report divides by the original local
squared distance. Dividing by the total loss instead gives shares
of the loss and changes the percentages. The signal table checks
both banks for agreement and counts each view once.

The decomposition depends on fitting light first. It describes
propagated direct measurement noise, conditional on a fixed noisy
fit, with known smooth counts. It does not identify independent
physical causes or establish a detection gain on new images.
