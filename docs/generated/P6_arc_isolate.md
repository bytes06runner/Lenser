# Which part of the reconstruction changes the residual?

D-284 · `scripts/s3_arc_isolate.py --report` · [D-280 fixed locations](P6_arc_attribution.md).

All rows hold the original cut whitening and winning template contrast fixed. Mismatch is mean squared whitened smooth residual per pixel. Gap is its contribution to nearby minus distant score. Energy is the squared whitened true change, averaged over dependent directions. The last column instead uses each arm’s own predictive covariance.

COSMOS | Lens / optics | Mismatch | Gap | Energy | Own energy
---|---|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_isolate_v1_0.json) | cut | 3.0143 | -3.9656 | 0.3385 | 0.3385
[40818](../../results/p6/s3_arc_isolate_v1_0.json) | fitted | 3.0562 | -4.0489 | 0.4001 | 1.4982
[40818](../../results/p6/s3_arc_isolate_v1_0.json) | fine | 3.1236 | -4.2554 | 0.4037 | 1.5337
[40818](../../results/p6/s3_arc_isolate_v1_0.json) | padded | 3.1236 | -4.2554 | 0.4037 | 1.5337
[40818](../../results/p6/s3_arc_isolate_v1_0.json) | truth | 0.6894 | -0.3126 | 0.7139 | 1.5310
[40818](../../results/p6/s3_arc_isolate_v1_0.json) | truth_fine | 0.6952 | -0.2213 | 0.6958 | 1.5539
[40818](../../results/p6/s3_arc_isolate_v1_0.json) | truth_padded | 0.6952 | -0.2213 | 0.6958 | 1.5539
[40818](../../results/p6/s3_arc_isolate_v1_0.json) | truth_relaxed | 0.5549 | -0.3927 | 0.9422 | 1.3874
[40818](../../results/p6/s3_arc_isolate_v1_0.json) | relaxed | 3.2599 | -2.6366 | 0.5035 | 1.3189
[135499](../../results/p6/s3_arc_isolate_v1_1.json) | cut | 0.4466 | -0.5985 | 0.2441 | 0.2441
[135499](../../results/p6/s3_arc_isolate_v1_1.json) | fitted | 0.4578 | -0.8194 | 0.4424 | 0.6831
[135499](../../results/p6/s3_arc_isolate_v1_1.json) | fine | 0.4568 | -0.8367 | 0.4414 | 0.6810
[135499](../../results/p6/s3_arc_isolate_v1_1.json) | padded | 0.4563 | -0.8363 | 0.4413 | 0.6810
[135499](../../results/p6/s3_arc_isolate_v1_1.json) | truth | 0.2933 | -0.2601 | 0.4458 | 0.6974
[135499](../../results/p6/s3_arc_isolate_v1_1.json) | truth_fine | 0.2929 | -0.2588 | 0.4461 | 0.6957
[135499](../../results/p6/s3_arc_isolate_v1_1.json) | truth_padded | 0.2924 | -0.2584 | 0.4461 | 0.6957
[135499](../../results/p6/s3_arc_isolate_v1_1.json) | truth_relaxed | 0.1874 | -0.2786 | 0.4943 | 0.5941
[135499](../../results/p6/s3_arc_isolate_v1_1.json) | relaxed | 0.3574 | -0.8559 | 0.4814 | 0.5681
[38709](../../results/p6/s3_arc_isolate_v1_2.json) | cut | 2.2555 | -5.6952 | 2.0700 | 2.0700
[38709](../../results/p6/s3_arc_isolate_v1_2.json) | fitted | 2.3426 | -5.7895 | 2.7091 | 4.3525
[38709](../../results/p6/s3_arc_isolate_v1_2.json) | fine | 2.2637 | -5.3200 | 2.6848 | 4.3122
[38709](../../results/p6/s3_arc_isolate_v1_2.json) | padded | 2.2638 | -5.3200 | 2.6848 | 4.3122
[38709](../../results/p6/s3_arc_isolate_v1_2.json) | truth | 1.5998 | -3.3283 | 2.8196 | 4.5455
[38709](../../results/p6/s3_arc_isolate_v1_2.json) | truth_fine | 1.5287 | -2.8434 | 2.8273 | 4.5604
[38709](../../results/p6/s3_arc_isolate_v1_2.json) | truth_padded | 1.5287 | -2.8433 | 2.8273 | 4.5604
[38709](../../results/p6/s3_arc_isolate_v1_2.json) | truth_relaxed | 0.9362 | -2.0242 | 3.8868 | 4.2835
[38709](../../results/p6/s3_arc_isolate_v1_2.json) | relaxed | 1.8090 | -5.5402 | 3.6524 | 4.0353

Cut propagates lens uncertainty. Other rows keep geometry fixed and reconstruct light. Fitted and truth use inferred and supplied deflections respectively with the same source origin. Fine uses simulation sampling, padded also models light from beyond the crop. Relaxed doubles the gradient prior width on fitted original or supplied padded rays. No blind claims.
