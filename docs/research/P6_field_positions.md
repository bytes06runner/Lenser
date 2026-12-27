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

## Finding and scope

The [full comparison](../generated/P6_field_positions.md) includes
every row, even those excluded from the bright roster. Both fields
pass the numerical compatibility check. No position-error columns
were present. Object size and flux errors do not provide this
missing information. Extraction flags sometimes differ. Their
cause is unresolved, so retain the release-specific flags used by
[D-438](../generated/P6_field_ambiguity.md).

An independent reviewer suggested a stronger **post hoc** check.
For each field try printing the detection values directly at
the decimal precision of each photometry cell and also after
conversion through binary32. The latter reproduces AEGIS and
the former reproduces UDS across all axes. The conversion
establishes a possible explanation, without identifying the
actual software path. There is no basis for treating the offsets
as repeated measurements or estimating a match radius from them.

Stop before masks. The identity question remains unresolved.
No eligible group list, detector evaluation or new exposures.
See [review](../audits/P6_field_positions_review.md) and
[the next evidence check](P6_D440_plan.md).

## Reproduction

With the [detection](../../data/manifests/3dhst_detection_v4_0.json)
and [photometry](../../data/manifests/3dhst_v4_1_photometry.json)
files under `data/raw/3dhst_detection_v4_0` and `data/raw/3dhst_v4_1`,
respectively, the clean producer at `1849ee8` ran the following
command before the archive existed. Only reproduce in a separate
checkout with those inputs. Do not replace the stored result.

```sh
.venv/bin/python scripts/s3_field_positions.py
```

The current checkout needs only the tracked archive and Git history
to compare the report.

```sh
.venv/bin/python scripts/s3_field_positions_report.py | diff -u docs/generated/P6_field_positions.md -
```
