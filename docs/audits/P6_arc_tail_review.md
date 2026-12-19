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

## Image-only restart review

Independent review checked the parameter dimensions, slope reset,
normalization, shared weights and stable selection before the search.
The original initial vector is used as in D-298. Its continuation
is checked separately. The preliminary joint initializer also computes
diagnostic scores which never enter the choice. A status omission
affected the auxiliary detector-plane fit in the D-303 producer.
The separate verification script replayed every initializer, checked
all auxiliary and source statuses and matched both original digests.
The paired script performs this check before scoring.

JSON serialization sorts dictionary keys. The report explicitly
reconstructs the frozen start order before replaying the tie break.
It compares the original weighted mean-square error with D-301,
the original fit and score map with D-298 and the full new peak
with the selected reconstruction at the old site.

An independent recount from the saved development files reproduced
each choice from the padded objectives, the drop in the prior alarm
maxima, the higher boundary peak and the unchanged injection distances.
The D-304 control and positive have separate noise draws. The original
and restarted fits on each exposure share that image. Neither panel
provides an independent test of reliability.

## Location contrast cross-check

The D-305 run checked both simulated exposure hashes and reproduced
the fitted brightness objectives at the saved lens parameters.
A separate comparison matched every original term to stream B of
the earlier D-293 injection archive and both sums to their D-304
candidate maps. The first galaxy changed its best nearby candidate.
Both candidate pairs are shown to keep that switch visible.
The direct noise term excludes changes in the fit induced by noise.

## Noise crossing

A separate calculation read the stored exposures and the D-262
position records. It reconstructed the stream assignment, checked
each selection from the ordered objectives, compared every original
score map against D-293 and maximized over mass before location.
The resulting sites and distances agreed with the report. Identical
site indices do not imply identical mass. The shared random draws
are intentional and cannot count as independent observations.
