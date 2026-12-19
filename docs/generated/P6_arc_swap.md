# Does a false peak survive a noise swap?

D-293 · [Original ranking](P6_arc_suppress.md). Each exposure is refitted independently. A is the original control noise stream. B is the original injection stream. At fixed stream the standard draws agree but the shot amplitude follows the image mean.

COSMOS | Exposure | Stream | Winner x (″) | y (″) | Distance (″) | Peak | Smooth | Signal | Noise | Cost
---|---|---|---:|---:|---:|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_swap_v1_0.json) | control | A | 1.0937 | 0.3554 | 1.8454 | +3.0075 | +7.2493 | +0.0000 | -1.6480 | -2.5938
[40818](../../results/p6/s3_arc_swap_v1_0.json) | control | B | 1.0937 | 0.3554 | 1.8454 | +5.2287 | +5.5409 | +0.0000 | +2.1144 | -2.4266
[40818](../../results/p6/s3_arc_swap_v1_0.json) | small | A | -0.7071 | 0.7071 | 0.5390 | +3.4983 | +4.5665 | +1.9859 | +0.2155 | -3.2696
[40818](../../results/p6/s3_arc_swap_v1_0.json) | small | B | 1.0937 | 0.3554 | 1.8454 | +5.0290 | +5.6089 | -0.4080 | +2.2828 | -2.4547
[135499](../../results/p6/s3_arc_swap_v1_1.json) | control | A | -0.4996 | 0.6877 | 0.1031 | +1.5650 | +0.3801 | +0.0000 | +1.8879 | -0.7031
[135499](../../results/p6/s3_arc_swap_v1_1.json) | control | B | 1.1358 | -0.1799 | 1.8352 | +2.8710 | +1.1699 | +0.0000 | +3.0004 | -1.2993
[135499](../../results/p6/s3_arc_swap_v1_1.json) | small | A | -0.3859 | 0.7574 | 0.0507 | +2.3831 | +0.3406 | +0.8231 | +1.8656 | -0.6463
[135499](../../results/p6/s3_arc_swap_v1_1.json) | small | B | 1.1358 | -0.1799 | 1.8352 | +2.7989 | +1.1776 | -0.1106 | +3.0298 | -1.2979
[38709](../../results/p6/s3_arc_swap_v1_2.json) | control | A | 0.5221 | 1.0247 | 2.2079 | +9.2015 | +8.0120 | +0.0000 | +10.7724 | -9.5829
[38709](../../results/p6/s3_arc_swap_v1_2.json) | control | B | -0.3178 | 0.6237 | 1.3220 | +2.6367 | +2.5837 | +0.0000 | +2.1381 | -2.0851
[38709](../../results/p6/s3_arc_swap_v1_2.json) | small | A | 0.5221 | 1.0247 | 2.2079 | +6.3488 | +9.7452 | -4.3088 | +10.6279 | -9.7154
[38709](../../results/p6/s3_arc_swap_v1_2.json) | small | B | -1.2840 | -0.2034 | 0.1916 | +3.0107 | -2.1692 | +3.2321 | +5.6375 | -3.6897

Distance on controls uses the paired injection site only as a reference. Tolerance 0.3 arcsec. Terms are projections after selecting each winner. The fitted smooth term also depends on noise and any injection through the fit. No independent alarm rate.
