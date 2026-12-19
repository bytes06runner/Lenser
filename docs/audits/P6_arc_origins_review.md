# Review of arc reconstruction diagnostics

The scope is exploratory development on previously inspected simulations.
This is a numerical and methodological review, separate from the phase
audit. Tables are linked to their full archives.

| Check | Evidence | Finding |
|---|---|---|
| Peak attribution | [Components](../generated/P6_arc_origins.md) | PASS for score replay. A separate reviewer reconstructed peak selection and the relative contributions. Correlated terms and selection prevent a causal interpretation. |
| Numerical gap | [QR](../generated/P6_arc_qr.md) | PASS for agreement. Checked scales, losses and per-candidate gaps. The same optimisation procedure generated the solutions. Agreement does not extend to all subsequent fits. |
| Fixed deflections | [Mapping comparison](../generated/P6_arc_lens.md) | PASS for replay. Independent review checked the archived identities, paired comparisons and simulation checks. The comparison at fixed translation avoids attributing a recentering effect to the lens. Projection remains an oracle calculation. |
| Wider search | [Blind fitting](../generated/P6_arc_wide.md) | PASS for replay. Independent checks recovered alarm counts, controls and rankings. Additional hits across placements involve the same galaxy. The random-area gain coincides with a lower cutoff. |
| Competing positions | [Matched resampling](../generated/P6_arc_competition.md) | LIMITED. The old negative alarms disappear but new ones replace them. There is no clear injection-specific margin gain. The tails are based on few groups. |
| Known galaxy and lens | [Conditional likelihood](../generated/P6_arc_known.md) | PASS for numerical replay. A reviewer independently matched the archived comparisons and found the negative cutoff caveat. The expectation is checked by a Gaussian divergence calculation and moment-matched quadrature. |
| Fitted source comparison | [Paired searches](../generated/P6_arc_partial.md) | PASS for numerical replay. A reviewer used separate calculations on the archived maps to reproduce cutoffs, hits, control locations, ranks, positivity checks and paired intervals. Conditional scores agree to numerical precision across platforms. Image and fit digests differ. |
| Calibration sensitivity | [Intervals](../generated/P6_arc_calibration.md) | LIMITED. The reviewer identified sparse discordant pairs and an unstable upper tail. The exact paired test conditions on the observed cutoffs. Recalibrating each resample explores additional uncertainty. |
| Recentring | [Implementation](../../src/lenser/bounded_profile.py) | PASS for the change of variables. All retried light fits passed the original gap requirement. These estimates use normal equations and have no independent rectangular check on the wide grid. |
| Candidate-specific source fit | [Fixtures](../../tests/test_arc_profile.py) | PASS for the reference objective and small numerical tests only. Independent review noted that profiling can raise scores on negatives. Deployment requires matching the grids and weights in the caller and checking accuracy for full-size fits. |

The initial private worker stopped in calibration before producing a full
archive. The subsequent private run produced all batches without an
incomplete marker. The precision tolerance was unchanged. The verification
covers the saved measurements and their internal consistency. It does not
validate detections on observed lenses or establish generalisation.

## Development replay and review

- [Candidate-specific refitting](../generated/P6_arc_probe.md). The
  private CPU worker completed all blocks. The individual checkpoints
  matched the final records and worker provenance. Reversed endpoint
  checks agreed. Direct projection checked the fixed-light scores.
  Separate numerical review recovered peak distances, margins and
  stability from the stored results. Dense nonnegative least squares
  provides a second solver on small fixtures only. A full independent
  alternative-loss calculation is still outstanding.
- [Review rule transfer](../generated/P6_hst_transfer.md). Independent
  replay identified a class mix effect and a missing check against
  learned confidence. The final replay reports the original safeguards,
  conditional intervals, locked cuts and counts by class. Do not
  promote the rule. This classification task is separate from the
  location experiments.
- [Repeated winners](../generated/P6_arc_repeat_peak.md). Independent
  recomputation from the original batches recovered the group counts,
  controls and paired ranges. The revised table distinguishes repeated
  winners outside the tolerance from all repeats.
- [Local contrast](../generated/P6_arc_local_contrast.md). Independent
  recomputation agreed on counts, bootstrap and positivity sensitivity.
  The reviewer caught sensitivity at the radial boundaries. The added
  equality check changes the counts but leaves the lack of located
  alarms unchanged. Neither version supplies a discovery threshold for
  real images.
