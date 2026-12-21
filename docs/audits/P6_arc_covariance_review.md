# D-370 · Review of the conditional uncertainty split

[Protocol](../research/P6_arc_covariance.md) · [Tables](../generated/P6_arc_covariance.md)

The design review checked that the held variance comes from the fitted
image, not the simulator scale used to restore residual counts. The
source covariance is conditional on the fitted geometry. The remaining
lens term is the additional uncertainty after projection against the
source. The code review checked factor order, template subtraction,
signed normalization, the triple interaction and parent replays.

The producer checks component symmetry and minimum eigenvalues against
a scale-dependent roundoff tolerance. Some nearly singular component
blocks have tiny negative computed eigenvalues within tolerance.
No eigenvalues were clipped and no diagonal adjustment was applied.
All totals passed the positive-definiteness and direct-solve checks.
See the condition ranges in the generated tables. The tolerance is a
numerical safeguard, not an uncertainty interval.

An independent archive review without producer or report imports
recomputed disk and galaxy effects, substitution energies, swap paths,
omissions and parent identities. It confirmed the split baseline,
the source lead for supplied-ray residuals, and mixed reversal verdict.
Disk results include exceptions where the source and lens interaction
leads even though it never leads the galaxy averages.

An independent raw replay covered the first sorted disk with every
pattern, anchor, arm and offset. It reused the established frozen fit
and D-368 residuals, solved for source uncertainty separately, checked
the actual lens update against covariance subtraction, and projected
with direct solves. The grid, support, raw contrast and covariance
hashes matched. No material discrepancies were found. This separate
replay did not cover the other disks.

Tests cover correlated hybrids, indefinite inputs, label and sign
ordering, isolated interactions, missing anchors, equal-disk means,
and every intermediate sign combination for strict reversal endpoints.
The same development galaxies appear repeatedly. The experiment
neither validates the weighting on new galaxies nor measures recovery
of injected halos.
