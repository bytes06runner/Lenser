# D-442 · Independent checks of timing and geometry

Separate field reviewers checked actual visit codes and timestamps
against STScI execution reports, then recomputed the [paired
coverage](../generated/P6_field_epochs.md) from local records
independently of the new producer. The scheduled dates alone would
miss some UDS visits. The failed exposure set is still present in
CADC, so consult the [execution record](https://www.stsci.edu/hst-program-info/visits/?program=12064).
Its replacement falls in the late campaign. The [EGS execution
report](https://www.stsci.edu/hst-program-info/visits/?program=12063)
includes observations missing from the cone extract. No coverage
was imputed. Midnight crossings did not split any observation set.

Both reviewers reproduced the original rosters, individual period
counts, intersections by filter and block, cross-block unions,
inward-margin results, incomplete visit accounting and worst
single-visit losses. A separate tangent-plane check agreed with
spherical containment at zero margin. Tests check rotated vertex
order, RA wrap, failure and replacement, timing mismatch, duplicate
coverage and prohibited cross-block or cross-filter pairing.

This passes the geometric feasibility check. It says nothing about
detection scores, errors shared between periods, true source counts
or usability of the proposed calibration images.
