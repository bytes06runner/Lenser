# D-405 · Review of uncertainty attribution

**Verdict.** The [results](../generated/P6_arc_shared_blocks.md) support
different contributions by galaxy. The nearby pooled ordering is
sensitive to which source galaxies are included.

- A static reviewer checked the [producer](../../scripts/s3_arc_shared_blocks.py),
  masks, exposure identities, component definitions and signed normalization.
  The measurement check confirms a shared input. It cannot validate
  measurement accuracy. The lens term includes coupling to the source.
- The producer checks the individual blocks with D-370 tolerances.
  Each sum must admit a Cholesky factorization. Triangular solves and
  direct linear solves agree on component projections and energies.
  The report verifies signed and profiled rankings, including ties.
- A separate reconstruction from the committed arrays without project
  imports reproduced the [trial rows](../generated/P6_arc_shared_blocks.csv),
  fixed and free contrasts, switches, paired outcomes and omission tables.
  It also verified D-404 endpoints and that averaging the signed source
  and lens contributions across patterns recovers the earlier weighting
  effect before RMS. All injections pooled favor source, while nearby
  injections pooled favor lens. This distinction persists after
  excluding direct held noise. Neither ranking is a physical diagnosis.
- The initial focused test collection reached the import recursion
  limit. Loading the older covariance dependency first fixed collection
  before replay. No measurement used a failed test configuration.

The earliest disks used both exposures during selection. Fits remain
sensitive to exterior noise. All comparisons reuse development scenes.
No change to the detector, null calibration or sealed holdout.
