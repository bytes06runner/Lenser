# Which controls had the most costly smooth fits?

D-302 · [Calibration archive](../../results/p6/s3_arc_modes_v1_cal.json) · [Fixed peak checks](P6_arc_tail.md). Exploratory follow-up after inspecting the extremes. A higher objective can reflect residual error, source smoothing cost or both. Ranks run from the largest down, with equal losses sharing the best rank.

Method | Controls | Strict alarms | Alarm loss ranks | Spearman, all | Spearman, excluding alarms
---|---:|---:|---|---:|---:
expanded | 80 | 4 | 1, 2, 3, 4 | +0.3667 | +0.2615
original | 80 | 4 | 1, 2, 3, 4 | +0.2466 | +0.1214

Correlations compare the archived brightness-fit objective with each whole-search maximum. Both depend on the same pixels. Removing alarms is a descriptive sensitivity check. Every case remains in the primary comparison. No loss cutoff or change to the search was tested.
