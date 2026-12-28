# D-460 · Predicting other views of one galaxy in MACS1206

[Plan](../research/P6_counterimage.md) · [Archive](../../results/p6/s3_counterimage_v1.json)

442 published entries. 95 tagged rows in 33 systems. Retained 79 anchor trials in 26 catalogue systems across 17 redshift blocks. All come from one cluster.

- duplicate_tag: 1 systems
- insufficient_views: 5 systems
- redshift_conflict: 1 systems

Model | Set error (arcsec) ↓ | Matched ↑ | Unmatched predictions per anchor ↓ | Fits at limits | Failures
---|---:|---:|---:|---:|---:
round_shear | 18.503 | 3.33% | 2.018 | 17 | 0
oval_shear | 13.498 | 0.49% | 2.294 | 17 | 0
oval_only | 15.060 | 0.47% | 2.323 | 17 | 0

Each block has equal weight. Within a block average systems equally, then anchors within system. Matched is the fraction of other catalogue positions within 1 arcsec under one-to-one matching. An empty prediction gets the full distance penalty.

Oval plus shear reduced the mean set error by 27.05% and won 13/17 blocks against round plus shear. Smallest mean gain after omitting one block was 4.075 arcsec. Screen passed: False. Failed checks: fraction, unmatched.

## Held blocks

System labels | Round + shear | Oval + shear | Oval alone
---|---:|---:|---:
1 | 18.701 | 14.190 | 17.567
2 | 25.707 | 5.807 | 6.105
4, 5, 6, 7 | 14.145 | 10.035 | 12.310
8 | 16.335 | 8.359 | 12.804
9 | 8.358 | 2.843 | 4.200
10 | 18.735 | 14.278 | 15.487
11, 28 | 23.128 | 21.086 | 23.128
12, 13 | 18.538 | 11.907 | 15.839
14, 15, 16 | 18.401 | 16.553 | 19.156
34, 18, 19 | 21.673 | 15.592 | 18.855
30 | 17.044 | 9.540 | 14.712
22 | 23.750 | 4.975 | 4.974
23 | 23.750 | 22.072 | 23.750
29 | 23.750 | 23.750 | 23.750
24 | 14.415 | 18.301 | 14.995
25 | 12.470 | 13.221 | 13.019
27 | 15.656 | 16.948 | 15.362
