# D-431 · Ignore the difference between exterior predictions

[Protocol](../research/P6_arc_lens_null.md) · [Screen](P6_arc_lens_pool.md)

Native and Null use the same fitted covariance. Null removes one direction per exterior fit. A and B are dependent pairs with the same clean hidden light. Nearest means a unique positive peak at the closest trial. Regional uses the inherited radius. Clear also requires a nearest win above the control maximum.


## Retained template energy

Minimum over all exposures and trials of each pair. Target uses the ratio of sums across the injected pair at the closest trial. Energy describes the model, while direct response uses the simulated injection.

Disk | Nearby | Pair | Control min | Injection min | Injection target
--- | --- | --- | --- | --- | ---
40818/147 | False | A | 0.9618302 | 0.9752295 | 0.9956683
40818/147 | False | B | 0.9561734 | 0.93814 | 0.9862883
40818/162 | False | A | 0.9454727 | 0.9312942 | 0.9826074
40818/162 | False | B | 0.9248673 | 0.9113629 | 0.9715612
135499/113 | True | A | 0.8923925 | 0.9469639 | 0.9599156
135499/113 | True | B | 0.8333668 | 0.9322607 | 0.9591507
135499/114 | True | A | 0.924558 | 0.9503539 | 0.964214
135499/114 | True | B | 0.9661746 | 0.9327198 | 0.9766491
135499/199 | False | A | 0.9564004 | 0.9537734 | 0.9805362
135499/199 | False | B | 0.9221577 | 0.915925 | 0.9522889
38709/86 | False | A | 0.976333 | 0.9755088 | 0.9994373
38709/86 | False | B | 0.9798135 | 0.9679763 | 0.9995971
38709/167 | False | A | 0.944862 | 0.9393572 | 0.9993985
38709/167 | False | B | 0.9235771 | 0.9182541 | 0.9983522
38709/210 | True | A | 0.9855373 | 0.9840891 | 0.9966422
38709/210 | True | B | 0.9874108 | 0.9830897 | 0.9950429

## Individual outcomes

Direct uses the known injection. Lift subtracts the control at the same target. Gap subtracts the strongest rival or zero from the full target. The control peak includes zero.

Disk | Nearby | Pair | Mode | Nearest | Leader | Rivals | Target | Gap | Direct | Lift | Control peak | Direct win | Nearest win | Regional | Clear
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | A | Native | 3 | 40 | 40 | -1.122661 | -10.99901 | 0.2595782 | 4.648128 | 2.882462 | False | False | False | False
40818/147 | False | A | Null | 3 | 33 | 33 | -1.556363 | -10.66849 | 0.2588025 | 4.499463 | 2.795651 | False | False | False | False
40818/147 | False | B | Native | 3 | 33 | 33 | 0.4061689 | -10.76432 | 0.2768087 | 2.600735 | 8.186908 | False | False | False | False
40818/147 | False | B | Null | 3 | 33 | 33 | -0.02119717 | -10.64949 | 0.2756741 | 2.73886 | 7.764849 | False | False | False | False
40818/162 | False | A | Native | 6 | 11 | 11 | 0.7349229 | -9.387497 | -0.05333385 | -0.3220923 | 10.34271 | False | False | False | False
40818/162 | False | A | Null | 6 | 11 | 11 | 1.010551 | -9.747086 | -0.04084981 | -0.1980217 | 10.82541 | False | False | False | False
40818/162 | False | B | Native | 6 | 11 | 11 | 0.1384841 | -9.645688 | -0.06745086 | -0.3607275 | 10.11005 | False | False | False | False
40818/162 | False | B | Null | 6 | 11 | 11 | 0.8810056 | -10.15943 | -0.0509561 | -0.08646734 | 11.03668 | False | False | False | False
135499/113 | True | A | Native | 22 | 12 | 12 | -0.5081595 | -1.028722 | 0.5141731 | 0.4315086 | 0.5163709 | True | False | False | False
135499/113 | True | A | Null | 22 | 12 | 12 | -0.575753 | -1.051901 | 0.5240877 | -0.1834031 | 0.9164152 | True | False | False | False
135499/113 | True | B | Native | 22 | 13 | 13 | -0.2319531 | -0.5182752 | 0.5410644 | 0.7901349 | 0.03229894 | True | False | True | False
135499/113 | True | B | Null | 22 | 20 | 20 | 0.5010896 | -0.272752 | 0.5510023 | 1.020621 | 0 | True | False | True | False
135499/114 | True | A | Native | 30 | 25 | 25 | 1.95729 | -1.262135 | 0.447205 | 1.48432 | 2.145538 | False | False | True | False
135499/114 | True | A | Null | 30 | 25 | 25 | 1.641199 | -1.327413 | 0.4482661 | 0.9200752 | 2.328613 | False | False | True | False
135499/114 | True | B | Native | 30 | 25 | 25 | 0.6383598 | -1.720264 | 0.4196057 | 0.451799 | 2.165593 | False | False | True | False
135499/114 | True | B | Null | 30 | 25 | 25 | 0.6757386 | -1.712918 | 0.4165479 | 0.4595429 | 2.26476 | False | False | True | False
135499/199 | False | A | Native | 33 | 1 | 1 | 1.156003 | -2.20719 | 0.1478845 | 0.1301619 | 3.389372 | False | False | False | False
135499/199 | False | A | Null | 33 | 1 | 1 | 0.2281164 | -2.213036 | 0.1504788 | 0.2018572 | 2.467019 | False | False | False | False
135499/199 | False | B | Native | 33 | 1 | 1 | 0.2551224 | -2.125146 | 0.1282659 | 0.05532932 | 2.063614 | False | False | False | False
135499/199 | False | B | Null | 33 | 1 | 1 | -0.8353215 | -2.403188 | 0.1403462 | 0.6816029 | 0.8335857 | False | False | False | False
38709/86 | False | A | Native | 1 | none | zero | -24.86353 | -24.86353 | 0.07241062 | -0.5951088 | 0 | True | False | False | False
38709/86 | False | A | Null | 1 | none | zero | -25.03734 | -25.03734 | 0.07088862 | -0.5472971 | 0 | True | False | False | False
38709/86 | False | B | Native | 1 | none | zero | -26.02565 | -26.02565 | 0.06252385 | -1.624939 | 0 | False | False | False | False
38709/86 | False | B | Null | 1 | none | zero | -25.81147 | -25.81147 | 0.0639681 | -1.545726 | 0 | False | False | False | False
38709/167 | False | A | Native | 6 | 43 | 43 | -30.76118 | -33.75391 | -0.212034 | -2.257191 | 3.918642 | False | False | False | False
38709/167 | False | A | Null | 6 | 43 | 43 | -30.69014 | -33.00416 | -0.2078417 | -2.238109 | 3.268777 | False | False | False | False
38709/167 | False | B | Native | 6 | none | zero | -38.70615 | -38.70615 | -0.2557032 | -2.593097 | 0 | False | False | False | False
38709/167 | False | B | Null | 6 | none | zero | -38.65217 | -38.65217 | -0.2529326 | -2.518132 | 0 | False | False | False | False
38709/210 | True | A | Native | 10 | 44 | 44 | -0.225454 | -1.432682 | 1.83398 | 2.192028 | 1.417955 | True | False | False | False
38709/210 | True | A | Null | 10 | 43 | 43 | -0.5050829 | -1.279071 | 1.829177 | 2.17964 | 1.096689 | True | False | False | False
38709/210 | True | B | Native | 10 | 42 | 42 | -0.6322437 | -0.911752 | 1.69914 | 1.738581 | 0.4844152 | True | False | False | False
38709/210 | True | B | Null | 10 | 42 | 42 | -0.8913012 | -1.005798 | 1.694685 | 1.725609 | 0.2537453 | True | False | False | False

## Margin accounting

Null minus Native. Compare the target with the original best rival. Average exact ties. Subtract the reopening cost to recover the actual margin change. Fixed direct and fixed smooth are target-minus-rival changes. The remaining columns measure changes at the target or control peak.

Disk | Nearby | Pair | Direct | Lift | Peak | Gap | Target | Fixed direct | Fixed smooth | Reopening cost
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | A | -0.000775692 | -0.148665 | -0.08681064 | 0.3305266 | -0.4337026 | 0.001009648 | 0.3468032 | 0.01728627
40818/147 | False | B | -0.001134532 | 0.1381243 | -0.4220587 | 0.1148362 | -0.4273661 | 0.0001842306 | 0.114652 | 0
40818/162 | False | A | 0.01248403 | 0.1240706 | 0.4826933 | -0.3595887 | 0.275628 | -0.007296117 | -0.3522926 | 0
40818/162 | False | B | 0.01649476 | 0.2742601 | 0.9266321 | -0.5137462 | 0.7425215 | -0.00767325 | -0.5060729 | 0
135499/113 | True | A | 0.009914566 | -0.6149117 | 0.4000443 | -0.02317947 | -0.06759341 | 0.009024406 | -0.03220388 | 0
135499/113 | True | B | 0.009937886 | 0.2304862 | -0.03229894 | 0.2455232 | 0.7330427 | 0.01262725 | 0.2758971 | 0.04300115
135499/114 | True | A | 0.0010611 | -0.5642446 | 0.1830759 | -0.06527846 | -0.3160906 | 0.003262183 | -0.06854064 | 0
135499/114 | True | B | -0.003057804 | 0.007743839 | 0.0991673 | 0.00734616 | 0.0373788 | 0.0006768528 | 0.006669308 | 0
135499/199 | False | A | 0.002594294 | 0.07169529 | -0.922353 | -0.00584646 | -0.9278866 | -0.009987411 | 0.004140951 | 0
135499/199 | False | B | 0.01208032 | 0.6262736 | -1.230028 | -0.2780419 | -1.090444 | 0.009146635 | -0.2871885 | 0
38709/86 | False | A | -0.001521996 | 0.04781169 | 0 | -0.1738096 | -0.1738096 | -0.001521996 | -0.1722876 | 0
38709/86 | False | B | 0.001444246 | 0.07921259 | 0 | 0.2141767 | 0.2141767 | 0.001444246 | 0.2127325 | 0
38709/167 | False | A | 0.004192239 | 0.01908189 | -0.6498642 | 0.7497519 | 0.07104444 | 0.02470462 | 0.7250472 | 0
38709/167 | False | B | 0.002770601 | 0.07496469 | 0 | 0.05398322 | 0.05398322 | 0.002770601 | 0.05121262 | 0
38709/210 | True | A | -0.004803565 | -0.01238739 | -0.321266 | 0.1536108 | -0.2796289 | 0.01039563 | 0.1586488 | 0.0154336
38709/210 | True | B | -0.004454723 | -0.01297213 | -0.2306698 | -0.09404637 | -0.2590575 | -0.0005536725 | -0.0934927 | 0

## Location and transfer

Counts for each subset. Each pair is one comparison. Repeat needs both pairs. New repeat means both clear where Native lacked repeated nearest wins. Changes use the D-429 tolerances.

Group | Omit | Mode | Direct win | Nearest | Regional | Clear | Repeat clear | Nearest lost | New repeat | Regional lost | Direct down | Lift down | Control up | Gap up
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | none | Native | 5/16 | 0/16 | 3/16 | 0/16 | 0/8 | N/A | N/A | N/A | N/A | N/A | N/A | N/A
All | none | Null | 5/16 | 0/16 | 3/16 | 0/16 | 0/8 | 0/16 | 0/8 | 0/16 | 6/16 | 5/16 | 5/16 | 8/16
All | 135499 | Native | 3/10 | 0/10 | 0/10 | 0/10 | 0/5 | N/A | N/A | N/A | N/A | N/A | N/A | N/A
All | 135499 | Null | 3/10 | 0/10 | 0/10 | 0/10 | 0/5 | 0/10 | 0/5 | 0/10 | 5/10 | 3/10 | 2/10 | 6/10
All | 38709 | Native | 2/10 | 0/10 | 3/10 | 0/10 | 0/5 | N/A | N/A | N/A | N/A | N/A | N/A | N/A
All | 38709 | Null | 2/10 | 0/10 | 3/10 | 0/10 | 0/5 | 0/10 | 0/5 | 0/10 | 3/10 | 3/10 | 5/10 | 4/10
All | 40818 | Native | 5/12 | 0/12 | 3/12 | 0/12 | 0/6 | N/A | N/A | N/A | N/A | N/A | N/A | N/A
All | 40818 | Null | 5/12 | 0/12 | 3/12 | 0/12 | 0/6 | 0/12 | 0/6 | 0/12 | 4/12 | 4/12 | 3/12 | 6/12
Nearby | none | Native | 4/6 | 0/6 | 3/6 | 0/6 | 0/3 | N/A | N/A | N/A | N/A | N/A | N/A | N/A
Nearby | none | Null | 4/6 | 0/6 | 3/6 | 0/6 | 0/3 | 0/6 | 0/3 | 0/6 | 3/6 | 4/6 | 3/6 | 3/6
Nearby | 135499 | Native | 2/2 | 0/2 | 0/2 | 0/2 | 0/1 | N/A | N/A | N/A | N/A | N/A | N/A | N/A
Nearby | 135499 | Null | 2/2 | 0/2 | 0/2 | 0/2 | 0/1 | 0/2 | 0/1 | 0/2 | 2/2 | 2/2 | 0/2 | 1/2
Nearby | 38709 | Native | 2/4 | 0/4 | 3/4 | 0/4 | 0/2 | N/A | N/A | N/A | N/A | N/A | N/A | N/A
Nearby | 38709 | Null | 2/4 | 0/4 | 3/4 | 0/4 | 0/2 | 0/4 | 0/2 | 0/4 | 1/4 | 2/4 | 3/4 | 2/4

## Mean changes

Null minus Native. Average pairs within disks, disks within galaxies and galaxies equally. Omit removes the indicated galaxy.

Group | Omit | Direct | Lift | Peak | Gap | Target | Fixed direct | Fixed smooth | Reopening cost
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | none | 0.003931112 | 0.02969106 | -0.07519491 | 0.007901755 | -0.09829241 | 0.002295895 | 0.01029276 | 0.004686898
All | 135499 | 0.003185804 | 0.06478304 | 0.012407 | 0.02180904 | -0.01147254 | 0.001381349 | 0.02387461 | 0.003446918
All | 38709 | 0.006094434 | 0.02822732 | -0.01264236 | -0.06345292 | -0.116331 | 0.0003405567 | -0.05804927 | 0.005744213
All | 40818 | 0.002513097 | -0.003937169 | -0.2253494 | 0.06534915 | -0.1670737 | 0.005165778 | 0.06505293 | 0.004869562
Nearby | none | -8.260334e-05 | -0.1239557 | -0.05673538 | 0.03544255 | -0.08632939 | 0.005659325 | 0.03901677 | 0.009233543
Nearby | 135499 | -0.004629144 | -0.01267976 | -0.2759679 | 0.02978224 | -0.2693432 | 0.004920977 | 0.03257806 | 0.007716801
Nearby | 38709 | 0.004463937 | -0.2352316 | 0.1624971 | 0.04110287 | 0.09668439 | 0.006397673 | 0.04545548 | 0.01075029

## Screen

All requirements must pass to advance.

Requirement | Pass
--- | ---
New nearby repeated nearest above control | False
Keep nearby nearest wins | True
Keep nearby regional wins | True
Protect nearby signed direct target | False
Protect nearby paired lift | False
No increased control maximum anywhere | False
Nearby mean margin improves including omissions | True
Carry forward | False
