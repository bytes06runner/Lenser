# D-412 · What moves when the lens response is removed?

[Protocol](../research/P6_arc_lens_rivals.md) · [D-411 input report](P6_arc_positive_response.md)

J uses the original signed joint template. S removes the lens adjustment in the template. The fitted lens geometry and scoring covariance stay fixed. Changes are S minus J. Targets come from the simulated positions after scoring.


## Equal-galaxy comparison

Average fresh pairs within each disk and disks within each galaxy. Margin change is target minus original rival minus switching penalty. Absolute movements show size and need not add. Reverse penalty uses the S rival on J.

Group | Omission | Target | Old rival | Penalty | Margin change | Absolute target | Absolute old rival | Reverse penalty
--- | --- | --- | --- | --- | --- | --- | --- | ---
All | None | -0.01735956 | -2.182064 | 0.432741 | 1.731963 | 3.777197 | 2.618862 | 1.147892
All | 135499 | 0.469495 | -2.715238 | 0.4382613 | 2.746471 | 5.140156 | 3.336349 | 1.558548
All | 38709 | -2.456115 | -3.570839 | 0.6032718 | 0.5114525 | 3.235719 | 3.63055 | 1.420188
All | 40818 | 1.934541 | -0.2601145 | 0.2566898 | 1.937966 | 2.955715 | 0.8896882 | 0.4649404
Nearby | None | -0.269 | -0.4971819 | 0.3199431 | -0.09176122 | 0.6168204 | 0.9676484 | 0.2462157
Nearby | 135499 | 0.3026627 | 0.419337 | 0.007335677 | -0.12401 | 0.3026627 | 0.419337 | 0.002560083
Nearby | 38709 | -0.8406627 | -1.413701 | 0.6325506 | -0.05951242 | 0.9309782 | 1.51596 | 0.4898712

## Component movement

Absolute changes at fixed points with the same averaging. Smooth includes the frozen residual reprojected by each filter. Control uses the paired no-halo map at those trial indices.

Group | Omission | Target direct | Target smooth | Rival direct | Rival smooth | Target control | Rival control
--- | --- | --- | --- | --- | --- | --- | ---
All | None | 0.06725868 | 3.720357 | 0.05233526 | 2.604284 | 3.695566 | 2.663952
All | 135499 | 0.07573703 | 5.077873 | 0.06062565 | 3.331347 | 5.107724 | 3.514753
All | 38709 | 0.05136406 | 3.199908 | 0.05718154 | 3.630004 | 3.232385 | 3.701061
All | 40818 | 0.07467495 | 2.883289 | 0.03919858 | 0.8515009 | 2.746589 | 0.7760419
Nearby | None | 0.01493657 | 0.6053688 | 0.03955996 | 0.9296053 | 0.5469937 | 0.8321083
Nearby | 135499 | 0.0006973129 | 0.3024153 | 0.04965822 | 0.3696788 | 0.3340369 | 0.4056881
Nearby | 38709 | 0.02917583 | 0.9083223 | 0.0294617 | 1.489532 | 0.7599506 | 1.258528

## Matched controls at fixed locations

Fixed gain compares the nearest position with its original J rival. Control applies that same contrast at the same indices. Paired gain subtracts the control change from the injection change. Peak change compares free clipped control maxima. All columns use equal galaxy weights.

Group | Omission | Fixed gain | Control | Paired gain | Peak change
--- | --- | --- | --- | --- | ---
All | None | 2.164704 | 2.092119 | 0.07258504 | -0.7441412
All | 135499 | 3.184733 | 3.091028 | 0.09370458 | -0.9973115
All | 38709 | 1.114724 | 1.122082 | -0.007357599 | -1.539035
All | 40818 | 2.194656 | 2.063248 | 0.1314081 | 0.3039233
Nearby | None | 0.2281819 | 0.2158648 | 0.01231714 | 0.1089218
Nearby | 135499 | -0.1166744 | -0.07165128 | -0.04502307 | 0.4104972
Nearby | 38709 | 0.5730381 | 0.5033808 | 0.06965735 | -0.1926536

## Search safeguards

Each ratio counts selected disks within one pair. Changed rival compares sets. To or from zero includes any changed set involving zero. Nearest and inside require a unique positive winner. The disks share galaxies.

Group | Pair | Margin better | Margin worse | Changed rival | Between locations | To or from zero | Higher control | J nearest | S nearest | J inside | S inside
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | A | 5/8 | 3/8 | 3/8 | 1/8 | 2/8 | 2/8 | 0/8 | 0/8 | 1/8 | 0/8
All | B | 4/8 | 4/8 | 4/8 | 3/8 | 1/8 | 3/8 | 0/8 | 0/8 | 2/8 | 1/8
Nearby | A | 1/3 | 2/3 | 2/3 | 1/3 | 1/3 | 1/3 | 0/3 | 0/3 | 1/3 | 0/3
Nearby | B | 0/3 | 3/3 | 2/3 | 2/3 | 0/3 | 2/3 | 0/3 | 0/3 | 2/3 | 1/3

## Every margin

Rivals exclude the nearest trial but include zero. Offsets in arcseconds refer to the overall leader. No unique positive peak gives N/A.

Site | Nearby | Pair | Target | J rival | S rival | J gap | S gap | Penalty | Reverse | J offset | S offset | J control | S control
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | A | 3 | 40 | zero | -10.99901 | -10.95215 | 2.511217 | 9.876354 | 0.787756 | N/A | 2.882462 | 0
40818/147 | False | B | 3 | 33 | 40 | -10.76432 | -8.471949 | 0.6281559 | 0.1788296 | 0.727238 | 0.787756 | 8.186908 | 0
40818/162 | False | A | 6 | 11 | 11 | -9.387497 | -7.951576 | 0 | 0 | 1.99621 | 1.99621 | 10.34271 | 10.21498
40818/162 | False | B | 6 | 11 | 11 | -9.645688 | -8.141016 | 0 | 0 | 1.99621 | 1.99621 | 10.11005 | 9.946072
135499/113 | True | A | 22 | 12 | zero | -1.028722 | -1.478552 | 1.495379 | 0.5205624 | 0.3362336 | N/A | 0.5163709 | 0
135499/113 | True | B | 22 | 13 | 13 | -0.5182752 | -0.5421621 | 0 | 0 | 0.2111319 | 0.2111319 | 0.03229894 | 0.6830823
135499/114 | True | A | 30 | 25 | 20 | -1.262135 | -0.7673236 | 0.2277462 | 1.279334 | 0.1934116 | 0.3147551 | 2.145538 | 1.605805
135499/114 | True | B | 30 | 25 | 20 | -1.720264 | -1.979408 | 0.8070766 | 0.1595882 | 0.1934116 | 0.3147551 | 2.165593 | 1.800299
135499/199 | False | A | 33 | 1 | 1 | -2.20719 | -2.999692 | 0 | 0 | 1.844871 | 1.844871 | 3.389372 | 2.899995
135499/199 | False | B | 33 | 1 | 1 | -2.125146 | -2.876909 | 0 | 0 | 1.844871 | 1.844871 | 2.063614 | 1.896803
38709/86 | False | A | 1 | zero | zero | -24.86353 | -17.46066 | 0 | 0 | N/A | N/A | 0 | 0
38709/86 | False | B | 1 | zero | zero | -26.02565 | -19.55415 | 0 | 0 | N/A | N/A | 0 | 0
38709/167 | False | A | 6 | 43 | 43 | -33.75391 | -29.88018 | 0 | 0 | 2.425351 | 2.425351 | 3.918642 | 6.596583
38709/167 | False | B | 6 | zero | 43 | -38.70615 | -31.16832 | 0.5354046 | 3.61468 | N/A | 2.425351 | 0 | 1.574946
38709/210 | True | A | 10 | 44 | 44 | -1.432682 | -1.659869 | 0 | 0 | 0.4119651 | 0.4119651 | 1.417955 | 1.969416
38709/210 | True | B | 10 | 42 | 43 | -0.911752 | -0.932585 | 0.01467135 | 0.005120166 | 0.4175393 | 0.4069732 | 0.4844152 | 0.7539483

## Fixed locations

Changes are signed and refer to the target and the original J rival. A tie uses the mean over the tied set. Lift change subtracts the same control change.

Site | Pair | Location | Total | Direct | Smooth | Control | Lift change
--- | --- | --- | --- | --- | --- | --- | ---
40818/147 | A | Target | -9.829489 | 0.02656698 | -9.856056 | -10.36981 | 0.5403237
40818/147 | A | Original rival | -12.38757 | 0.05933394 | -12.4469 | -13.56398 | 1.176405
40818/147 | B | Target | -8.853154 | 0.026951 | -8.880105 | -9.397048 | 0.5438936
40818/147 | B | Original rival | -11.77368 | 0.06635426 | -11.84004 | -11.9034 | 0.129718
40818/162 | A | Target | 1.538418 | 0.07455891 | 1.463859 | 1.315196 | 0.2232219
40818/162 | A | Original rival | 0.102496 | 0.09193784 | 0.01055819 | -0.1277334 | 0.2302295
40818/162 | B | Target | 1.459579 | 0.08162766 | 1.377951 | 1.292026 | 0.1675526
40818/162 | B | Original rival | -0.04509305 | 0.0968084 | -0.1419014 | -0.163977 | 0.118884
135499/113 | A | Target | -0.9703924 | 0.01303981 | -0.9834322 | -0.87209 | -0.09830235
135499/113 | A | Original rival | -2.015942 | -0.001752924 | -2.014189 | -1.817086 | -0.1988559
135499/113 | B | Target | 0.180631 | 0.01588662 | 0.1647444 | 0.6161361 | -0.4355051
135499/113 | B | Original rival | 0.2045179 | -0.006067448 | 0.2105853 | 0.6065303 | -0.4020124
135499/114 | A | Target | -1.667442 | -0.05213659 | -1.615305 | -0.8792192 | -0.7882223
135499/114 | A | Original rival | -2.389999 | -0.06698521 | -2.323014 | -1.391074 | -0.9989255
135499/114 | B | Target | -0.9054479 | -0.03564029 | -0.8698076 | -0.6723569 | -0.2330909
135499/114 | B | Original rival | -1.45338 | -0.04304122 | -1.410339 | -1.219424 | -0.2339563
135499/199 | A | Target | -1.303824 | -0.09461469 | -1.209209 | -1.249055 | -0.05476856
135499/199 | A | Original rival | -0.5113218 | -0.04692659 | -0.4643952 | -0.4893775 | -0.02194428
135499/199 | B | Target | -1.279937 | -0.09049386 | -1.189443 | -0.9386403 | -0.3412968
135499/199 | B | Original rival | -0.5281735 | -0.04975342 | -0.4784201 | -0.2506061 | -0.2775674
38709/86 | A | Target | 7.402874 | 0.03135727 | 7.371517 | 7.179737 | 0.2231365
38709/86 | A | Original rival | 0 | 0 | 0 | 0 | 0
38709/86 | B | Target | 6.471497 | 0.02360932 | 6.447888 | 5.867506 | 0.6039911
38709/86 | B | Original rival | 0 | 0 | 0 | 0 | 0
38709/167 | A | Target | 6.607977 | 0.2705343 | 6.337442 | 6.406035 | 0.2019414
38709/167 | A | Original rival | 2.73425 | 0.1565397 | 2.577711 | 2.727029 | 0.007221227
38709/167 | B | Target | 8.073237 | 0.267392 | 7.805845 | 7.610216 | 0.4630201
38709/167 | B | Original rival | 0 | 0 | 0 | 0 | 0
38709/210 | A | Target | 0.365016 | -0.0004499099 | 0.3654659 | 0.4001448 | -0.03512882
38709/210 | A | Original rival | 0.592203 | 0.06254759 | 0.5296554 | 0.5616908 | 0.03051224
38709/210 | B | Target | 0.2403094 | 0.0009447159 | 0.2393647 | 0.267929 | -0.02761958
38709/210 | B | Original rival | 0.246471 | 0.03676885 | 0.2097022 | 0.2496855 | -0.003214492
