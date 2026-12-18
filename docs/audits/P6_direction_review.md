# Development checks for the location and score experiments

A separate reviewer recomputed the summaries from saved records. The
fresh comparison used an independent implementation without project
imports. These checks cover development. The phase audit remains open.

| Question | Evidence | Status | Scope |
|---|---|---|---|
| Does the exact-location diagnostic match the earlier images? | [Direction](../generated/P6_direction.md) and the parent archive | PASS | Matched galaxy identifiers, nearest coordinates, scores, maxima and cutoff. Privileged truth used for diagnosis only. |
| Does the revised score match the stated loss? | `tests/test_refinement.py` and independent augmented least squares | PASS | Fixed derivatives and unit strength. A fixture shows how the previous multiplier can change the winning location. |
| Is the fresh comparison separate? | [Score archive](../../results/p6/s3_refined_v1.json) | PASS | Separate galaxy IDs and no matching scene, source or image hashes with earlier location groups. Negative cuts locked before evaluation. |
| Do the counts and intervals reproduce? | [Fine search](../generated/P6_refined.md) | PASS | Independently checked cutoffs, hits, negative alarms, quiet companions, controls, cross-galaxy ranks and paired resampling. |
| Can the simulation and GPU optics be replayed? | `scripts/s3_refined_check.py` | PASS | Reproduced every image hash. Rebuilt double-precision maps on a seeded subset and every image reaching either fine cutoff. Winners agreed. This check shares the score implementation. |
| Do the conditional bounds follow? | [Signal calculation](../generated/P6_signal_budget.md) | PASS | Reviewer checked the square completion, projection inequalities and counts separately. The bounds apply to fixed fits with only the injected change. |
| Did the revised search meet its scientific criterion? | [Paired comparison](../generated/P6_refined.md) | FAIL | No random-area recoveries. The collapsed interval cannot demonstrate equivalent population rates. |

No sealed data, real-lens detection claim or paper promotion.

## Background and masked-aperture checks

- **D-237 and D-239.** A separate reconstruction checked training
  disjointness, covariance shrinkage, calibration, negative errors,
  ranking and hits. Review caught equal-distance positions entering
  through roundoff. The [corrected replay](../generated/P6_map_guarded.md)
  excludes the entire boundary and reproduces the independent result.
  False alarms remain above the intended limit. Reject for promotion.
- **D-238.** Review confirmed the sign of the finite deflection, optical
  separation and masked initialisation. Independent reconstruction from
  the [saved pixels](../generated/P6_patch.md) reproduced the scores and
  paired comparison. Zero-filled smoothing and different brightness
  scales could confound the comparison. Keep the initial run for audit.
- **D-240.** The [matched repeat](../generated/P6_patch_matched.md)
  preserves the observed pixels, apertures, true changes and positions.
  The exterior normalisation agrees across arms within each exposure.
  Independent recomputation from the pixel arrays reproduced ordering,
  errors, alignment and the paired interval, excluding all copies of
  same-galaxy comparisons. Unit tests cover optical support at every
  archived position, invariance to hidden values and the noise correction.
  The ranking change remains inconclusive. The true coordinates were
  supplied and the same galaxies were reused. No detection claim.
