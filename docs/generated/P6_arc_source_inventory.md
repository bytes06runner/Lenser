# D-434 · Prior use of the development source pool

Counts from tracked development and training metadata at da84ba09b444fabbd5496a11e0e2a3111cec066a.
Calibration, smoke checks and repeated views count as prior use. Registry membership indicates dataset inclusion. No pixels, unseen sources or holdout data were inspected.

```text
s3_joint_cosmos_v1 24
s3_grid_v1 32
s3_grid_update_v1 32
Positive calibration 40
Positive evaluation including repeats 32
Smoke 2
s3_sensitivity_v1 108
s3_local_variance_v1 108
s3_position_repeat_v1 156
s3_conjugate_v1 152
s3_arc_basis_v1 152
s3_refined_v1 152
Earlier location and smoke total 990
D-242 calibration and evaluation 152
D-262 calibration and evaluation 152
D-433 already excluded 3
Bucket 7 catalogue / packed / outside pack 1589 1353 236
Location exclusions / catalogue upper bound / packed residual 1294 295 59
Teacher overlap with packed residual validation_replay 25
Teacher overlap with packed residual fit 13
Teacher overlap with packed residual score 20
s3_compare_development_v1 overlap / incremental exclusions 7 0
s3_compare_development_v2 overlap / incremental exclusions 7 0
s3_bank_development_v1 overlap / incremental exclusions 7 0
After teacher and comparison exclusions 1
k1_F4_train overlap with packed residual 59
k1_R4a_train overlap with packed residual 59
k1_F4_val overlap with packed residual 34
k1_R4a_val overlap with packed residual 29
After K1 training alone on packed residual 0
After all named exclusions 0
```

The catalogue residual is an upper bound. The original unlimited packing code skips a source when its twin preparation raises a ValueError. Entries outside the pack are not a reserve of eligible galaxies. The location exclusions use the D-265 inventory. Other later exposures or aliases could only reduce the pool. Absence from a list does not establish independence. See the [audit](../audits/P6_arc_correspondence_review.md).
