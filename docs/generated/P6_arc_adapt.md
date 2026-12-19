# Should bright source features be smoothed less?

D-286 · `scripts/s3_arc_adapt.py --report` · [Earlier fit](P6_arc_context.md). The exterior lens fit and templates stay fixed. Adaptive allows larger differences near bright source nodes. Relaxed permits the same maximum flexibility everywhere. Lower loss is better.

COSMOS | Penalty | Control loss | Injection loss | Control peak | Injection peak | Error (arcsec) | Near
---|---|---:|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_adapt_v1_0.json) | original | 5.5704 | 6.6926 | 2.3628 | 4.8397 | 1.5138 | no
[40818](../../results/p6/s3_arc_adapt_v1_0.json) | adaptive | 5.5086 | 6.4275 | 2.0303 | 3.6740 | 1.5138 | no
[40818](../../results/p6/s3_arc_adapt_v1_0.json) | relaxed | 5.5144 | 6.2469 | 1.5065 | 2.6753 | 1.5138 | no
[135499](../../results/p6/s3_arc_adapt_v1_1.json) | original | 5.1417 | 5.1422 | 0.7289 | 1.0652 | 1.8352 | no
[135499](../../results/p6/s3_arc_adapt_v1_1.json) | adaptive | 5.0884 | 5.0772 | 0.5533 | 0.8904 | 1.8352 | no
[135499](../../results/p6/s3_arc_adapt_v1_1.json) | relaxed | 5.1249 | 5.1107 | 0.4318 | 0.8460 | 1.8352 | no
[38709](../../results/p6/s3_arc_adapt_v1_2.json) | original | 6.2522 | 6.5281 | 1.9759 | 7.0169 | 0.3862 | no
[38709](../../results/p6/s3_arc_adapt_v1_2.json) | adaptive | 5.7439 | 5.9575 | 2.1481 | 3.4607 | 0.3722 | no
[38709](../../results/p6/s3_arc_adapt_v1_2.json) | relaxed | 5.8094 | 6.0160 | 2.2837 | 3.2613 | 0.7448 | no

Original tolerance 0.3 arcsec. No alarm cutoff. Covariance changes with smoothing.
