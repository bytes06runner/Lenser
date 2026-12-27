# D-443 · Backup exposure support

Implement the [locked plan](P6_D443_plan.md) using only the existing
D-442 cohort and schedule. In each block, period and filter count
distinct exposure roots after the same inward cut as before. Keep
opportunities with at least two in each period. The stricter joint
test requires a visit on each side that independently supplies
at least two frames in each of the two bands at that location.
It does not combine support from different blocks. Deduplicate
centres across all blocks. The adjacent-pointing diagnostic is the
difference between joint support and this stricter count.

On joint support before the stricter visit test, sum durations
over the accepted exposures covering the centre on each side
within each block and filter. Report the minimum, median and
maximum of shorter over longer total duration. Zero support has
no ratio. No conversion to precision or inferred noise. Repeated
frames can have common defects. The [CANDELS reduction study](https://doi.org/10.1088/0067-0049/197/2/36)
motivates redundancy but does not make it sufficient.

Before reporting counts, require the saved schedule, roster,
single-frame baseline and pointing geometry to reproduce. The
shared catalogue and exposure processing remain sources of
dependence. No images, downloads or detector operations.

## Finding and reproduction

[Geometric redundancy](../generated/P6_field_redundancy.md) is
widespread even at the largest illustrative margin. In UDS
some positions at the intermediate margin require pooling
neighboring visits. A time ratio near unity does not establish
matching precision. Detector persistence, roll, dither offsets,
masks and source structure can affect centroids. These observations
are inputs to the original survey. Keep internal and external
checks separate.

At producer `a568b1a` in a separate clean checkout with the
same D-442 inputs and no existing result, run
`.venv/bin/python scripts/s3_field_redundancy.py`. For an
archive-only comparison in the current checkout run
`.venv/bin/python scripts/s3_field_redundancy_report.py | diff -u docs/generated/P6_field_redundancy.md -`.
