# D-439 · Are the detection positions independent measurements?

## Protocol

The [D-438 finding](../generated/P6_field_ambiguity.md) left
deblending unresolved. The [plan](P6_D439_plan.md) requires validated
positions and footprints before identity assignment. Approval
covers detection tables and conditionally masks, without science
images. Check whether masks could advance the gate before fetching
them. No threshold search or detector measurements.

The [3D-HST documentation](https://irsa.ipac.caltech.edu/data/COSMOS/images/3D-HST/3dhst_readme_v4.1.pdf)
describes dual-image photometry based on combined near-infrared
detection. [Skelton et al.](https://arxiv.org/abs/1403.3689)
describe alignment and the detection workflow. Reprinting a
centroid can introduce rounding differences without yielding
independent information. [SExtractor](https://sextractor.readthedocs.io/en/latest/Position.html)
distinguishes object shape from position uncertainty. Even formal
photon errors omit some systematic effects.

Inspect the approved v4.0 detection file headers, match each
complete table to its [photometric release](P6_field_photometry.md)
by field and ID and retain every row. Require equal ID sets,
positive distinct identifiers, valid coordinates and the full
documented layout. Compare the actual extractor column names for
position, centroid error, shape, flux error and flags. Check the
source roster against the frozen input hashes. No new sample cut.

The first records showed different decimal precision. Describe
the maximum per-axis pixel difference and angular distance by
great-circle separation. For a representation check only, compare
each printed component using the sum of half the last printed unit
of each number plus half the larger adjacent binary32 spacing at
each endpoint. This conservative envelope allows for conversion
of both values. Report departures as well as agreement. It is
a compatibility diagnostic. It neither establishes the storage
type nor supplies a physical position uncertainty. Inspect flag
agreement separately. No decision about sky identity depends on
how many values fall within this envelope.

Require documented independence of observations or validated
centroid errors plus registration evidence. If absent, do not
estimate a match radius from rounding scatter or use shape as
an error ellipse. Stop before masks or membership. Preserve the
sealed holdout and the original detector.
