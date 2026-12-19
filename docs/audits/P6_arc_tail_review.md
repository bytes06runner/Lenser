# D-301 review of fixed no-halo directions

[Method](../research/P6_arc_tail.md) · [Tables](../generated/P6_arc_tail.md)

An independent design review recommended maintaining the method-specific
projected template and keeping the boundary controls separate. The
implementation review independently checked the algebra, calibration
ranks, file identity and the existence of different winning locations.
It found no blocking sign or projection error. It requested stronger
archive checks and tests for different winners and asymmetric ties.

The report now compares the calibration file with the original
version locked in Git. Synthetic tests cover different winners,
strict alarms, method-specific ties, partial coverage, invalid weights,
off-winner corruption and closure against a difference of squares.

## Interpretation limits

The simulated light is used only for diagnosis. The same selected
control supplies both the estimated lens and the direction of the
test. Extreme values are biased by selection. Neither the selected
images nor the methods give independent replicates of performance.

The finer grid preserves the outer node coordinates. Its linear
basis tapers to zero over a shorter distance outside those nodes.
The wider grid adds nodes and changes the effect of the smoothing
penalty near the old edge. The reported weighted coverage deficit
checks this distinction. The supplied projection is a particular
approximation, with a fixed radial slope. Its discrepancy cannot
bound the performance of every member of that lens family.

## Replay

All selected controls completed. The replay reproduced each full
score map, each projected energy ratio, both foreground fit digests,
the original stamp and exposure hashes and the simulated mean crop.
The readout reconstructs successive differences from separately
stored ray-specific terms. It also checks the solver gap for each
light fit. A separate calculation from the raw archive recomputed
the original peaks and the correlation with the brightness objective.
The wider and finer solves took longer than the local runtime estimate.
Avoid repeating this batch for routine report checks.
