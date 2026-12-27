# D-442 · Can separate CANDELS epochs support an internal repeatability check?

**Metadata feasibility only.** The [D-441 external repeat check](../generated/P6_field_exposures.md)
has too little coverage for direct repeats across the full design.
[Skelton et al., section 2.1.1](https://doi.org/10.1088/0067-0049/214/2/24)
describe different observing epochs in each field. The roll angles
differ in AEGIS and are similar in UDS. These can expose different
instrumental and sampling effects.

Use the existing [CADC snapshot](../../data/manifests/cadc_hst_d441.json)
and original photometry only. No downloads or model tuning. Before
counting coverage, fix the epoch assignment from documented scheduling,
programme and visit identifiers alone. If boundaries are unresolved,
report the missing evidence. Do not optimize splits by source counts.

- Restrict to CANDELS direct imaging in the same band. Exclude
  unrelated follow-up visits. Require disjoint raw exposure sets,
  dates, matched instrument and consistent sky coverage for each
  side. Record counts by field and band, shared centres, missing
  metadata, sensitivity to edges and lost coverage by pointing.
  Keep the original group target and selection. Never add per-band
  counts as if they were different galaxies.
- The original full mosaic can contain both epochs. Neither
  subset is an external repeat of that mosaic. Only compare
  separately rebuilt halves with each other. No reuse of a joint
  fit, source prior estimated from the combined pixels, shared
  measurement noise or unaccounted alignment dependence.
- If potential support is adequate, design a separate calibration
  study before acquiring any pixels. Differences constrain a
  combination of errors. To infer an individual position uncertainty
  requires justified noise scaling, bias checks, covariance estimates
  and reserved alignment controls. Assess selection on the original
  combined image. Keep D-441 external visits as possible checks of
  transfer, with their clustered and incomplete coverage explicit.

Stop if support is insufficient. Even a favourable footprint count
cannot replace the [identity and footprint requirements](P6_D439_plan.md).
No masks, catalogue membership, training, or holdout access.
