# D-413 · Audit of the second-exposure forecast

A design reviewer checked the selection rule, the shared target,
the opposite direction and the distinction between a score and a
correction. The implementation review identified a collision between
the nearest margin and a regional margin. The initial report stopped
before it could combine the two values. The fix keeps the nearest
margin and explicitly selects the other fields. A regression test
covers a regional win with a negative nearest margin. The corrected
decision logic was reviewed again.

A separate calculation used standard-library arithmetic on the
[D-411 archives](../research/P6_arc_positive_response.md) and
[D-409 geometry](../generated/P6_arc_refit_radius.md) without importing
the report code. It reproduced all primary table rows to displayed
precision, including omissions, absent leaders, the paired remainder,
reversals and regional losses. Adding the explicit decisions and
clarifying normalization left those rows unchanged. The primary
report reproduced byte for byte after the single-exposure extension.

The safety display evaluates the nearby group. Applying the control
and regional safeguards to the full roster would also reject the
transfer. The signs in the forecast table are averaged within disks
and galaxies. The safety table counts directions, which do not have
equal galaxy weights. Neither supplies independent sample counts.

The observed maps alone determine the leaders and candidate changes.
Truth enters scoring checks and attribution. The parent development
selection, clean hidden target and reused exposures prevent a claim
of independent detection. The numerical comparison checks archived
projections. It does not independently validate the simulator.

The independent calculation repeated the individual-exposure analysis
with per-fit energies. It confirmed the group errors at the leaders
and across the grid, the nearby omission failure, paired reversals
and location counts. For some offsets absent from the displayed
geometry tables the reviewer inferred distances from the grid and
reported positions. The report uses the original D-409 coordinate
loader. Their agreement checks the counts, not absolute astrometry.
Adding the all-trial rows left the leader values and counts unchanged.
