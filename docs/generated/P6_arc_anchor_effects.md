# D-385 · Same pixels, different fitted operators

[Design](../research/P6_arc_anchor_effects.md) · [Archive](../../results/p6/s3_arc_anchor_effects_v1.json) · [Mean image comparison](P6_arc_paired_regions.md)

8 paired sites, 3 nearby on 2 development galaxies. Radius 0.3 arcsec. Every scene uses the identical mean image under fits A and B. Control and injection have separate images. O predicts held pixels from the exterior. C sets their weights. T is the raw halo pattern. Only AAA and BBB correspond to the original fitted operators.

## Nearby sites

Scene | Winner set changes | Unique reversals | O leads | C leads | T leads | Smooth leads | Signal leads | Noise leads | Penalty leads
--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
Control | 2/3 | 2/3 | 0/3 | 3/3 | 0/3 | 3/3 | 0/3 | 0/3 | 0/3
Injected | 3/3 | 3/3 | 0/3 | 3/3 | 0/3 | 3/3 | 0/3 | 0/3 | 0/3

## Endpoint comparisons

Gap is the strongest inside score minus the strongest outside. N/A means one region has no trial. Rank refers to the nearest grid trial. Control peaks are uncalibrated.

Site | Nearby | Nearest | A winner | B winner | A rank | B rank | A gap | B gap | Control A winner | Control B winner | Control A peak | Control B peak
--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | 3 | 30 | 40 | 35 | 35 | -5.104318 | -4.433673 | 8 | 1 | 4.730916 | -1.196727
40818/162 | False | 6 | 17 | 10 | 35 | 29 | N/A | N/A | 17 | 10 | 2.894278 | 2.114023
135499/113 | True | 22 | 14 | 13 | 7 | 40 | 0.4165269 | 0.08599109 | 6 | 6 | 0.5333719 | 1.024555
135499/114 | True | 30 | 14 | 20 | 21 | 27 | 0.4024673 | -0.01833277 | 14 | 21 | 2.948404 | 2.067659
135499/199 | False | 33 | 1 | 1 | 38 | 31 | N/A | N/A | 1 | 5 | 1.665215 | 0.9879735
38709/86 | False | 1 | 5 | 5 | 5 | 4 | N/A | N/A | 5 | 5 | -7.635108 | -7.809941
38709/167 | False | 6 | 43 | 44 | 36 | 32 | N/A | N/A | 43 | 44 | 3.983232 | 2.396438
38709/210 | True | 10 | 21 | 44 | 26 | 38 | -0.101658 | -2.812833 | 21 | 38 | 0.05995223 | 3.258977

## All-pair score differences

Root mean square over every unordered trial pair. The first group allocates the change among fitted operators. The second splits signed score terms. Magnitudes do not add. Noise is the same realized noise weighted differently by each fit.

Site | Scene | Total | O | C | T | Smooth | Signal | Noise | Penalty
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | Injected | 1.321232 | 0.5594051 | 1.42917 | 0.7621372 | 1.313676 | 0.009751681 | 0.2289227 | 0.03993658
40818/147 | Control | 2.441319 | 2.721006 | 2.762756 | 1.613117 | 2.535384 | 0 | 0.187283 | 0.0548905
40818/162 | Injected | 0.9691957 | 0.07049477 | 0.9610777 | 0.1908861 | 1.096682 | 0.007550379 | 0.1476093 | 0.005160527
40818/162 | Control | 0.8221788 | 0.1057439 | 0.8201429 | 0.1894859 | 0.9442681 | 0 | 0.151235 | 0.005163363
135499/113 | Injected | 0.501685 | 0.2879515 | 0.4841496 | 0.07527243 | 0.5935823 | 0.02001698 | 0.1370697 | 0.01722775
135499/113 | Control | 0.5441064 | 0.1774959 | 0.5015226 | 0.06113004 | 0.5675822 | 0 | 0.2061481 | 0.01615555
135499/114 | Injected | 0.5817082 | 0.1738128 | 0.6531578 | 0.1471989 | 0.53495 | 0.02032663 | 0.1577837 | 0.01118873
135499/114 | Control | 0.3660828 | 0.2425285 | 0.419794 | 0.2297741 | 0.4316558 | 0 | 0.1416279 | 0.01679332
135499/199 | Injected | 0.1762966 | 0.1086685 | 0.3045585 | 0.1461779 | 0.175243 | 0.01725416 | 0.1138101 | 0.03044924
135499/199 | Control | 0.2823586 | 0.1577891 | 0.3494756 | 0.1595979 | 0.2898156 | 0 | 0.1060506 | 0.02788799
38709/86 | Injected | 0.8119006 | 1.531932 | 0.8122186 | 0.4952893 | 0.7736183 | 0.01837588 | 0.09354015 | 0.01170815
38709/86 | Control | 0.9809185 | 0.6613664 | 0.8527962 | 0.5488359 | 0.9383055 | 0 | 0.08593199 | 0.01151204
38709/167 | Injected | 3.99282 | 0.6249423 | 4.206641 | 0.3180059 | 3.997505 | 0.1183808 | 0.1863003 | 0.0423186
38709/167 | Control | 1.809309 | 0.5555416 | 3.159332 | 1.670855 | 1.727942 | 0 | 0.4435927 | 0.1045015
38709/210 | Injected | 3.140914 | 1.421528 | 2.122707 | 0.7523846 | 3.966376 | 0.7528044 | 0.7536282 | 0.5641501
38709/210 | Control | 3.197957 | 0.6841481 | 2.342255 | 0.836946 | 2.879829 | 0 | 0.4142546 | 0.281097

## Signed switches for distinct unique winners

Freeze both endpoint winners and subtract the A winner score from the B winner score. Each decomposition adds to the change in that advantage. Positive contributions favor the B winner. SD is the conditional direct-noise standard deviation of the change including the shared draw. Winner pairs were selected after observing the maps. No significance test.

Site | Scene | B minus A winner on fit A | B minus A winner on fit B | O | C | T | Smooth | Signal | Noise | Penalty | SD
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | Injected | -0.8844447 | 1.538644 | -0.4883966 | 2.365303 | 0.5461823 | 2.540589 | -0.006345914 | -0.09672474 | -0.01442972 | 0.1299768
40818/147 | Control | -0.459814 | 1.545295 | 0.2932218 | 2.485314 | -0.7734267 | 2.038145 | 0 | -0.02575052 | -0.00728543 | 0.09872436
40818/162 | Injected | -0.4746755 | 0.2717219 | 0.004470653 | 0.6724809 | 0.06944589 | 0.8803787 | -0.004473965 | -0.1271299 | -0.002377413 | 0.04815461
40818/162 | Control | -0.5910634 | 0.1119695 | -0.01090363 | 0.6404874 | 0.07344909 | 0.8368693 | 0 | -0.1297268 | -0.004109572 | 0.04717501
135499/113 | Injected | -0.05541928 | 0.4404043 | -0.1976772 | 0.685797 | 0.007703759 | 0.4971261 | 0.02772597 | 0.008846622 | -0.0378751 | 0.09541722
135499/114 | Injected | -0.4258049 | 0.01833277 | 0.002843371 | 0.383101 | 0.05819333 | 0.3092942 | 0.02488369 | 0.122183 | -0.01222325 | 0.07612097
135499/114 | Control | -0.0591829 | 0.02844995 | -0.0126006 | 0.05534084 | 0.04489261 | -0.04722629 | 0 | 0.1370893 | -0.002230166 | 0.09749748
135499/199 | Control | -0.2418838 | 0.0448345 | -0.1841496 | 0.4654082 | 0.005459606 | 0.4041731 | 0 | -0.1506977 | 0.03324288 | 0.09951975
38709/167 | Injected | -0.7545607 | 2.819047 | 0.04100774 | 3.580196 | -0.04759654 | 3.603344 | -0.002474172 | -0.03810463 | 0.01084244 | 0.09860018
38709/167 | Control | -0.278782 | 1.857502 | -0.05199275 | 2.375562 | -0.187285 | 1.984294 | 0 | 0.1183017 | 0.03368791 | 0.1035846
38709/210 | Injected | -4.14362 | 3.03111 | 2.31823 | 4.688114 | 0.1683869 | 7.466782 | 0.1979358 | 0.07087463 | -0.5608621 | 0.6798532
38709/210 | Control | -3.270329 | 3.130857 | 1.098046 | 5.04435 | 0.2587902 | 5.609455 | 0 | 0.8318532 | -0.04012288 | 0.4933016

## Nearby winner changes by switch context

For the same fixed winners, range of the signed change in B minus A winner advantage when switching each component alone from fit A to B, across all backgrounds. A range spanning zero indicates context dependence.

Site | Scene | O min | O max | C min | C max | T min | T max
--- | --- | ---: | ---: | ---: | ---: | ---: | ---:
135499/113 | Injected | -0.279697 | -0.1191241 | 0.6123939 | 0.7609336 | -0.02226784 | 0.03420854
135499/114 | Injected | -0.006864788 | 0.01954491 | 0.328752 | 0.4503369 | 0.0006655129 | 0.1222505
135499/114 | Control | -0.01848071 | -0.004579482 | 0.04867226 | 0.06415041 | 0.03669144 | 0.05633804
38709/210 | Injected | 1.463702 | 3.626952 | 3.82308 | 6.007341 | -0.758349 | 0.8680256
38709/210 | Control | 0.7578951 | 1.424035 | 4.824017 | 5.293006 | 0.07397727 | 0.4719259

## Nearby inside versus outside shifts

Descriptive check of the change in the regional gap from fit A to fit B. Recompute both regional winners at every switch. Positive values favor the inside.

Site | B gap minus A gap | O | C | T
--- | ---: | ---: | ---: | ---:
135499/113 | -0.3305358 | -0.3939968 | -0.05016957 | 0.1136305
135499/114 | -0.4208 | 0.001350321 | -0.3724256 | -0.04972472
38709/210 | -2.711175 | -1.561858 | -0.566266 | -0.5830506

## Winners for every switch combination

Letters select anchors in O, C, T order. Ties list every winning index.

Site | Scene | AAA | AAB | ABA | ABB | BAA | BAB | BBA | BBB
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | Injected | 30 | 40 | 40 | 33 | 30 | 30 | 40 | 40
40818/147 | Control | 8 | 15 | 1 | 1 | 40 | 33 | 40 | 1
40818/162 | Injected | 17 | 17 | 10 | 10 | 17 | 17 | 10 | 10
40818/162 | Control | 17 | 17 | 10 | 10 | 17 | 17 | 10 | 10
135499/113 | Injected | 14 | 14 | 13 | 13 | 15 | 15 | 25 | 13
135499/113 | Control | 6 | 6 | 6 | 6 | 13 | 13 | 6 | 6
135499/114 | Injected | 14 | 14 | 14 | 20 | 14 | 14 | 20 | 20
135499/114 | Control | 14 | 14 | 21 | 21 | 15 | 14 | 14 | 21
135499/199 | Injected | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1
135499/199 | Control | 1 | 1 | 5 | 5 | 1 | 1 | 5 | 5
38709/86 | Injected | 5 | 5 | 5 | 1 | 5 | 5 | 5 | 5
38709/86 | Control | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5
38709/167 | Injected | 43 | 43 | 44 | 44 | 43 | 43 | 44 | 44
38709/167 | Control | 43 | 43 | 44 | 44 | 43 | 43 | 44 | 44
38709/210 | Injected | 21 | 21 | 9 | 9 | 21 | 26 | 44 | 44
38709/210 | Control | 21 | 20 | 44 | 44 | 21 | 21 | 38 | 38

Repeated development scenes only. No favored anchor, new detector, alarm calibration or holdout result.
