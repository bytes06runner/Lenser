# D-399 · Which errors remain in the halo score?

[Plan](../research/P6_arc_source_residuals.md) · [Archive](../../results/p6/s3_arc_source_cubic_v1.json) · [Reconstruction](P6_arc_source_cubic.md)

All rows retain the injected signal. The labels specify which error terms remain. Both is the measured score. Every replay retains the noisy fit. Margins compare the nearest trial with the strongest other trial after profiling. Ties include any shared first place. A nonpositive nearest projection produces a zero score.

Basis | Errors kept | Nearby wins | Ties | Nonpositive nearest
--- | --- | ---: | ---: | ---:
Native | Isolated | 2/3 | 0/3 | 0/3
Native | Smooth | 0/3 | 0/3 | 2/3
Native | Noise | 0/3 | 0/3 | 0/3
Native | Both | 0/3 | 0/3 | 1/3
Cubic | Isolated | 2/3 | 0/3 | 0/3
Cubic | Smooth | 0/3 | 0/3 | 2/3
Cubic | Noise | 0/3 | 0/3 | 0/3
Cubic | Both | 0/3 | 0/3 | 1/3

## All injected sites

The first group gives margins. The second gives changes on adding smooth error (S) or direct noise (N), with the other absent or present. Interaction is the difference between those conditional changes. It includes changes of competing trial.

Site | Nearby | Basis | Isolated | Smooth | Noise | Both | S alone | S after N | N alone | N after S | Interaction
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | Cubic | -0.02363282 | -36.02848 | -0.1578958 | -37.87497 | -36.00485 | -37.71708 | -0.134263 | -1.846495 | -1.712232
40818/147 | False | Native | -0.01153202 | -11.68083 | -0.3133534 | -9.152872 | -11.6693 | -8.839518 | -0.3018214 | 2.527957 | 2.829779
40818/162 | False | Cubic | -0.001087767 | -77.64514 | -0.2432144 | -81.51484 | -77.64405 | -81.27162 | -0.2421266 | -3.869696 | -3.627569
40818/162 | False | Native | -0.0009676116 | -46.71216 | -0.3481837 | -48.86947 | -46.71119 | -48.52129 | -0.3472161 | -2.157317 | -1.810101
135499/113 | True | Cubic | 0.02337025 | -0.02886299 | -0.5138028 | -0.6562094 | -0.05223324 | -0.1424066 | -0.5371731 | -0.6273464 | -0.09017333
135499/113 | True | Native | 0.02023174 | -0.03205115 | -0.2951871 | -0.5347184 | -0.05228289 | -0.2395313 | -0.3154189 | -0.5026673 | -0.1872484
135499/114 | True | Cubic | -0.01134062 | -5.553657 | -1.314462 | -7.784197 | -5.542316 | -6.469734 | -1.303122 | -2.23054 | -0.9274185
135499/114 | True | Native | -0.01026524 | -9.610304 | -1.054748 | -11.77703 | -9.600039 | -10.72228 | -1.044483 | -2.166722 | -1.122239
135499/199 | False | Cubic | -0.006001721 | -2.77838 | -0.04744458 | -3.596952 | -2.772379 | -3.549508 | -0.04144285 | -0.818572 | -0.7771291
135499/199 | False | Native | -0.003885241 | -3.933317 | -0.01685783 | -4.667301 | -3.929432 | -4.650443 | -0.01297258 | -0.7339838 | -0.7210112
38709/86 | False | Cubic | 0 | 0 | -0.02849707 | 0 | 0 | 0.02849707 | -0.02849707 | 0 | 0.02849707
38709/86 | False | Native | 0 | 0 | -0.03776091 | 0 | 0 | 0.03776091 | -0.03776091 | 0 | 0.03776091
38709/167 | False | Cubic | -0.176238 | -3.824606 | -0.6074973 | -5.263449 | -3.648368 | -4.655951 | -0.4312593 | -1.438842 | -1.007583
38709/167 | False | Native | -0.1293958 | -5.625119 | -0.3146076 | -6.619896 | -5.495723 | -6.305289 | -0.1852118 | -0.9947775 | -0.8095657
38709/210 | True | Cubic | 0.08523716 | -0.1549321 | -0.2951805 | -0.02227718 | -0.2401693 | 0.2729034 | -0.3804177 | 0.1326549 | 0.5130726
38709/210 | True | Native | 0.06000138 | -0.1781994 | -0.310788 | -0.1821689 | -0.2382008 | 0.1286192 | -0.3707894 | -0.003969438 | 0.3668199

## Nearby signed projections

Each term is divided by the square root of the averaged template energy. The measured score is half the square of the positive part of the total. Rivals are the strongest alternatives on the measured map. The units are model-dependent and have no calibrated significance.

Site | Basis | Role | Trial | Signal | Smooth | Noise | Total
--- | --- | --- | ---: | ---: | ---: | ---: | ---:
135499/113 | Cubic | Nearest | 22 | 0.6146125 | -1.193992 | 0.7692706 | 0.1898912
135499/113 | Cubic | Rival | 13 | 0.2961737 | -0.2501095 | 1.115175 | 1.16124
135499/113 | Native | Nearest | 22 | 0.5750328 | -1.28377 | 0.7418488 | 0.03311173
135499/113 | Native | Rival | 13 | 0.2883842 | -0.125387 | 0.8716686 | 1.034666
135499/114 | Cubic | Nearest | 30 | 0.5311246 | 1.279374 | 0.6030357 | 2.413534
135499/114 | Cubic | Rival | 21 | 0.2528379 | 3.209265 | 1.163212 | 4.625315
135499/114 | Native | Nearest | 30 | 0.5035173 | 1.257281 | 0.7499014 | 2.5107
135499/114 | Native | Rival | 14 | 0.110515 | 4.613998 | 0.7397043 | 5.464217
38709/210 | Cubic | Nearest | 10 | 1.921499 | -3.297656 | 0.268952 | -1.107205
38709/210 | Cubic | Rival | 44 | -0.4802771 | 0.9171433 | -0.2257872 | 0.211079
38709/210 | Native | Nearest | 10 | 1.598244 | -2.822177 | 0.3889159 | -0.8350172
38709/210 | Native | Rival | 22 | 0.4085367 | -1.044424 | 1.239491 | 0.6036039
