# D-392 · Bound verification

An independent calculation without project imports read the D-387
archive, used the reported nearest indices and matched every
[reported bound](../generated/P6_arc_source_hull.md) and common
rival set. The nearest indices and trial identities were previously
checked against the development grids. Direct single-map and rival
bounds certify the nearby full-family results. An independently
formulated linear program resolved cases with loose simple bounds.
The previous paired bounds also matched.

Tests include a negative optimum without a common rival, a positive
interior solution, ties and invariance to map-specific constant
offsets. The conclusion is limited to the listed maps with one
simplex weight vector per site across locations. No inference on
real galaxies or independent detection performance is justified.

```sh
.venv/bin/python scripts/s3_arc_source_hull.py
```
