# Small-halo searches on COSMOS development galaxies

| Question | Evidence | Verdict |
|---|---|---|
| Does the source adjustment improve random-placement detection? | [First comparison](../generated/P6_sensitivity.md) | FAIL |
| Does local noise reweighting meet the detection criterion? | [Separate comparison](../generated/P6_local_variance.md) | FAIL |
| Does the halo change the winning position near a selected edge? | [Paired repeat](../generated/P6_position_repeat.md) | PASS for exploratory localization |
| Is the repeat sufficient for single-image detection? | [Alarms](../generated/P6_repeat_detection.md) | FAIL |

Independent review reproduced the first experiment's filter algebra,
sign convention, angular geometry, parent parameters, group selection,
thresholds and intervals. A reporting gap led to adding recovery by
forecast group, explicitly exploratory. The first review could not
reconstruct individual early solver statuses from the archived summaries.

A separate reviewer independently recomputed the later cutoffs, counts,
paired exact test and net edge advantage using the standard library.
Galaxy identifiers and observation digests were disjoint across cohorts.
Bootstrap resampling with a different generator checks the range of
uncertainty without requiring identical endpoints.

The scope is the location experiments. Earlier classifier work used
the COSMOS development pool. No learned weights or sealed data entered
these searches. The successful position comparison concerns a selected
placement in a simulation. It gives no survey detection limit.

The [local pixel replay](../../scripts/s3_sensitivity_pixels.py) reconstructed
every recorded observation hash, edge placement, physical strength and
angular profile. It recovered an early joint fit that reached its limit
in the first cohort and a continuation limit in the local variance cohort.
The repeat had no incomplete fits. The replay shares the simulation library
and is a reproducibility check, independent of the reviewers' count checks.
