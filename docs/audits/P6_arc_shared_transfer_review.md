# D-404 · Independent checks of the crossed scores

The [report](../generated/P6_arc_shared_transfer.md) supports investigating
covariance next. It does not support using a crossed score for detection.

- A separate reviewer traced optical masks, exposure pairing, fit identity,
  compact exterior inputs, signs, normalization and parent pins. The
  reviewer warned that component mistakes could cancel in the sum.
  The [replay check](../../scripts/s3_arc_shared_transfer_check.py)
  regenerated every scene and projected each component independently
  using triangular solves. It verified that every control injection
  column vanished and every pair shared its smooth target.
- The report compared signed components, all pairwise orderings,
  profile ties and positive peaks with D-403. Every tied reference
  rival stays separate in the fixed comparison. Unit tests cover
  reselection producing interaction when fixed rivals have none.
- Independent arithmetic without project imports reproduced the full
  [CSV](../generated/P6_arc_shared_transfer.csv), fixed and free gap
  changes, switch counts, nearest results, paired changes, per-disk and
  pooled results including the omission checks. The all-injection
  comparison for galaxy 38709 slightly favors pattern after removing
  direct held noise. The nearby comparison still favors weighting.
- These are correlated trials on previously selected development disks.
  An effect of changing covariance can include its interaction with
  normalization and fitted template transfer. It cannot establish
  miscalibration. No holdout use or change to model scores.

Recorded output from the independent component calculation follows.

```text
Whitened components and energies agree on 16 scenes across 4 cells. Smooth targets match on 8 pairs.
```
