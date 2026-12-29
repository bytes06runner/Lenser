# D-471 · Mac engineering audit

[Receipt](P6_D471_fixture.md) · [Warning evidence](../../results/p6/s3_d471_mac_arithmetic_v1.json)

All 104 recorded optical checks passed. Maximum clean discrepancy 0.07034%, paired change 0.31412%, bending 4.74413e-10.

On 16 distinct inputs all 48 field, output and map hash comparisons matched. Maximum absolute reduction discrepancy 0.

## Warnings and exact arithmetic

The log reported 87 warnings from matrix multiplication. These are emitted messages, not a count of invalid values.

- divide by zero encountered in matmul — 29
- invalid value encountered in matmul — 29
- overflow encountered in matmul — 29

Separate post-run control on accelerate. Multiply a matrix of ones by consecutive integers beginning at zero. Compare every row with an integer sum.

- 12544 × 5 · exact True · 4 warnings
- 12544 × 11 · exact True · 4 warnings

This control cannot certify intermediate detector operations. Both passes used the same backend.

## Resource check

The slowest observed crop took 5.481 s. Charging that time for each of 1408 planned images gives 2.14 single-worker hours for a single pass on this Mac. This illustrative calculation excludes generation, startup, training and repeats. It is neither a worst-case bound nor a Kaggle throughput measurement. Training time remains unknown.
