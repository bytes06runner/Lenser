# D-406 · What repeats with new noise in the hidden pixels?

[Protocol](../research/P6_arc_shared_repeat.md) · [Conditional laws](../../results/p6/s3_arc_shared_repeat_v1.json) · [D-404 maps](P6_arc_shared_transfer.md)

Each endpoint uses 8192 projected noise draws per scene. The exterior fits and previously selected grids stay fixed. NN and CC denote the D-404 positive residuals. These are conditional probabilities under the simulator. No detection threshold is applied.


## Injected nearest trials

Equal weight per disk. Below half counts exact upper bounds strictly below one half. A positive score must lead uniquely. Draws do not increase the number of galaxies.

Group | Cell | Disks | Bound below half | Mean upper bound | Mean simulated win fraction
--- | --- | --- | --- | --- | ---
All | NN | 8 | 8/8 | 0.001703932 | 0.0001220703
All | CC | 8 | 8/8 | 0.002436806 | 7.629395e-05
Nearby | NN | 3 | 3/3 | 0.004030234 | 0.0003255208
Nearby | CC | 3 | 3/3 | 0.004535115 | 0.0002034505

## Conditional full-grid check

Controls target the observed positive peak, injections the nearest trial. A control without a positive peak has no chosen target. Any positive includes all trials. The bound is the minimum of positivity and all pairwise probabilities. SE is the plug-in Monte Carlo standard error. Zero hits do not imply zero probability.

Site | Nearby | Scene | Cell | Observed peak | Mean peak | Any positive | Target | P positive | Upper bound | Wins | Fraction | SE
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | control | NN | 1 | 1 | 0.9940186 | 1 | 0.9763224 | 0.8774755 | 6906 | 0.8430176 | 0.004019285
40818/147 | False | control | CC | 13 | 13 | 1 | 13 | 1 | 0.6234286 | 3724 | 0.4545898 | 0.005501442
40818/147 | False | injected | NN | 40 | 40 | 1 | 3 | 2.175568e-08 | 9.401023e-65 | 0 | 0 | 0
40818/147 | False | injected | CC | 33 | 40 | 1 | 3 | 0.08919704 | 1.347994e-90 | 0 | 0 | 0
40818/162 | False | control | NN | 17 | 11 | 1 | 17 | 1 | 0.09115967 | 569 | 0.06945801 | 0.002808886
40818/162 | False | control | CC | 18 | 11 | 1 | 18 | 1 | 0.1761762 | 1421 | 0.1734619 | 0.004183488
40818/162 | False | injected | NN | 11 | 11 | 1 | 6 | 0.9056056 | 3.184923e-59 | 0 | 0 | 0
40818/162 | False | injected | CC | 18 | 11 | 1 | 6 | 0.9208618 | 1.736882e-97 | 0 | 0 | 0
135499/113 | True | control | NN | 6 | 6 | 0.994873 | 6 | 0.9881024 | 0.9755519 | 7789 | 0.9508057 | 0.002389508
135499/113 | True | control | CC | 6 | 6 | 0.9775391 | 6 | 0.9560917 | 0.9488823 | 7105 | 0.8673096 | 0.003748106
135499/113 | True | injected | NN | 13 | 39 | 0.9610596 | 22 | 0.01791583 | 0.006033801 | 0 | 0 | 0
135499/113 | True | injected | CC | 13 | 44 | 0.9359131 | 22 | 0.0289153 | 0.009303706 | 0 | 0 | 0
135499/114 | True | control | NN | 15 | 14 | 1 | 15 | 1 | 0.2638646 | 2012 | 0.2456055 | 0.004755797
135499/114 | True | control | CC | 21 | 15 | 1 | 21 | 1 | 0.4925847 | 2731 | 0.333374 | 0.005208492
135499/114 | True | injected | NN | 14 | 14 | 1 | 30 | 0.9998542 | 7.986525e-07 | 0 | 0 | 0
135499/114 | True | injected | CC | 14 | 14 | 1 | 30 | 0.9998392 | 0.0001638206 | 0 | 0 | 0
135499/199 | False | control | NN | 5 | 5 | 1 | 5 | 0.9999978 | 0.7483007 | 4544 | 0.5546875 | 0.005491129
135499/199 | False | control | CC | 5 | 12 | 1 | 5 | 0.9998431 | 0.4086015 | 2090 | 0.255127 | 0.00481642
135499/199 | False | injected | NN | 5 | 5 | 1 | 33 | 0.9854708 | 0.001540751 | 0 | 0 | 0
135499/199 | False | injected | CC | 5 | 12 | 1 | 33 | 0.9776888 | 0.005889106 | 0 | 0 | 0
38709/86 | False | control | NN | none | none | 0 | N/A | N/A | N/A | N/A | N/A | N/A
38709/86 | False | control | CC | none | none | 0 | N/A | N/A | N/A | N/A | N/A | N/A
38709/86 | False | injected | NN | none | none | 0 | 1 | 5.862189e-310 | 5.862189e-310 | 0 | 0 | 0
38709/86 | False | injected | CC | none | none | 0 | 1 | 0 | 0 | 0 | 0 | 0
38709/167 | False | control | NN | 44 | 44 | 1 | 44 | 1 | 0.9815845 | 8048 | 0.9824219 | 0.001451912
38709/167 | False | control | CC | 43 | 43 | 1 | 43 | 1 | 0.9982135 | 8172 | 0.9975586 | 0.0005452482
38709/167 | False | injected | NN | 44 | 44 | 1 | 6 | 0 | 0 | 0 | 0 | 0
38709/167 | False | injected | CC | 43 | 43 | 1 | 6 | 0 | 0 | 0 | 0 | 0
38709/210 | True | control | NN | 22 | 37 | 0.8883057 | 22 | 0.09777307 | 0.01385074 | 11 | 0.001342773 | 0.0004045895
38709/210 | True | control | CC | 44 | 43 | 0.9720459 | 44 | 0.9525009 | 0.3562687 | 2088 | 0.2548828 | 0.004814904
38709/210 | True | injected | NN | 22 | 44 | 0.8062744 | 10 | 0.006056102 | 0.006056102 | 8 | 0.0009765625 | 0.0003450984
38709/210 | True | injected | CC | 44 | 44 | 0.9639893 | 10 | 0.006936416 | 0.004137817 | 5 | 0.0006103516 | 0.0002728742

## Which condition gives the tightest bound?

Additional numerical check. The closest competitor in probability can differ from the largest mean score because the gap variance changes. Log probabilities are base ten. A displayed probability of zero above can be numerical underflow. A bound is a ceiling on the target winning, not an estimate of the win rate.

Site | Scene | Cell | Target | Constraint | Log10 upper bound
--- | --- | --- | --- | --- | ---
40818/147 | control | NN | 1 | trial 33 | -0.05676501
40818/147 | control | CC | 13 | trial 6 | -0.2052133
40818/147 | injected | NN | 3 | trial 8 | -64.02682
40818/147 | injected | CC | 3 | trial 16 | -89.87031
40818/162 | control | NN | 17 | trial 11 | -1.040197
40818/162 | control | CC | 18 | trial 11 | -0.7540528
40818/162 | injected | NN | 6 | trial 11 | -58.4969
40818/162 | injected | CC | 6 | trial 11 | -96.76023
135499/113 | control | NN | 6 | trial 39 | -0.0107496
135499/113 | control | CC | 6 | trial 13 | -0.02278764
135499/113 | injected | NN | 22 | trial 25 | -2.219409
135499/113 | injected | CC | 22 | trial 24 | -2.031344
135499/114 | control | NN | 15 | trial 14 | -0.5786189
135499/114 | control | CC | 21 | trial 15 | -0.3075191
135499/114 | injected | NN | 30 | trial 14 | -6.097642
135499/114 | injected | CC | 30 | trial 24 | -3.785631
135499/199 | control | NN | 5 | trial 1 | -0.1259239
135499/199 | control | CC | 5 | trial 12 | -0.3887001
135499/199 | injected | NN | 33 | trial 5 | -2.812267
135499/199 | injected | CC | 33 | trial 12 | -2.229951
38709/86 | injected | NN | 1 | positivity | -309.2319
38709/86 | injected | CC | 1 | positivity | -526.539
38709/167 | control | NN | 44 | trial 43 | -0.008072322
38709/167 | control | CC | 43 | trial 44 | -0.0007765554
38709/167 | injected | NN | 6 | trial 43 | -619.6594
38709/167 | injected | CC | 6 | trial 43 | -656.0489
38709/210 | control | NN | 22 | trial 30 | -1.858527
38709/210 | control | CC | 44 | trial 43 | -0.4482223
38709/210 | injected | NN | 10 | positivity | -2.217807
38709/210 | injected | CC | 10 | trial 44 | -2.383229

## Fixed competitors

Probabilities are for the signed target minus one rival before clipping. Observed and mean indicate which map selected the rival. SD accounts for the same detector noise entering both scores. Small probabilities may underflow.

Site | Scene | Cell | Target | Rival selection | Rival | Mean gap | SD | P ahead
--- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | control | NN | 1 | observed | 6 | 0.2213425 | 0.1287436 | 0.9572156
40818/147 | control | NN | 1 | mean | 6 | 0.2213425 | 0.1287436 | 0.9572156
40818/147 | control | CC | 13 | observed | 1 | 0.1336451 | 0.2950567 | 0.6747067
40818/147 | control | CC | 13 | mean | 6 | 0.06223226 | 0.1978781 | 0.6234286
40818/147 | injected | NN | 3 | observed | 40 | -7.780847 | 0.6496595 | 2.35041e-33
40818/147 | injected | NN | 3 | mean | 40 | -7.780847 | 0.6496595 | 2.35041e-33
40818/147 | injected | CC | 3 | observed | 33 | -9.600246 | 0.6210858 | 3.373473e-54
40818/147 | injected | CC | 3 | mean | 40 | -9.602 | 0.6793508 | 1.170849e-45
40818/162 | control | NN | 17 | observed | 18 | 0.09835642 | 0.09852435 | 0.840932
40818/162 | control | NN | 17 | mean | 11 | -0.3045351 | 0.2283475 | 0.09115967
40818/162 | control | CC | 18 | observed | 11 | -0.2607621 | 0.2803784 | 0.1761762
40818/162 | control | CC | 18 | mean | 11 | -0.2607621 | 0.2803784 | 0.1761762
40818/162 | injected | NN | 6 | observed | 11 | -8.90283 | 0.5500455 | 3.184923e-59
40818/162 | injected | NN | 6 | mean | 11 | -8.90283 | 0.5500455 | 3.184923e-59
40818/162 | injected | CC | 6 | observed | 18 | -11.16458 | 0.621602 | 1.969276e-72
40818/162 | injected | CC | 6 | mean | 11 | -11.55009 | 0.5520907 | 1.736882e-97
135499/113 | control | NN | 6 | observed | 13 | 0.5007548 | 0.226571 | 0.9864525
135499/113 | control | NN | 6 | mean | 13 | 0.5007548 | 0.226571 | 0.9864525
135499/113 | control | CC | 6 | observed | 13 | 0.3934945 | 0.2408002 | 0.9488823
135499/113 | control | CC | 6 | mean | 13 | 0.3934945 | 0.2408002 | 0.9488823
135499/113 | injected | NN | 22 | observed | 13 | -1.118757 | 0.4888832 | 0.01105729
135499/113 | injected | NN | 22 | mean | 39 | -1.24363 | 0.5424058 | 0.01092965
135499/113 | injected | CC | 22 | observed | 13 | -0.871234 | 0.5283622 | 0.04958064
135499/113 | injected | CC | 22 | mean | 44 | -1.097091 | 0.604629 | 0.03480148
135499/114 | control | NN | 15 | observed | 14 | -0.1495471 | 0.2368214 | 0.2638646
135499/114 | control | NN | 15 | mean | 14 | -0.1495471 | 0.2368214 | 0.2638646
135499/114 | control | CC | 21 | observed | 15 | -0.004641725 | 0.2497088 | 0.4925847
135499/114 | control | CC | 21 | mean | 15 | -0.004641725 | 0.2497088 | 0.4925847
135499/114 | injected | NN | 30 | observed | 14 | -3.245025 | 0.6762357 | 7.986525e-07
135499/114 | injected | NN | 30 | mean | 14 | -3.245025 | 0.6762357 | 7.986525e-07
135499/114 | injected | CC | 30 | observed | 14 | -2.273833 | 0.7169843 | 0.0007585698
135499/114 | injected | CC | 30 | mean | 14 | -2.273833 | 0.7169843 | 0.0007585698
135499/199 | control | NN | 5 | observed | 1 | 0.5180008 | 0.7741155 | 0.7483007
135499/199 | control | NN | 5 | mean | 12 | 0.3609115 | 0.3456325 | 0.8518049
135499/199 | control | CC | 5 | observed | 12 | -0.0873382 | 0.3778519 | 0.4086015
135499/199 | control | CC | 5 | mean | 12 | -0.0873382 | 0.3778519 | 0.4086015
135499/199 | injected | NN | 33 | observed | 5 | -1.767113 | 0.5971009 | 0.001540751
135499/199 | injected | NN | 33 | mean | 5 | -1.767113 | 0.5971009 | 0.001540751
135499/199 | injected | CC | 33 | observed | 5 | -1.310448 | 0.6575011 | 0.02312673
135499/199 | injected | CC | 33 | mean | 12 | -1.389878 | 0.551819 | 0.005889106
38709/86 | injected | NN | 1 | observed | 6 | 0.5784147 | 0.0807782 | 1
38709/86 | injected | NN | 1 | mean | 6 | 0.5784147 | 0.0807782 | 1
38709/86 | injected | CC | 1 | observed | 6 | -1.50381 | 0.09085563 | 7.790139e-62
38709/86 | injected | CC | 1 | mean | 6 | -1.50381 | 0.09085563 | 7.790139e-62
38709/167 | control | NN | 44 | observed | 43 | 0.5582679 | 0.2674168 | 0.9815845
38709/167 | control | NN | 44 | mean | 43 | 0.5582679 | 0.2674168 | 0.9815845
38709/167 | control | CC | 43 | observed | 44 | 0.8355753 | 0.2867854 | 0.9982135
38709/167 | control | CC | 43 | mean | 44 | 0.8355753 | 0.2867854 | 0.9982135
38709/167 | injected | NN | 6 | observed | 44 | -30.36303 | 0.5989498 | 0
38709/167 | injected | NN | 6 | mean | 44 | -30.36303 | 0.5989498 | 0
38709/167 | injected | CC | 6 | observed | 43 | -32.706 | 0.595999 | 0
38709/167 | injected | CC | 6 | mean | 43 | -32.706 | 0.595999 | 0
38709/210 | control | NN | 22 | observed | 30 | -0.9333039 | 0.4239423 | 0.01385074
38709/210 | control | NN | 22 | mean | 37 | -1.252278 | 0.6686288 | 0.03054076
38709/210 | control | CC | 44 | observed | 37 | 0.2725366 | 0.3150626 | 0.8064871
38709/210 | control | CC | 44 | mean | 43 | -0.05471661 | 0.1485047 | 0.3562687
38709/210 | injected | NN | 10 | observed | 22 | -0.1766917 | 0.6675325 | 0.3956227
38709/210 | injected | NN | 10 | mean | 44 | -1.651422 | 0.8484795 | 0.02580752
38709/210 | injected | CC | 10 | observed | 44 | -2.23426 | 0.8461142 | 0.004137817
38709/210 | injected | CC | 10 | mean | 44 | -2.23426 | 0.8461142 | 0.004137817
