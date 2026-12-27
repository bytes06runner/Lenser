# D-452 · What can Lenser defend today?

**Decision for owner review.** Keep Phase 6 open. The reliability study has
audited material for a paper. The requested claim that a better model
locates small haloes remains unverified. No extension has been dropped,
no phase change has been made and no submission is authorized.

This is a records review against the [scope plan](P6_D452_plan.md).
No predictions, raw images or reserved splits were accessed. No new
statistical analysis, model training or independent replication was run.
The [claims register](../claims.md) controls wording. A previous PASS
is specific to its stated question.

## Evidence ledger

| Question and status | Trace back to existing evidence | Wording and uncertainty to retain |
|---|---|---|
| Did the original stress tests work as predicted? C015, registered | [Plan](../preregistration.md), [results](../../results/p5/confirmatory_v1.json), [audit](../audits/P5_audit.md) | Report the complete family, adjusted decisions, effects and robustness by unit, including unsupported P-2. C2 has no model. Keep P-4 composition and the pooled P-6 interpretation explicit. |
| Why does confidence mislead? C016–C018, exploratory | [Post hoc](../../results/p5/posthoc_v1.json), [descriptive](../../results/p5/descriptive_v1.json), [recheck](../audits/P5_recheck.md), D-116 | Separate within-class from pooled ranking. The brightness baseline is competitive on many shifts. Keep the exception and the approximate nature of the signal calculation. No causal claim. |
| Did the initial fixes help? C019–C022 | [Temperature and pooling](../../results/p6/s5_fix1_fix2_v1.json), [augmentation and adaptation](../../results/p6/s5_fix3_fix4_v1.json), [condition calibration](../../results/p6/s5_fix5_v1.json), [audit](../audits/P6_audit.md) | Keep S5 paired changes and correction within each fix. State the temperature order and scratch-model reversal. Pooling has a mathematical advantage over average member loss. Label the uniform-guess comparison exploratory here. Do not infer a joint winner. |
| Did the repairs generalize? C023–C024 | [Registration](../preregistration_v2.md), [family decisions and replication](../../results/p6/stage2_stats_confirm_v1.json), [recheck](../audits/P6_recheck.md), D-157 | The registered generalization bars were missed. Include clean cost, adjusted families, seed consistency and galaxy clustering where applicable. C023 now labels the abstention mechanism post hoc. C024 replicates the probability-error pattern as a comparison of point estimates. It does not imply chance accuracy. |
| Could the simulations still contain information? C025–C029 | [Controls](../../results/p6/stage2_checks_v1.json), [diagnosis](../generated/P6_diagnosis.md), [recheck](../audits/P6_recheck.md) | K1 is descriptive with shared source caveats. Use K2's seed and image uncertainty and fixed-lens caveat. Keep the unsupported contrast explanation and H-M5c result. Inconsistent seeds do not show equivalence. Training coverage is a hypothesis about mechanism. |
| Have we beaten another model? C011–C013 and later comparison | [P3 evidence](../generated/P3_evidence.md), [audit](../audits/P3_audit.md), [updated table](../../README.md#image-classification-compared-with-ml4sci-deeplense) | The recipe gain is internal and post hoc. Both the strongest archived transformer comparison and the revised recipe comparison are post hoc. No paired external advantage or whole-model win. |

Use the [decision log](../decisions.md) corrections D-116, D-156 and
D-157 where they supersede earlier notes. Keep original audit exceptions
visible. Before paper use, generate the exact intervals and decisions
from the registered evidence, recheck wording and complete the novelty,
bibliography and reproducibility reviews. This ledger is not a new audit
or authorization to promote exploratory claims.

## Stage 3 accounting

- The [proposal and amendment](P6_stage3_plan.md) describe the larger
  classifier study. The bank, renderer, teacher, recovery and student
  pilots exist. The [development review](../audits/P6_stage3_development_review.md)
  limits the teacher calibration and posterior claims. D-165 records
  subsequent device recovery. Successful restoration says nothing about
  statistical validity.
- [Teacher comparison](../../results/p6/s3_compare_development_v2.json)
  and [bank comparison](../../results/p6/s3_bank_development_v1.json)
  used development scenes. The teacher-off choice traded probability
  quality against smooth-image false alarms. The bank screen failed.
  The comparisons reused triplets and shared randomness. Their scene
  intervals do not cover fresh training seeds.
- The [blind search](../generated/P6_arc_scale.md) applied thresholds
  to previously examined galaxies. An increase at a known site, an
  alarm anywhere, a correct position above threshold and a false alarm
  on a smooth image are distinct events. Later local tests revisited
  selected sites. The [prior-use ledger](../generated/P6_arc_source_inventory.md)
  and [D-434 review](../audits/P6_arc_correspondence_review.md) retire
  them from method selection.
- No final v3 registration, candidate freeze, matched ablation suite,
  v3 head-to-head or v3 verdict was established. A missing comparison
  is untested. The new [source requirement](../generated/P6_field.md)
  is unresolved and [D-451](P6_field_outskirts.md) closed the current
  position-calibration route. A catalogue row is not an independent
  evaluation galaxy.

**Recommendation.** Keep the superior-model goal. Plan the [D-453
comparison and venue decision](P6_D453_plan.md) before spending compute.
A separate reliability paper is available for owner consideration only.
It would explicitly defer the unfinished work and make no localization
or overall superiority claim.
