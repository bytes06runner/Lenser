# D-401 · How narrow is the shared feasible region?

[Design](../research/P6_arc_source_region.md) · [Previous bound](P6_arc_source_feasibility.md) · [Archive](../../results/p6/s3_arc_source_cubic_v1.json)

Same retained fractions for all nearby injections. All compares each to every control grid. Reflected additionally requires success with the opposite direct noise term at those same fractions. The diagonal forces equal fractions. Positive gap means feasible. Area is a fraction of the unit square. Ranges and radius are limits and may include ties at the boundary. This is geometry under supplied truth and frozen fits. It gives no probability or exposure-time estimate.

Basis | Controls | Best gap | Diagonal | Smooth range | Noise range | Area | Radius | Center smooth | Center noise
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
Native | Paired | -0.004741409 | -0.01999025 | N/A | N/A | 0 | N/A | N/A | N/A
Native | All | -0.004741409 | -0.01999025 | N/A | N/A | 0 | N/A | N/A | N/A
Native | All and reflected | -0.004741409 | -0.01999025 | N/A | N/A | 0 | N/A | N/A | N/A
Cubic | Paired | 0.001629867 | -0.01961502 | 0.04670888 to 0.05746431 | 0 to 0.003764265 | 2.024314e-05 | 0.001394185 | 0.05071052 | 0.001394185
Cubic | All | -0.0009539151 | -0.01961502 | N/A | N/A | 0 | N/A | N/A | N/A
Cubic | All and reflected | -0.0009539151 | -0.01964904 | N/A | N/A | 0 | N/A | N/A | N/A

## Additional check after review

For each available certificate, smooth retention must exceed the lower line and fall below the upper line. Each line equals intercept plus slope times noise retention. The lower line is higher throughout the unit interval.

Basis | Bound | Comparison | Intercept | Slope
--- | --- | --- | ---: | ---:
Native | Lower | 135499/114 vs trial 29 | 0.06244642 | 1.042387
Native | Upper | 135499/114 vs trial 23 | 0.0321453 | -1.038156
Cubic | Lower | 135499/114 vs trial 29 | 0.04670888 | 0.9351175
Cubic | Upper | 135499/113 vs control 40818/162 trial 11 | 0.04451192 | 0.03549503
