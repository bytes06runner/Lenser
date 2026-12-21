# D-386 · Where do the differences in fitted weights come from?

[Protocol](../research/P6_arc_anchor_covariance.md) · [Archive](../../results/p6/s3_arc_anchor_covariance_v1.json) · [Parent](P6_arc_anchor_effects.md)

8 sites, 3 nearby from 2 development galaxies. Radius 0.3 arcsec. M is fitted held-pixel variance, S source-light uncertainty at fixed geometry, L the extra covariance from the lens correction. Each comparison fixes the mean image. Hybrid scores are numerical interventions.

## Nearby sites · largest contribution across all trial pairs

Nested allocates D-385’s weighting effect. AA and BB keep both the exterior predictor and the raw template at the named fit. A tie counts toward no single lead.

Scene | Context | M leads | S leads | L leads
--- | --- | ---: | ---: | ---:
Injected | Nested | 0/3 | 3/3 | 0/3
Injected | AA | 0/3 | 2/3 | 1/3
Injected | AB | 0/3 | 2/3 | 1/3
Injected | BA | 0/3 | 3/3 | 0/3
Injected | BB | 0/3 | 3/3 | 0/3
Control | Nested | 0/3 | 3/3 | 0/3
Control | AA | 0/3 | 3/3 | 0/3
Control | AB | 0/3 | 2/3 | 1/3
Control | BA | 0/3 | 3/3 | 0/3
Control | BB | 0/3 | 3/3 | 0/3

## Signed contributions to changes of preferred location

For unique reversals, subtract A winner score from B winner score. Positive values favor B’s winner. C is the D-385 weighting part of the shift. Its signed M, S and L contributions sum to C. Smooth and signal columns isolate the indicated input term within each block. Noise and energy terms are also in C.

Site | Scene | A winner | B winner | C | M | S | L | Smooth M | Smooth S | Smooth L | Signal M | Signal S | Signal L
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | Injected | 30 | 40 | 2.365303 | 0.05301757 | -0.5364698 | 2.848755 | 0.0472617 | -0.5932439 | 3.072786 | 0.0001010043 | 0.009408177 | -0.01294478
40818/147 | Control | 8 | 1 | 2.485314 | 0.007600613 | 0.3060546 | 2.171659 | 0.01206084 | 0.2653156 | 2.255476 | 0 | 0 | 0
40818/162 | Injected | 17 | 10 | 0.6724809 | 0.003428988 | 0.5927383 | 0.07631359 | 0.001457775 | 0.7196576 | 0.07855387 | 2.944663e-06 | -0.00397969 | 0.001774344
40818/162 | Control | 17 | 10 | 0.6404874 | -0.003296975 | 0.5611677 | 0.08261668 | 0.00204227 | 0.6831061 | 0.08057407 | 0 | 0 | 0
135499/113 | Injected | 14 | 13 | 0.685797 | -0.007766765 | 0.5833246 | 0.1102392 | -0.01068348 | 0.577897 | 0.1206239 | 0.0004487774 | 0.002999299 | 0.01103741
135499/114 | Injected | 14 | 20 | 0.383101 | -0.004394666 | 0.5193059 | -0.1318103 | -0.003249278 | 0.4315277 | -0.1161974 | 0.000374659 | 0.02306266 | 0.001439915
135499/114 | Control | 14 | 21 | 0.05534084 | 0.01194144 | 0.07332408 | -0.02992469 | 0.01392091 | -0.00841812 | -0.03113787 | 0 | 0 | 0
135499/199 | Control | 1 | 5 | 0.4654082 | 0.0009789359 | 0.5724395 | -0.1080102 | -0.001926353 | 0.6437845 | -0.0818201 | 0 | 0 | 0
38709/167 | Injected | 43 | 44 | 3.580196 | 0.02683242 | 3.829152 | -0.2757882 | 0.0190746 | 3.898679 | -0.3270159 | 0.001584875 | -0.01162793 | 0.0007511125
38709/167 | Control | 43 | 44 | 2.375562 | 0.04075681 | 1.427523 | 0.9072816 | 0.03918605 | 1.3056 | 0.875978 | 0 | 0 | 0
38709/210 | Injected | 21 | 44 | 4.688114 | 0.111113 | 2.711289 | 1.865711 | -0.2020489 | 2.968342 | 2.25691 | 0.06339454 | 0.3606322 | 0.05936954
38709/210 | Control | 21 | 38 | 5.04435 | 0.05003626 | 3.577267 | 1.417047 | -0.1543426 | 2.296669 | 1.813703 | 0 | 0 | 0

## Descriptive check · changing S alone from the A fit

Freeze A prediction and template. Compare the two original winners and separately re-rank the whole grid. Gaps are B winner minus A winner. Only nearby injections with distinct unique winners enter this check.

Site | A winner | B winner | A gap | Gap after S swap | Full-grid winner after S swap
--- | ---: | ---: | ---: | ---: | ---:
135499/113 | 14 | 13 | -0.05541928 | 0.6042381 | 6
135499/114 | 14 | 20 | -0.4258049 | 0.07476101 | 20
38709/210 | 21 | 44 | -4.14362 | 0.1362512 | 6

## Regional gap and no-halo maximum

For injections use best inside minus best outside. Positive favors inside. N/A means a region has no trial. For controls use maximum score. Recompute winning indices in every switch. No alarm cutoff.

Site | Scene | C | M | S | L
--- | --- | ---: | ---: | ---: | ---:
40818/147 | Injected | -0.7059095 | -0.1262897 | 1.302268 | -1.881888
40818/147 | Control | -5.529368 | -0.03414571 | 0.01931742 | -5.514539
40818/162 | Injected | N/A | N/A | N/A | N/A
40818/162 | Control | -0.5843193 | 0.07047951 | -0.9704275 | 0.3156286
135499/113 | Injected | -0.05016957 | -0.03021528 | -0.09842168 | 0.07846739
135499/113 | Control | 0.9817459 | -0.03382646 | 0.7119743 | 0.303598
135499/114 | Injected | -0.3724256 | 0.006998654 | -0.4848613 | 0.1054371
135499/114 | Control | -0.962697 | -0.04253083 | -0.1247001 | -0.7954661
135499/199 | Injected | N/A | N/A | N/A | N/A
135499/199 | Control | -0.01420265 | -0.001178394 | 0.1581376 | -0.1711619
38709/86 | Injected | N/A | N/A | N/A | N/A
38709/86 | Control | 0.1193473 | 0.2704842 | 0.808958 | -0.9600948
38709/167 | Injected | N/A | N/A | N/A | N/A
38709/167 | Control | 0.4076276 | 0.250818 | -1.609827 | 1.766637
38709/210 | Injected | -0.566266 | -0.02076134 | -0.3722942 | -0.1732104
38709/210 | Control | 2.692713 | -0.1494213 | 1.81147 | 1.030664

## All-pair magnitudes

Root mean square score contrasts over unordered trial pairs. Average signed effects over contexts before computing magnitudes. These magnitudes do not add. C is the magnitude of the summed effect.

Site | Nearby | Scene | C | M | S | L | AA M | AA S | AA L | BB M | BB S | BB L
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | Injected | 1.42917 | 0.1060635 | 1.330943 | 1.459727 | 0.1086382 | 1.349791 | 1.553655 | 0.1034947 | 1.319393 | 1.39168
40818/147 | False | Control | 2.762756 | 0.1747058 | 1.320114 | 2.76021 | 0.1689547 | 1.156681 | 3.207124 | 0.1880801 | 1.747255 | 2.466668
40818/162 | False | Injected | 0.9610777 | 0.01576908 | 0.8778532 | 0.2351765 | 0.01532758 | 0.8671849 | 0.2256347 | 0.01628792 | 0.8886105 | 0.2510555
40818/162 | False | Control | 0.8201429 | 0.0418551 | 0.783597 | 0.2429283 | 0.04162702 | 0.7848753 | 0.2759263 | 0.04214032 | 0.7827855 | 0.2201343
135499/113 | True | Injected | 0.4841496 | 0.01331432 | 0.4451441 | 0.1312883 | 0.01721775 | 0.4841624 | 0.2310743 | 0.0112029 | 0.4085924 | 0.2964829
135499/113 | True | Control | 0.5015226 | 0.01174399 | 0.4237178 | 0.1770272 | 0.01244874 | 0.4417789 | 0.2770511 | 0.01138617 | 0.4119525 | 0.1420594
135499/114 | True | Injected | 0.6531578 | 0.01384694 | 0.5126894 | 0.2371498 | 0.01346448 | 0.5490552 | 0.2479397 | 0.01439843 | 0.4769034 | 0.2294601
135499/114 | True | Control | 0.419794 | 0.02438529 | 0.4304984 | 0.3123638 | 0.026704 | 0.4386989 | 0.3097983 | 0.02233183 | 0.4223227 | 0.359685
135499/199 | False | Injected | 0.3045585 | 0.002118616 | 0.3532986 | 0.3864559 | 0.002594662 | 0.3625147 | 0.4474572 | 0.002330216 | 0.3470816 | 0.3274564
135499/199 | False | Control | 0.3494756 | 0.006671668 | 0.4088688 | 0.2588908 | 0.005813882 | 0.4153072 | 0.3079401 | 0.007622345 | 0.4094324 | 0.2118998
38709/86 | False | Injected | 0.8122186 | 0.07440461 | 0.5484732 | 0.6084488 | 0.08363963 | 0.7459614 | 0.8720291 | 0.06782264 | 0.807481 | 0.5692415
38709/86 | False | Control | 0.8527962 | 0.1454137 | 0.7784667 | 1.21305 | 0.1623764 | 0.6200533 | 0.851332 | 0.1301835 | 1.17422 | 1.572958
38709/167 | False | Injected | 4.206641 | 0.1461167 | 3.312695 | 1.664161 | 0.1465821 | 3.275531 | 1.689535 | 0.1458609 | 3.353505 | 1.645878
38709/167 | False | Control | 3.159332 | 0.2488711 | 1.577531 | 1.732762 | 0.2403411 | 1.660026 | 1.741697 | 0.2585793 | 1.502202 | 1.796514
38709/210 | True | Injected | 2.122707 | 0.2095579 | 1.555567 | 0.9128123 | 0.2109623 | 1.370801 | 1.47733 | 0.2382196 | 1.949753 | 1.54989
38709/210 | True | Control | 2.342255 | 0.1256382 | 1.787514 | 0.7842116 | 0.1183603 | 1.804237 | 1.155252 | 0.1371041 | 1.839564 | 0.8476663

## Winners when switching each covariance block

OT fixes prediction and template. The three column letters indicate the origins of M, S and L. Read AA from left to right and BB from right to left to start from the original fits. Mixed OT contexts and all signed terms are in the archive. Ties list all indices.

Site | Scene | OT | AAA | AAB | ABA | ABB | BAA | BAB | BBA | BBB
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | Injected | AA | 30 | 40 | 44 | 40 | 30 | 40 | 44 | 40
40818/147 | Injected | BB | 30 | 40 | 8 | 40 | 30 | 40 | 8 | 40
40818/147 | Control | AA | 8 | 40 | 33 | 1 | 8 | 40 | 33 | 1
40818/147 | Control | BB | 33 | 40 | 33 | 1 | 33 | 40 | 33 | 1
40818/162 | Injected | AA | 17 | 17 | 16 | 10 | 17 | 17 | 16 | 10
40818/162 | Injected | BB | 17 | 17 | 10 | 10 | 17 | 17 | 10 | 10
40818/162 | Control | AA | 17 | 17 | 16 | 10 | 17 | 17 | 16 | 10
40818/162 | Control | BB | 17 | 17 | 10 | 10 | 17 | 17 | 10 | 10
135499/113 | Injected | AA | 14 | 13 | 6 | 13 | 14 | 13 | 6 | 13
135499/113 | Injected | BB | 15 | 15 | 13 | 13 | 15 | 15 | 13 | 13
135499/113 | Control | AA | 6 | 6 | 6 | 6 | 13 | 6 | 6 | 6
135499/113 | Control | BB | 13 | 6 | 6 | 6 | 13 | 6 | 6 | 6
135499/114 | Injected | AA | 14 | 14 | 20 | 14 | 14 | 14 | 20 | 14
135499/114 | Injected | BB | 14 | 14 | 20 | 20 | 14 | 14 | 20 | 20
135499/114 | Control | AA | 14 | 15 | 14 | 14 | 15 | 15 | 14 | 21
135499/114 | Control | BB | 14 | 15 | 20 | 21 | 14 | 15 | 20 | 21
135499/199 | Injected | AA | 1 | 1 | 5 | 1 | 1 | 1 | 5 | 1
135499/199 | Injected | BB | 1 | 1 | 5 | 1 | 1 | 1 | 5 | 1
135499/199 | Control | AA | 1 | 1 | 5 | 5 | 1 | 1 | 5 | 5
135499/199 | Control | BB | 1 | 1 | 5 | 5 | 1 | 1 | 5 | 5
38709/86 | Injected | AA | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5
38709/86 | Injected | BB | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5
38709/86 | Control | AA | 5 | 5 | 1 | 5 | 5 | 5 | 1 | 5
38709/86 | Control | BB | 5 | 5 | 1 | 5 | 5 | 5 | 1 | 5
38709/167 | Injected | AA | 43 | 43 | 44 | 44 | 43 | 43 | 44 | 44
38709/167 | Injected | BB | 43 | 43 | 44 | 44 | 43 | 43 | 44 | 44
38709/167 | Control | AA | 43 | 44 | 44 | 44 | 43 | 44 | 44 | 44
38709/167 | Control | BB | 43 | 44 | 44 | 44 | 43 | 44 | 44 | 44
38709/210 | Injected | AA | 21 | 9 | 6 | 9 | 21 | 9 | 6 | 9
38709/210 | Injected | BB | 26 | 44 | 44 | 44 | 26 | 44 | 44 | 44
38709/210 | Control | AA | 21 | 21 | 44 | 44 | 20 | 21 | 44 | 44
38709/210 | Control | BB | 21 | 21 | 44 | 38 | 27 | 21 | 44 | 38

Largest total covariance condition number 278309.8. Largest absolute inverse-identity discrepancy 4.74154e-12. Repeated views, controls and contexts share information. No blind detection test.
