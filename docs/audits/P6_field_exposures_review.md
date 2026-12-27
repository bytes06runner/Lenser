# D-441 · Independent field and visit review

Separate reviewers checked AEGIS and UDS against the
[published parent programmes](https://doi.org/10.1088/0067-0049/214/2/24).
The UDS supernova contribution must be excluded as well as the
primary surveys. The conservative programme union can exclude
shared inputs without claiming an exact original input list.

Each reviewer independently reconstructed the original bright
roster. Both reproduced the [coverage counts and visit pairs](../generated/P6_field_exposures.md)
using a tangent-plane projection and polygon containment.
The producer instead takes signed dot products against normals
of spherical edges. The independent CADC counts matched the
response lengths. Raw and calibrated observations agreed. Tests
exercise longitude wrap, reversed vertex order, malformed footprints,
duplicate or inconsistent products, vetoed programmes, the date
boundary, mixed filters, missing and overlapping visit windows.

Reviewers confirmed the [AEGIS](https://www.stsci.edu/hst-program-info/visits/?program=15103)
and [UDS](https://www.stsci.edu/hst-program-info/visits/?program=15363)
visit intervals against the archive and independently reproduced
which exposure roots were outside the follow-up. Those roots came
from other programmes. The check used individual exposure IDs.
An absent association ID does not establish a separate visit.
Repeated filters in a visit do not count as additional visits.
The per-programme removal check eliminates all same-band repeats
in that field when its contributing programme is withheld.

Blank quality flags do not guarantee usable pixels. Footprint
edges, common registration errors, different amounts of light
through the filters and repeat visits to a small part of the sky
limit inference. No validation of centroid uncertainty, identity,
localization accuracy or improved halo recovery. The
[method](../research/P6_field_exposures.md) records the exploratory
inspections and the checks added after seeing the initial counts.
