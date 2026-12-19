# Predicting the smooth response from one exposure

D-281 · [Original predictions](P6_arc_context.md) · `scripts/s3_arc_center.py --report`. Matched cut, original fixed windows. Compare original → adjusted under the same local covariance.

Galaxy | Control whitened MSE | Injection whitened MSE | Control peak | Injection peak | Injection error (arcsec) | Near after
---|---:|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_center_v1_0.json) | 1.5791 → 1.4912 | 3.8486 → 3.8683 | 2.3628 → 2.1649 | 4.8397 → 5.2066 | 1.5138 → 1.5138 | no
[135499](../../results/p6/s3_arc_center_v1_1.json) | 1.2516 → 1.1990 | 1.2450 → 1.2093 | 0.7289 → 0.5735 | 1.0652 → 1.2011 | 1.8352 → 1.8352 | no
[38709](../../results/p6/s3_arc_center_v1_2.json) | 2.7234 → 2.6468 | 3.2791 → 3.2280 | 1.9759 → 3.0671 | 7.0169 → 6.0566 | 0.3862 → 0.3862 | no

The estimated correction uses only the exterior reconstruction within each fold. The adjustment can remove genuine signal as well. Peaks have no calibrated threshold.
