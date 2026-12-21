# D-375 · What moves the peak in the wide search?

[Protocol](../research/P6_D375_plan.md) · [Terms](../../results/p6/s3_arc_eligible_v1.json) · [Distances](../../results/p6/s3_arc_interference_v1.json) · [Rival definitions](P6_arc_signed_bound.md)

16 paired maps from 3 reused development galaxies. 6 nearby comparisons on 2 galaxies. Radius 0.3 arcsec. Labels name the errors retained. Every map keeps its own noise-dependent fit, direct signal and template cost. No alarm cutoff. Tied peaks have no unique location and get no win.

Subset | Errors kept | Nearest | Inside radius | Shared unique peak | Tied injected | Tied control | Control peak increased
---|---|---:|---:|---:|---:|---:|---:
nearby | both | 0/6 | 4/6 | 5/6 | 0/6 | 0/6 | 0/6
nearby | noise only | 0/6 | 6/6 | 2/6 | 0/6 | 0/6 | 2/6
nearby | smooth only | 0/6 | 3/6 | 3/6 | 0/6 | 0/6 | 0/6
nearby | neither | 4/6 | 6/6 | 0/6 | 0/6 | 0/6 | 0/6
other | both | 0/10 | 0/10 | 5/10 | 0/10 | 0/10 | 0/10
other | noise only | 0/10 | 0/10 | 5/10 | 0/10 | 0/10 | 3/10
other | smooth only | 0/10 | 0/10 | 8/10 | 0/10 | 0/10 | 1/10
other | neither | 0/10 | 0/10 | 3/10 | 0/10 | 0/10 | 3/10

Other disks are centered outside the radius. Their nearest trial can be far from the injection. A control has no true halo location. Shared peaks compare trial indices only. Control increases are relative to both errors present, with no detection interpretation.

## Nearby views by galaxy and stream

Galaxy | Stream | Errors kept | Nearest | Inside radius | Shared unique peak
---|---|---|---:|---:|---:
135499 | A | both | 0/2 | 2/2 | 2/2
135499 | A | noise only | 0/2 | 2/2 | 1/2
135499 | A | smooth only | 0/2 | 2/2 | 1/2
135499 | A | neither | 1/2 | 2/2 | 0/2
135499 | B | both | 0/2 | 2/2 | 1/2
135499 | B | noise only | 0/2 | 2/2 | 1/2
135499 | B | smooth only | 0/2 | 1/2 | 1/2
135499 | B | neither | 1/2 | 2/2 | 0/2
38709 | A | both | 0/1 | 0/1 | 1/1
38709 | A | noise only | 0/1 | 1/1 | 0/1
38709 | A | smooth only | 0/1 | 0/1 | 0/1
38709 | A | neither | 1/1 | 1/1 | 0/1
38709 | B | both | 0/1 | 0/1 | 1/1
38709 | B | noise only | 0/1 | 1/1 | 0/1
38709 | B | smooth only | 0/1 | 0/1 | 1/1
38709 | B | neither | 1/1 | 1/1 | 0/1

## Paired rankings

All indices start at zero. Gap compares the nearest to the highest rival. Radius gap compares best inside to best outside, or N/A if either set is empty.

Galaxy/site/stream | Nearby | Errors kept | Control peak | Control index | Increased | Injected peak | Winner | Distance (arcsec) | Nearest | Rank | Rival | Gap | Radius gap | Nearest wins | Inside | Shared
---|---|---|---:|---|---|---:|---|---:|---:|---:|---|---:|---:|---|---|---
38709/86/A | False | both | -7.563214 | 5 | False | -8.131247 | 5 | 1.277774 | 1 | 5 | 5 | -1.335572 | N/A | False | False | True
38709/86/A | False | noise only | 0.07295055 | 40 | True | 0.01396138 | 33 | 1.315421 | 1 | 33 | 33 | -0.1817464 | N/A | False | False | False
38709/86/A | False | smooth only | -7.568456 | 5 | False | -8.215639 | 5 | 1.277774 | 1 | 5 | 5 | -1.202497 | N/A | False | False | True
38709/86/A | False | neither | -0.03546027 | 5 | True | -0.1096861 | 3 | 1.152452 | 1 | 4 | 3 | -0.009416089 | N/A | False | False | False
38709/86/B | False | both | -7.721528 | 5 | False | -7.040067 | 5 | 1.277774 | 1 | 4 | 5 | -0.8516447 | N/A | False | False | True
38709/86/B | False | noise only | 0.2973822 | 42 | True | 0.0637168 | 42 | 1.510688 | 1 | 32 | 42 | -0.3362364 | N/A | False | False | True
38709/86/B | False | smooth only | -7.786032 | 5 | False | -7.058713 | 5 | 1.277774 | 1 | 4 | 5 | -0.7132288 | N/A | False | False | True
38709/86/B | False | neither | -0.0336568 | 5 | True | -0.1309354 | 3 | 1.152452 | 1 | 5 | 3 | -0.02181521 | N/A | False | False | False
38709/167/A | False | both | 4.669898 | 44 | False | 4.183533 | 43 | 2.425351 | 6 | 36 | 43 | -28.4879 | N/A | False | False | False
38709/167/A | False | noise only | 0.8183716 | 44 | False | 1.197574 | 44 | 2.485033 | 6 | 30 | 44 | -1.72307 | N/A | False | False | True
38709/167/A | False | smooth only | 3.767524 | 43 | False | 3.403901 | 43 | 2.425351 | 6 | 36 | 43 | -27.87248 | N/A | False | False | True
38709/167/A | False | neither | -0.2917514 | 33 | False | 0.03245548 | 44 | 2.485033 | 6 | 21 | 44 | -0.7221621 | N/A | False | False | False
38709/167/B | False | both | 1.990359 | 44 | False | 2.355939 | 44 | 2.485033 | 6 | 31 | 44 | -33.64657 | N/A | False | False | True
38709/167/B | False | noise only | 0.05667069 | 5 | False | -0.03878005 | 43 | 2.425351 | 6 | 22 | 43 | -0.8517224 | N/A | False | False | False
38709/167/B | False | smooth only | 1.952516 | 44 | False | 2.658728 | 44 | 2.485033 | 6 | 32 | 44 | -33.9193 | N/A | False | False | True
38709/167/B | False | neither | -0.2987601 | 33 | False | 0.06798165 | 44 | 2.485033 | 6 | 23 | 44 | -0.9284186 | N/A | False | False | False
38709/210/A | True | both | 0.185989 | 21 | False | -0.1566627 | 21 | 0.3042021 | 10 | 34 | 21 | -3.334624 | -0.2374887 | False | False | True
38709/210/A | True | noise only | 1.018429 | 22 | True | 1.356253 | 19 | 0.1694247 | 10 | 10 | 19 | -0.5891511 | 0.6128844 | False | True | False
38709/210/A | True | smooth only | -0.4047249 | 26 | False | -0.3457811 | 6 | 0.3345168 | 10 | 25 | 6 | -2.439755 | -0.09384653 | False | False | False
38709/210/A | True | neither | -0.1415381 | 6 | False | 1.472852 | 10 | 0.01593416 | 10 | 1 | 11 | 0.05355197 | 1.029939 | True | True | False
38709/210/B | True | both | 3.468471 | 44 | False | 3.768363 | 44 | 0.4119651 | 10 | 38 | 44 | -6.638521 | -3.797676 | False | False | True
38709/210/B | True | noise only | 0.8926782 | 22 | False | 2.409674 | 12 | 0.1457055 | 10 | 6 | 12 | -0.3926668 | 1.585964 | False | True | False
38709/210/B | True | smooth only | 3.430057 | 44 | False | 3.292626 | 44 | 0.4119651 | 10 | 37 | 44 | -7.098745 | -4.150297 | False | False | True
38709/210/B | True | neither | -0.1127233 | 6 | False | 1.081046 | 10 | 0.01593416 | 10 | 1 | 9 | 0.01859499 | 0.8120304 | True | True | False
40818/147/A | False | both | 4.708333 | 20 | False | 5.574189 | 30 | 0.6284623 | 3 | 35 | 30 | -6.330399 | -6.330399 | False | False | False
40818/147/A | False | noise only | 1.341767 | 23 | False | 1.222039 | 17 | 0.4720863 | 3 | 28 | 17 | -0.7799606 | -0.7799606 | False | False | False
40818/147/A | False | smooth only | 4.1727 | 40 | False | 4.816718 | 42 | 0.7786073 | 3 | 36 | 42 | -6.024545 | -6.024545 | False | False | False
40818/147/A | False | neither | -0.1458924 | 33 | False | 0.04909364 | 20 | 0.5754787 | 3 | 15 | 20 | -0.05863214 | -0.05863214 | False | False | False
40818/147/B | False | both | -0.707651 | 1 | False | 0.886845 | 40 | 0.787756 | 3 | 34 | 40 | -4.122717 | -4.122717 | False | False | False
40818/147/B | False | noise only | 1.519199 | 2 | True | 1.307094 | 2 | 0.3011585 | 3 | 2 | 2 | -0.2595959 | -0.2595959 | False | False | True
40818/147/B | False | smooth only | -2.186167 | 1 | False | 1.370249 | 40 | 0.787756 | 3 | 37 | 40 | -5.641944 | -5.641944 | False | False | False
40818/147/B | False | neither | -0.1830807 | 33 | True | 0.06883189 | 20 | 0.5754787 | 3 | 15 | 20 | -0.05715706 | -0.05715706 | False | False | False
40818/162/A | False | both | 2.995738 | 17 | False | 2.949338 | 17 | 1.918973 | 6 | 30 | 17 | -2.489842 | N/A | False | False | True
40818/162/A | False | noise only | 0.4140381 | 13 | False | 0.3690039 | 20 | 1.60685 | 6 | 8 | 20 | -0.09078037 | N/A | False | False | False
40818/162/A | False | smooth only | 2.726404 | 17 | False | 2.696129 | 17 | 1.918973 | 6 | 33 | 17 | -2.737854 | N/A | False | False | True
40818/162/A | False | neither | -0.009873294 | 39 | False | -0.006330206 | 39 | 2.104687 | 6 | 45 | 39 | -0.2166672 | N/A | False | False | True
40818/162/B | False | both | 1.841204 | 11 | False | 1.699398 | 10 | 1.916217 | 6 | 35 | 10 | -2.226619 | N/A | False | False | False
40818/162/B | False | noise only | 0.1705908 | 36 | False | 0.1511373 | 37 | 1.947042 | 6 | 45 | 37 | -1.419335 | N/A | False | False | False
40818/162/B | False | smooth only | 2.248698 | 10 | True | 2.099689 | 10 | 1.916217 | 6 | 23 | 10 | -1.578009 | N/A | False | False | True
40818/162/B | False | neither | -0.01019752 | 39 | False | -0.01118171 | 39 | 2.104687 | 6 | 45 | 39 | -0.2081142 | N/A | False | False | True
135499/113/A | True | both | 0.9605481 | 6 | False | 1.007316 | 6 | 0.2560064 | 22 | 10 | 6 | -0.4233776 | 0.7701106 | False | True | True
135499/113/A | True | noise only | 0.654037 | 1 | False | 0.7799581 | 7 | 0.2036129 | 22 | 11 | 7 | -0.3493278 | 0.5598531 | False | True | False
135499/113/A | True | smooth only | 0.2587917 | 6 | False | 0.3740821 | 13 | 0.2111319 | 22 | 5 | 13 | -0.04883159 | 0.2235105 | False | True | False
135499/113/A | True | neither | -0.02618816 | 5 | False | 0.171942 | 22 | 0.03243458 | 22 | 1 | 15 | 0.01446236 | 0.1102768 | True | True | False
135499/113/B | True | both | 0.5321733 | 6 | False | 0.06263425 | 25 | 0.289703 | 22 | 36 | 25 | -0.809859 | 0.0003451409 | False | True | False
135499/113/B | True | noise only | 0.6273352 | 20 | True | 0.7417827 | 21 | 0.1110542 | 22 | 5 | 21 | -0.1695052 | 0.4196027 | False | True | False
135499/113/B | True | smooth only | 0.4546951 | 6 | False | 0.02109194 | 44 | 0.3103564 | 22 | 45 | 44 | -1.196472 | -0.08401722 | False | False | False
135499/113/B | True | neither | -0.02303816 | 5 | False | 0.1441218 | 22 | 0.03243458 | 22 | 1 | 28 | 0.01904886 | 0.09831655 | True | True | False
135499/114/A | True | both | 2.949726 | 14 | False | 2.489188 | 14 | 0.2758747 | 30 | 22 | 14 | -1.550559 | 0.3765723 | False | True | True
135499/114/A | True | noise only | 0.3714062 | 16 | False | 0.6658529 | 16 | 0.1730681 | 30 | 22 | 16 | -0.4089842 | 0.1873476 | False | True | True
135499/114/A | True | smooth only | 2.603838 | 14 | False | 1.958776 | 14 | 0.2758747 | 30 | 23 | 14 | -1.156798 | 0.2177414 | False | True | True
135499/114/A | True | neither | -0.02990461 | 5 | False | 0.1299589 | 29 | 0.06423592 | 30 | 2 | 29 | -0.009740879 | 0.1096672 | False | True | False
135499/114/B | True | both | 1.718974 | 21 | False | 2.618273 | 21 | 0.2383142 | 30 | 22 | 21 | -1.709417 | 0.01631379 | False | True | True
135499/114/B | True | noise only | 0.42956 | 28 | False | 0.7317022 | 28 | 0.1442338 | 30 | 6 | 28 | -0.1512447 | 0.466576 | False | True | True
135499/114/B | True | smooth only | 1.636076 | 14 | False | 2.626097 | 14 | 0.2758747 | 30 | 28 | 14 | -2.174749 | 0.04752804 | False | True | True
135499/114/B | True | neither | -0.02781095 | 12 | False | 0.1330472 | 29 | 0.06423592 | 30 | 2 | 29 | -0.01009767 | 0.1201424 | False | True | False
135499/199/A | False | both | 2.226049 | 1 | False | 2.181505 | 1 | 1.844871 | 33 | 34 | 1 | -2.295891 | N/A | False | False | True
135499/199/A | False | noise only | 0.3714126 | 1 | False | 0.3633839 | 1 | 1.844871 | 33 | 22 | 1 | -1.066883 | N/A | False | False | True
135499/199/A | False | smooth only | 1.673636 | 1 | False | 1.634495 | 1 | 1.844871 | 33 | 34 | 1 | -1.106829 | N/A | False | False | True
135499/199/A | False | neither | -0.09331465 | 33 | False | -0.05546776 | 12 | 2.123396 | 33 | 2 | 12 | -0.005979011 | N/A | False | False | False
135499/199/B | False | both | 1.302747 | 24 | False | 1.395727 | 5 | 2.099794 | 33 | 29 | 5 | -1.010733 | N/A | False | False | False
135499/199/B | False | noise only | 0.2792393 | 0 | False | 0.3087506 | 0 | 1.835204 | 33 | 27 | 0 | -0.3770123 | N/A | False | False | True
135499/199/B | False | smooth only | 0.9905283 | 5 | False | 1.177087 | 5 | 2.099794 | 33 | 28 | 5 | -0.8051331 | N/A | False | False | True
135499/199/B | False | neither | -0.07827844 | 12 | False | -0.04566715 | 12 | 2.123396 | 33 | 6 | 12 | -0.03563471 | N/A | False | False | True

## Interactions after re-ranking

Both minus noise only minus smooth only plus neither. A change of rival can give a nonzero interaction even though fixed-trial scores add linearly.

Galaxy/site/stream | Gap interaction | Radius gap interaction
---|---:|---:
38709/86/A | 0.03925551 | N/A
38709/86/B | 0.1760053 | N/A
38709/167/A | 0.3854874 | N/A
38709/167/B | 0.1960271 | N/A
38709/210/A | -0.2521657 | 0.2734122
38709/210/B | 0.8714861 | -0.4213117
40818/147/A | 0.4154749 | 0.4154749
40818/147/B | 1.721666 | 1.721666
40818/162/A | 0.1221251 | N/A
40818/162/B | 0.5626102 | N/A
135499/113/A | -0.01075587 | 0.09702381
135499/113/B | 0.5751675 | -0.2369238
135499/114/A | 0.005482025 | 0.08115047
135499/114/B | 0.6064785 | -0.3776478
135499/199/A | -0.1281584 | N/A
135499/199/B | 0.1357777 | N/A

## Fixed rival check

Nearest minus the same rival throughout. Lower and upper identify D-374 bounds on nearby pairs. Interactions must vanish up to numerical precision.

Galaxy/site/stream | Role | Rival | Both | Noise only | Smooth only | Neither | Interaction
---|---|---:|---:|---:|---:|---:|---:
38709/86/A | observed | 5 | -1.335572 | -0.1237899 | -1.202497 | 0.009284936 | -3.952394e-14
38709/86/B | observed | 5 | -0.8516447 | -0.1508616 | -0.7132288 | -0.01244571 | 2.442491e-15
38709/167/A | observed | 43 | -28.4879 | -1.229419 | -27.87248 | -0.6139981 | -1.563194e-13
38709/167/B | observed | 44 | -33.64657 | -0.6556953 | -33.9193 | -0.9284186 | -2.131628e-14
38709/210/A | lower | 1 | -2.469959 | 0.8265627 | -2.345909 | 0.9506131 | 1.385558e-13
38709/210/A | upper | 17 | 0.002934507 | -0.1193518 | 0.4967555 | 0.3744692 | -3.053113e-14
38709/210/A | observed | 21 | -3.334624 | 0.02373332 | -2.134866 | 1.223492 | 2.247091e-13
38709/210/B | lower | 5 | -1.538849 | 0.09819223 | -1.197191 | 0.4398508 | 1.532108e-14
38709/210/B | upper | 12 | 0.1181122 | -0.3926668 | 0.8419325 | 0.3311535 | 9.281464e-14
38709/210/B | observed | 44 | -6.638521 | 3.20168 | -7.098745 | 2.741455 | -3.996803e-13
40818/147/A | observed | 30 | -6.330399 | -0.30784 | -5.861693 | 0.1608655 | 2.575717e-14
40818/147/B | observed | 40 | -4.122717 | 1.582939 | -5.641944 | 0.06371175 | 3.996803e-14
40818/162/A | observed | 17 | -2.489842 | 0.05409566 | -2.737854 | -0.1939162 | 8.792966e-14
40818/162/B | observed | 10 | -2.226619 | -0.8143207 | -1.578009 | -0.1657105 | 2.04281e-14
135499/113/A | upper | 1 | -0.1738724 | -0.2517804 | 0.3124641 | 0.234556 | 1.432188e-14
135499/113/A | observed | 6 | -0.4233776 | -0.2410581 | 0.03738866 | 0.2197081 | 1.976197e-14
135499/113/A | lower | 8 | -0.2650603 | -0.31284 | 0.1233844 | 0.07560473 | 1.373901e-14
135499/113/B | observed | 25 | -0.809859 | 0.3562998 | -1.051324 | 0.1148343 | 8.21565e-15
135499/113/B | upper | 35 | -0.007915678 | 0.3912108 | -0.3359981 | 0.06312831 | 1.376677e-14
135499/113/B | lower | 36 | -0.2021223 | 0.4587816 | -0.5721479 | 0.08875595 | 8.437695e-15
135499/114/A | lower | 7 | -0.9243759 | 0.1442448 | -0.7887534 | 0.2798673 | 5.218048e-14
135499/114/A | observed | 14 | -1.550559 | -0.1861837 | -1.156798 | 0.2075776 | 4.551914e-14
135499/114/A | upper | 18 | -0.04275974 | 0.01208977 | -0.01241883 | 0.04243068 | 2.114975e-14
135499/114/B | upper | 19 | -0.1246558 | 0.170874 | -0.2399155 | 0.05561427 | -1.476597e-14
135499/114/B | observed | 21 | -1.709417 | 0.2496635 | -1.847742 | 0.1113389 | -5.195844e-14
135499/114/B | lower | 23 | -0.1436983 | -0.04284986 | -0.09534501 | 0.005503455 | -1.101896e-14
135499/199/A | observed | 1 | -2.295891 | -1.066883 | -1.106829 | 0.1221793 | -2.4869e-14
135499/199/B | observed | 5 | -1.010733 | -0.2363278 | -0.8051331 | -0.03072786 | 1.176836e-14
