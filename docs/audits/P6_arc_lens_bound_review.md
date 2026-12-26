# D-417 · Residual interval review

A reviewer independently constructed the inequalities from the raw
D-414 archives and the D-409 indices without reading the implementation.
The alternative calculation agreed on the nearby intervals, control
limits, omitted-galaxy results, contradictory competitors and gap
signs. The D-416 endpoints were recovered. A second reviewer checked
strict ties, zero slopes, boundary handling, dual feasibility and
the grouped intersections against the displayed individual bounds.

The rational calculation is exact for its input floating-point
values. Displayed boundaries are rounded. The internal linear program
uses the same inequalities, so it checks the solution and cannot
by itself detect a mistake in the definition of a rival. Unit tests
include contradictory limits, a tie at a single fraction, a control
changing the upper limit, constant constraints and an empty domain.
The [report](../generated/P6_arc_lens_bound.md) replayed identically.

The original fit has a conflict on one pair even with no control
requirement. The no-halo fit admits a narrow range for nearby disks
only with access to the smooth component. There is no evidence here
that such a subtraction can be estimated from an observation.
