# How much signal can reach the original score?

Post-hoc calculation by `scripts/s3_signal_budget.py` on the [previously used simulations](../../results/p6/s3_direction_v1.json). [Assumptions and derivation](../research/P6_direction.md).

Each placement uses 72 fixed no-halo fits. The old whole-image cutoff was 47.129. The table counts signal-only upper bounds above that reference. These are neither detections nor recalibrated tests.

| Placement | Allowed direction | Median bound | Maximum bound | Above reference |
|---|---|---:|---:|---:|
| area | Any | 67.17 | 709.93 | 43/72 |
| area | Orthogonal to lens changes | 13.72 | 156.44 | 7/72 |
| area | Source-adjusted true change | 3.75 | 35.34 | 0/72 |
| area | Source-adjusted nominal halo at true location | 2.85 | 28.15 | 0/72 |
| edge | Any | 104.01 | 552.67 | 52/72 |
| edge | Orthogonal to lens changes | 25.60 | 217.23 | 19/72 |
| edge | Source-adjusted true change | 7.12 | 65.60 | 1/72 |
| edge | Source-adjusted nominal halo at true location | 5.85 | 52.36 | 1/72 |
| compact | Any | 78.70 | 716.67 | 53/72 |
| compact | Orthogonal to lens changes | 16.53 | 158.21 | 9/72 |
| compact | Source-adjusted true change | 4.60 | 40.89 | 0/72 |
| compact | Source-adjusted nominal halo at true location | 3.86 | 38.35 | 0/72 |
