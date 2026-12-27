# D-452 · Decide the scope of the Phase 6 report

The [wider-image review](P6_field_outskirts.md) closes the present
calibration route in both fields. No further catalogue or instrument
screening is planned without new calibration evidence. No new experiment
is authorized by this note.

## Next work using existing records only

- Reconcile the [audited repairs and replication](../audits/P6_audit.md)
  and [claims register](../claims.md) against the registered questions,
  including any rechecks and corrections. Separate confirmatory findings
  from exploratory interpretation. Check that each candidate paper claim
  has a reproducible result, an appropriate uncertainty statement and an
  audit decision. Do not rerun or reopen any held data.
- Account for the [Stage 3 extension](P6_stage3_plan.md). List which
  planned tests ran, which remain untested and which development images
  were reused. Keep the [location result](../generated/P6_arc_scale.md)
  descriptive. Distinguish a larger score at a known injection, a blind
  alarm, a correct position and a false alarm on a smooth control.
- Submit the scope decision to the owner for review. A paper on the
  reliability of simulated-image classifications can stand on the
  audited stages if the claims check passes. Record an explicit deferral
  of unfinished localization work if that scope is chosen. This does
  not complete the original Stage 3 design. No phase promotion, manuscript
  submission or external contact without approval.

## What a later model comparison would require

The [README](../../README.md#image-classification-compared-with-ml4sci-deeplense)
reports historical classification references. Its revised ResNet and
the transformer maximum comparison are post hoc. Differences on separate
splits cannot identify the better model. [Table III](https://arxiv.org/pdf/2112.12121#page=7)
confirms macro averaging in the ResNet reference.

[DeepLense announced HF-Skip at ICLR 2027](https://deeplense.org/news).
The [project description](https://deeplense.org/) discusses preserving
fine detail on texture and natural image benchmarks. We could verify
the announcement. [OpenReview](https://openreview.net/forum?id=nuVGOPrEsx)
required browser verification. No comparable halo-location result was
established. Preserving fine structure could retain a gravitational
perturbation, telescope noise or a source knot. A bypass alone cannot
decide which it is.

If the [independent development gate](P6_D435_plan.md) ever clears,
retain its geometry check first. For any subsequent whole-model claim,
freeze the comparisons before evaluation.

- **Classification.** Match images, splits, labels, training budget
  and selection. Compare the original and revised recipes with an
  explicitly reproduced upstream baseline. Include clean accuracy,
  worst-class probability error, reliability under observing changes
  and matched uncertainty across galaxies and training seeds.
- **Localization.** Compare against a spatial baseline such as the
  [segmentation approach](https://arxiv.org/abs/2401.16624). Match
  masses and concentrations, source population, image resolution,
  lens flexibility, search area and calibration data. Calibrate alarms
  separately from evaluation. Compare correct locations at the same
  false-alarm budget, with paired uncertainty by independent galaxy.
  Record all missed and failed fits. System-level detection alone
  cannot demonstrate position accuracy.
- **Failure controls.** Keep matched smooth controls, structured
  galaxies, [complex foreground lenses](https://arxiv.org/abs/2310.10714)
  and telescope variations. For a future fine-detail branch, compare
  otherwise identical models with and without it. Require a gain
  that survives the frozen margins and controls. Never tune on the
  retired development scenes or use simulation truth at inference.

Keep all existing results, source requirements and the sealed holdout
unchanged. No benchmark rerun, acquisition or detector development on
the current evidence.
