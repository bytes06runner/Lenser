# D-369 · Independent checks

[Design](../research/P6_arc_filter_cross.md) · [Results](../generated/P6_arc_filter_cross.md)

- The design review separated a change of squared projection from
  the square of a change. The report checks their difference against
  the signed cross term. Both swap orders must agree for attribution.
- Static review confirmed pattern-first ordering, restoration of units,
  removal of the exterior prediction, the common masks and both
  diagonal replays. It caught a potential overwrite when requesting
  design and filter information together. The producer requested only
  filters. The helper now preserves both when both are requested.
- Without importing the report, a reviewer checked the archive chain,
  support and grid identities, native projections, signed effects,
  mean squares and the reversal assignments from individual disks to
  galaxy means. It reproduced weight dominance and mixed reversals.
- A separate raw replay on the first sorted disk used the original
  development observations, exterior solve and template construction
  without the D-369 producer or its frozen-state helper. Both anchors
  and every offset and arm agreed within numerical tolerance. The mask,
  covariance and template digests matched. This independent raw check
  covers that disk only. The producer checks every disk against direct
  covariance solves and archived native values.
- The later omission table is descriptive. A fixture exercises a
  reversal after averaging with no individual reversal. Other tests
  cover correlated matrices, unchanged offsets, single-factor swaps,
  ties, energy signs and missing anchors. The omission table was not
  part of the original independent archive review.

No unexamined images were used. Differences on these controls cannot
establish which weighting is correct or whether a halo can be recovered.
