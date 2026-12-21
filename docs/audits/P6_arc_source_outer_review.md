# D-390 · Review of conditional reversals

The independent D-389 calculation previewed the [regional and
control counts](../generated/P6_arc_source_outer.md) before the
report was written. They agree by coordinate and nearby site.
This is exploratory reuse. Each comparison holds all other inputs
fixed. An outer factor can change the sign without having the
largest RMS magnitude.

The script checks all finite differences against the energy of
coefficients that contain that coordinate in an orthogonal binary
expansion. Regression tests cover each coordinate, joint dependence,
ties and vector-valued contrasts. Original signed averages are
recovered with D-388 weights. Counts over edges use uniform weight.
No physical misfit or localization improvement follows from this test.

```sh
.venv/bin/python scripts/s3_arc_source_outer.py
```
