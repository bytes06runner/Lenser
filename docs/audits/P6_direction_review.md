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
