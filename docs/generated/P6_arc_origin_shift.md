# Are the wrong peaks tied to the source grid?

D-295 · [Original search](P6_arc_suppress.md). Refit the light and recompute the candidate and lens responses at each source origin. Keep the estimated lens, pixel weights, source grid spacing and physical halo grid fixed. Coordinates give shifts in source node spacings. Mean averages common candidate scores before ranking.

COSMOS | Origin | Error (″) | Gap | Injection peak | Control peak | Control shift (″) | Near
---|---|---:|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_origin_shift_v1_0.json) | 0, 0 | 1.8454 | -4.6353 | +5.0290 | +3.0075 | 0.0000 | no
[40818](../../results/p6/s3_arc_origin_shift_v1_0.json) | 0, 0.5 | 1.8454 | -11.3859 | +11.8786 | +9.8594 | 0.0000 | no
[40818](../../results/p6/s3_arc_origin_shift_v1_0.json) | 0.5, 0 | 1.8454 | -6.0253 | +6.1192 | +2.4966 | 0.1805 | no
[40818](../../results/p6/s3_arc_origin_shift_v1_0.json) | 0.5, 0.5 | 1.8454 | -9.8079 | +10.5710 | +13.1742 | 0.0000 | no
[40818](../../results/p6/s3_arc_origin_shift_v1_0.json) | mean | 1.8454 | -8.2304 | +8.3994 | +6.9337 | 0.0000 | no
[135499](../../results/p6/s3_arc_origin_shift_v1_1.json) | 0, 0 | 1.8352 | -1.3679 | +2.7989 | +1.5650 | 0.0000 | no
[135499](../../results/p6/s3_arc_origin_shift_v1_1.json) | 0, 0.5 | 1.8352 | -0.3493 | +1.9585 | +2.4008 | 0.3251 | no
[135499](../../results/p6/s3_arc_origin_shift_v1_1.json) | 0.5, 0 | 1.8352 | -0.6348 | +2.4268 | +1.8168 | 1.9460 | no
[135499](../../results/p6/s3_arc_origin_shift_v1_1.json) | 0.5, 0.5 | 0.2355 | +0.0230 | +1.8482 | +2.5906 | 0.3251 | yes
[135499](../../results/p6/s3_arc_origin_shift_v1_1.json) | mean | 1.8352 | -0.5823 | +2.2524 | +1.8160 | 0.3251 | no
[38709](../../results/p6/s3_arc_origin_shift_v1_2.json) | 0, 0 | 0.1916 | +0.3046 | +3.0107 | +9.2015 | 0.0000 | yes
[38709](../../results/p6/s3_arc_origin_shift_v1_2.json) | 0, 0.5 | 0.3862 | -6.6713 | +5.9562 | +5.9926 | 1.3188 | no
[38709](../../results/p6/s3_arc_origin_shift_v1_2.json) | 0.5, 0 | 1.3445 | -0.3154 | +3.0878 | +9.6824 | 0.1805 | no
[38709](../../results/p6/s3_arc_origin_shift_v1_2.json) | 0.5, 0.5 | 0.3722 | -5.1951 | +4.6401 | +6.3222 | 1.2493 | no
[38709](../../results/p6/s3_arc_origin_shift_v1_2.json) | mean | 0.3722 | -1.5492 | +2.6509 | +7.1740 | 0.0000 | no

Tolerance 0.3 arcsec. Control shift measures movement from the original control winner. Moving a finite grid also moves its boundary. No detection threshold.
