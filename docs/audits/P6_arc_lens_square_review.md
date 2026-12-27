# D-432 · Audit of exposure-specific bounds

Static review checked the rank-one inverse, energy positivity,
draw order, uniform endpoints, positive rival requirement, ordered
corner products including repeated corners and area accounting.
The original bound and additional concavity check agree. The latter
uses the positive energies validated in the main search.

An independent calculation using standard-library fractions and
the pinned D-431 archive obtained the same exclusions without the
report or project imports. It used both recorded observations
and component sums. A corner bound based on convexity left
135499/113 B open. A concave lower bound on the score difference
closed that case. This second argument was added after seeing
the primary result and reviewed separately. The original rows
were unchanged. The finished [report](../generated/P6_arc_lens_square.md)
repeated byte for byte.

Tests include a mixed corner missed by tied strengths, an interior
win, a tie that must stay unresolved, variable energy requiring
subdivision, invalid bounds and a direct rank-one example. The
certificate concerns strict nearest wins for the specified family.
It cannot measure performance on unseen galaxies.
