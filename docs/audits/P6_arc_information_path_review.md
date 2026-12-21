# D-380 · Nested measurement audit

[Reconstruction and checks](../../scripts/s3_arc_information_path.py) · [Report](../generated/P6_arc_information_path.md)

Static review verified detector variance, exterior noise propagation,
nesting, additivity and score construction. The producer rerendered
development exposures and verified projected moments against D-377.
It also saved a grid calculation from regenerated columns. Review
caught that the protocol requires the archived columns for reporting.
The report now builds a separate grid from the pinned D-377 record,
compares the two, replaces the regenerated grid in memory and checks
nesting again. The inherited extra column describes the parent. The
new appended columns are direct signal and noise. The injected center
never enters the grid.

Independent arithmetic on the saved matrices agreed on rival identities,
separations, loss shares, observed nearby counts, nesting and D-379
replay. Unit fixtures compare against dense operators, exclude the
center and guard cancellation in squared distances. The independent
calculation reused the saved measurements. No independent simulation
or fresh galaxies were added.

The smooth source and detector variance are supplied throughout.
Raw crop separations depend on the chosen template family and
fixed rival. Loss in squared distance is conditional on that contrast
and the noise model. It is neither a mass fraction nor a measured
recovery rate.
