# D-390 · Which setting reverses the effect of changing the ray map?

[Plan](../research/P6_arc_source_outer.md) · [Interactions](P6_arc_source_interactions.md) · [Archive](../../results/p6/s3_arc_source_design_v1.json)

O predicts held pixels, T is the raw halo pattern, M is fitted measurement variance and L is the incremental lens covariance including source coupling. Each edge exchanges one outer setting. The inner change is geometry B minus A, averaged over peak and exterior precision. Same development images throughout.

## Reversals of direction

Region compares best inside with best outside. Peak is the maximum on a control. Pair compares original B and A winners. Ties are counted separately. N/A means the region or pair is undefined. Edges share measurements.

Site | Nearby | Scene | Readout | O | T | M | L | Tie O | Tie T | Tie M | Tie L
--- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | Control | Peak | 2/8 | 2/8 | 0/8 | 6/8 | 0/8 | 0/8 | 0/8 | 0/8
40818/147 | False | Control | Pair | 0/8 | 0/8 | 0/8 | 8/8 | 0/8 | 0/8 | 0/8 | 0/8
40818/162 | False | Control | Peak | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
40818/162 | False | Control | Pair | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
40818/147 | False | Injected | Region | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
40818/147 | False | Injected | Pair | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
40818/162 | False | Injected | Region | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
40818/162 | False | Injected | Pair | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
135499/113 | True | Control | Peak | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
135499/113 | True | Control | Pair | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
135499/114 | True | Control | Peak | 1/8 | 3/8 | 1/8 | 3/8 | 0/8 | 0/8 | 0/8 | 0/8
135499/114 | True | Control | Pair | 0/8 | 0/8 | 0/8 | 8/8 | 0/8 | 0/8 | 0/8 | 0/8
135499/199 | False | Control | Peak | 2/8 | 2/8 | 0/8 | 2/8 | 0/8 | 0/8 | 0/8 | 0/8
135499/199 | False | Control | Pair | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
135499/113 | True | Injected | Region | 2/8 | 2/8 | 0/8 | 6/8 | 0/8 | 0/8 | 0/8 | 0/8
135499/113 | True | Injected | Pair | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
135499/114 | True | Injected | Region | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
135499/114 | True | Injected | Pair | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
135499/199 | False | Injected | Region | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
135499/199 | False | Injected | Pair | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/86 | False | Control | Peak | 5/8 | 3/8 | 1/8 | 1/8 | 0/8 | 0/8 | 0/8 | 0/8
38709/86 | False | Control | Pair | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/167 | False | Control | Peak | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
38709/167 | False | Control | Pair | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
38709/210 | True | Control | Peak | 2/8 | 2/8 | 0/8 | 2/8 | 0/8 | 0/8 | 0/8 | 0/8
38709/210 | True | Control | Pair | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
38709/86 | False | Injected | Region | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/86 | False | Injected | Pair | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/167 | False | Injected | Region | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/167 | False | Injected | Pair | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
38709/210 | True | Injected | Region | 2/8 | 6/8 | 0/8 | 6/8 | 0/8 | 0/8 | 0/8 | 0/8
38709/210 | True | Injected | Pair | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8

## Size of the interaction

RMS of changes along edges. Grid uses all unordered location contrasts. Uniform over edges. The inherited nested weighting is checked separately.

Site | Nearby | Scene | Readout | O | T | M | L | Largest
--- | --- | --- | --- | ---: | ---: | ---: | ---: | ---
40818/147 | False | Control | Grid | 1.442406 | 0.333544 | 0.1275515 | 2.886562 | L
40818/147 | False | Control | Peak | 2.34846 | 1.605423 | 0.3321833 | 5.47071 | L
40818/147 | False | Control | Pair | 0.8624459 | 0.3107957 | 0.0359979 | 1.35337 | L
40818/162 | False | Control | Grid | 0.02066728 | 0.04133892 | 0.02658902 | 0.03043384 | T
40818/162 | False | Control | Peak | 0.06722681 | 0.1115313 | 0.02855502 | 0.03772934 | T
40818/162 | False | Control | Pair | 0.00534197 | 0.01429326 | 0.01358327 | 0.02035453 | L
40818/147 | False | Injected | Grid | 0.04183175 | 0.2009143 | 0.01514968 | 0.2980412 | L
40818/147 | False | Injected | Region | 0.2866879 | 0.3250596 | 0.1004637 | 0.91703 | L
40818/147 | False | Injected | Pair | 0.01024022 | 0.2370415 | 0.01598956 | 0.04200283 | T
40818/162 | False | Injected | Grid | 0.01116604 | 0.03511224 | 0.009439946 | 0.04600594 | L
40818/162 | False | Injected | Region | N/A | N/A | N/A | N/A | N/A
40818/162 | False | Injected | Pair | 0.002024948 | 0.01615769 | 0.007833565 | 0.0240217 | L
135499/113 | True | Control | Grid | 0.062404 | 0.0675422 | 0.0179146 | 0.1508479 | L
135499/113 | True | Control | Peak | 0.08959241 | 0.03823166 | 0.01920468 | 0.2458998 | L
135499/113 | True | Control | Pair | N/A | N/A | N/A | N/A | N/A
135499/114 | True | Control | Grid | 0.07332113 | 0.07668113 | 0.01046488 | 0.2358466 | L
135499/114 | True | Control | Peak | 0.08402785 | 0.1175058 | 0.01900142 | 0.2305092 | L
135499/114 | True | Control | Pair | 0.03944901 | 0.003193691 | 0.004473486 | 0.2089403 | L
135499/199 | False | Control | Grid | 0.05476019 | 0.08635871 | 0.006743461 | 0.08653858 | L
135499/199 | False | Control | Peak | 0.1519995 | 0.1237607 | 0.003224967 | 0.2395245 | L
135499/199 | False | Control | Pair | 0.01459019 | 0.09592203 | 0.004736178 | 0.06276974 | T
135499/113 | True | Injected | Grid | 0.1021583 | 0.04018529 | 0.01278412 | 0.1376186 | L
135499/113 | True | Injected | Region | 0.1173436 | 0.04341861 | 0.01889854 | 0.2318595 | L
135499/113 | True | Injected | Pair | 0.06852377 | 0.01540124 | 0.02490669 | 0.04930293 | O
135499/114 | True | Injected | Grid | 0.07112692 | 0.07725006 | 0.007556363 | 0.298475 | L
135499/114 | True | Injected | Region | 0.03264104 | 0.04676181 | 0.01698557 | 0.01741239 | T
135499/114 | True | Injected | Pair | 0.03474004 | 0.06792365 | 0.01073615 | 0.06418 | T
135499/199 | False | Injected | Grid | 0.04284042 | 0.05565422 | 0.002837727 | 0.09449675 | L
135499/199 | False | Injected | Region | N/A | N/A | N/A | N/A | N/A
135499/199 | False | Injected | Pair | N/A | N/A | N/A | N/A | N/A
38709/86 | False | Control | Grid | 0.9761729 | 0.4143082 | 0.04337983 | 2.42038 | L
38709/86 | False | Control | Peak | 1.951237 | 1.149628 | 0.1070398 | 1.030932 | O
38709/86 | False | Control | Pair | N/A | N/A | N/A | N/A | N/A
38709/167 | False | Control | Grid | 0.1567281 | 0.2454046 | 0.03135988 | 0.5685283 | L
38709/167 | False | Control | Peak | 0.4188967 | 0.6434399 | 0.07300647 | 0.3312548 | T
38709/167 | False | Control | Pair | 0.06944695 | 0.08461111 | 0.01789373 | 0.06049481 | T
38709/210 | True | Control | Grid | 0.840525 | 0.2241964 | 0.1750107 | 0.9547711 | L
38709/210 | True | Control | Peak | 1.535749 | 0.7524677 | 0.1882067 | 2.035647 | L
38709/210 | True | Control | Pair | 0.4746312 | 0.1653246 | 0.3412505 | 0.1253251 | O
38709/86 | False | Injected | Grid | 1.184541 | 0.291787 | 0.05462424 | 1.448232 | L
38709/86 | False | Injected | Region | N/A | N/A | N/A | N/A | N/A
38709/86 | False | Injected | Pair | N/A | N/A | N/A | N/A | N/A
38709/167 | False | Injected | Grid | 0.2099057 | 0.1190253 | 0.06714077 | 0.9829474 | L
38709/167 | False | Injected | Region | N/A | N/A | N/A | N/A | N/A
38709/167 | False | Injected | Pair | 0.1287785 | 0.08951211 | 0.04479431 | 0.1107568 | O
38709/210 | True | Injected | Grid | 1.141647 | 0.5514726 | 0.2233732 | 1.212336 | L
38709/210 | True | Injected | Region | 1.070783 | 0.3961501 | 0.2702425 | 0.9465627 | O
38709/210 | True | Injected | Pair | 1.626258 | 0.3771278 | 0.4027728 | 1.232236 | O
