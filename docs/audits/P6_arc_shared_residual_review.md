# D-403 · Independent checks of shared errors

**Decision.** The [comparisons](../generated/P6_arc_shared_residual.md)
support aligned errors under the same projection on these selected
simulations. They provide no evidence of improved localization.

## What was checked

- A mathematical reviewer verified the subtraction sign and caught
  an attribution trap. The signed predictor's noise term contains
  propagated exterior noise. Subtracting that term from r leaves
  the positive fit's smooth residual **plus** projected exterior
  noise. The [producer](../../scripts/s3_arc_shared_residual.py)
  separately projects direct held noise. The unit test uses
  nonzero exterior noise and correlated weights to distinguish
  the two calculations.
- The reviewer checked the exterior-only boundary, frozen weights,
  parent hashes, mask and trial checks, and decomposition against
  the measured maps. The positive predictor is shared across bases.
  Every fit can depend on noise in the visible pixels.
- An independent calculation without project imports used the
  D-398 and D-402 archives to reproduce positive control winners,
  remaining signed margins and paired nearest contrasts. With
  D-403 added, it recovered the reported per-site terms, order,
  rivals, common-target comparison and transfer checks at printed
  precision. A deliberately mismatched exposure failed the
  per-fit identity. The archived pixel cosines were checked for
  signs and counts. They cannot be recomputed from archived
  projections alone because the pixel vectors are absent.
- The common-target leader summary was checked separately by matching
  site and trial indices in the detailed tables. Tied leaders and
  clipped zero maps do not count as unique positive matches. The
  control without a positive peak remains in the order checks.
- The [exposure audit](../../scripts/s3_arc_shared_residual_check.py)
  regenerated the development measurements, checked recorded
  digests and required identical smooth and injection columns
  between exposures and matching smooth targets across each pair.
  It did not require equal noise draws. Recorded output follows.

```text
Exposure component checks passed for 16 scenes. Smooth targets matched across 8 control and injection pairs.
```

## Limits

The [protocol](../research/P6_arc_shared_residual.md) uses disks
chosen in previous searches. Shared data, geometry, templates and
priors can induce agreement. Even the common-target check retains
the effects of exterior noise on each fitted prediction. It cannot
establish a common physical cause. Neither truth terms nor the
subtracted maps enter the detector. The holdout remains sealed.
