# D-471 · Proposed operating rules

[Protocol](../research/P6_D471.md) · [Parameters](../../configs/p6_s3_d471_proposal_v1.yaml) · [Arithmetic](../../scripts/s3_d471_design.py)

Design arithmetic only. No measurements, draws, forecasts or power guarantee.

| Quantity | Prospective requirement |
|---|---:|
| Arms in the decision | 6 |
| One-sided tails, total risk at most | 46, 0.046 |
| Calibration controls, descending H and L ranks | 128, 4 and 25 |
| Evaluation pairs | 640 |
| Maximum smooth alarms per arm at H | 41 |
| Minimum paired-arm located hits at H | 161 |
| Minimum paired-arm positive target lifts | 360 |
| Minimum net wins per rival per primary outcome | 96 |
| Training pairs | 8192 |
| Steps per fit, total learned steps | 10240, 40960 |
| Calibration and evaluation exposures | 1408 |
| Guarded noisy fits including fixture pairs, before parity repeats | 1424 |
| Fine positions per map | 280 |
| Guarded mass-position scores outside fixtures | 788480 |

Counts alone cannot pass the screen. Apply the paired lower bounds, transfer safeguards,
execution checks and stop rules. An alarm means the whole image exceeds the cutoff.
