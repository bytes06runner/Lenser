# D-430 · Independent checks

Static review confirmed the clipped-square bound, interior extrema,
quadratic verification, exact endpoint comparisons and interval
coverage. Tests cover interior minima, sign changes, rival switches,
ties, invalid energies, mixed zero and positive-rival exclusions,
near-tolerance separations and exhausted subdivision depth.

An independent standard-library calculation from the D-429 records
and D-409 geometry checked the endpoint scores and obtained the same
[exclusions](../generated/P6_arc_lens_path.md) with conservative
numerator and energy bounds. It also checked the positive-rival
inequalities with cubic Bernstein coefficients, and confirmed
the direction of change of the nearby direct scores.

The calculation uses the binary input values as exact rationals.
It cannot bound uncertainty in earlier fits. The Close flag uses
the conservative D-419 response tolerance. The strict mathematical
witness branch does not guarantee a tolerance-qualified detection
and was never needed on these maps. Rounded separations are for
display only. No parameter choice or detector update follows.
