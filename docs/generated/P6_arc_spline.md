# Can a smoother light basis locate the halo?

D-355 · [Archive](../../results/p6/s3_arc_spline_v1.json) · [Method](../research/P6_arc_response.md)

Cubic screen **fail**. Peak checks use all matched controls. Other comparisons use nearby injections at previously examined locations. A closer local peak does not count as a blind detection.

Cubic compared with | Control peak no higher | Lower error | Closer | Frozen preserved | Paired preserved
---|---:|---:|---:|---:|---:
original | 8/16 | 6/6 | 1/6 | 6/6 | 5/6
linear | 8/16 | 6/6 | 0/6 | 6/6 | 4/6

Method | Median relative squared error | Median distance (arcsec) | Nearest trial wins
---|---:|---:|---:
original | 0.230109 | 0.275069 | 0/6
linear | 0.232608 | 0.256289 | 0/6
cubic | 0.202218 | 0.256289 | 0/6

## Nearby injections by site

Galaxy | Stream | Site | Method | Control peak | Error | Distance (arcsec) | Fixed signal | Paired score change
---|---|---:|---|---:|---:|---:|---:|---:
135499 | A | 113 | original | 0.154355 | 0.266216 | 0.234272 | 0.0267276 | 0.0261995
135499 | A | 113 | linear | 0.15198 | 0.270999 | 0.234272 | 0.0267269 | 0.0264392
135499 | A | 113 | cubic | 0.157056 | 0.244602 | 0.234272 | 0.027564 | 0.0269938
135499 | A | 114 | original | 1.13671 | 0.312026 | 0.304233 | 0.0285699 | -0.179442
135499 | A | 114 | linear | 1.13516 | 0.311449 | 0.304233 | 0.0284674 | -0.17028
135499 | A | 114 | cubic | 1.20605 | 0.267941 | 0.304233 | 0.0306255 | -0.169028
135499 | B | 113 | original | 0.140103 | 0.194003 | 0.274264 | 0.0284596 | -0.0355551
135499 | B | 113 | linear | 0.137329 | 0.194218 | 0.274264 | 0.0284819 | -0.0261204
135499 | B | 113 | cubic | 0.135071 | 0.159835 | 0.274264 | 0.0294385 | -0.0288461
135499 | B | 114 | original | 0.4628 | 0.292691 | 0.275875 | 0.0260952 | 0.0645556
135499 | B | 114 | linear | 0.46338 | 0.289637 | 0.238314 | 0.0264333 | 0.0690253
135499 | B | 114 | cubic | 0.479997 | 0.275949 | 0.238314 | 0.0271611 | 0.0592744
38709 | A | 210 | original | 0.669547 | 0.0442505 | 0.304202 | 0.527369 | 0.147582
38709 | A | 210 | linear | 0.66598 | 0.0462831 | 0.304202 | 0.521732 | 0.136229
38709 | A | 210 | cubic | 0.687481 | 0.0431425 | 0.304202 | 0.528218 | 0.148689
38709 | B | 210 | original | 0.243262 | 0.140459 | 0.12822 | 0.530638 | 0.45657
38709 | B | 210 | linear | 0.245525 | 0.13933 | 0.12822 | 0.530157 | 0.458301
38709 | B | 210 | cubic | 0.190391 | 0.0675671 | 0.12822 | 0.532184 | 0.519906
