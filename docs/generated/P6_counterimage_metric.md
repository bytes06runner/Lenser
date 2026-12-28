# D-461 · Did accounting for image distortion help?

[Protocol](../research/P6_counterimage_metric.md) · [D-460](P6_counterimage.md) · [All attempts](../../results/p6/s3_counterimage_metric_v1.json)

![Overview of position error and matching](figures/P6_counterimage.png)

## New fit objective

Model | Set error (arcsec) ↓ | Matched ↑ | Unmatched predictions per anchor ↓ | Fits at limits | Failures
---|---:|---:|---:|---:|---:
round_shear | 19.493 | 0.98% | 2.241 | 17 | 0
oval_shear | 15.129 | 1.23% | 2.451 | 17 | 0
oval_only | 19.059 | 0.49% | 2.477 | 17 | 0

Each block has equal weight. Within a block average systems equally, then anchors within system. Matched is the fraction of other catalogue positions within 1 arcsec under one-to-one matching. An empty prediction gets the full distance penalty.

For oval plus shear the relative error reduction was -12.09% across 5/17 block wins. Worst remaining mean gain after omitting one block was -1.919 arcsec. Screen passed: False. Failed checks: majority, omission, reduction, unmatched.

## Repeated directions, without weighting

Fit | Hits | Targets | Predicted | Fits on limits by parameter
---|---:|---:|---:|---
D-460 round_shear | 4 | 176 | 178 | core 17, shear E 17
D-460 oval_shear | 1 | 176 | 186 | core 17, shape E 17
D-460 oval_only | 3 | 176 | 192 | core 17, shape E 17
D-461 round_shear | 1 | 176 | 172 | shear E 17
D-461 oval_shear | 4 | 176 | 204 | shape E 17, shape cross 15, shear E 17
D-461 oval_only | 1 | 176 | 190 | shape E 17

Rotating anchors reuses the same galaxies. Raw totals count the same position multiple times and do not define the decision. More unassigned predictions can include physical images omitted from the catalogue.
