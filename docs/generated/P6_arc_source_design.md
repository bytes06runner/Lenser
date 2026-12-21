# D-387 · Source design or exterior pixel precision?

Design moves the blurred source map and its peak scale together. Precision changes the fitted inverse variance of the exterior pixels. Together these allocate the [D-386](P6_arc_anchor_covariance.md) source term.

[Plan](../research/P6_arc_source_design.md) · [Scores](../../results/p6/s3_arc_source_design_v1.json)

8 sites, 3 nearby on 2 development galaxies. Matched control images have no injection. Radius 0.3 arcsec. Repeated simulated measurements. No alarm test or detector selection.

## Nearby sites

Count the largest RMS effect on pairwise score differences. Average signed effects before taking magnitudes. The two orders refer to the innermost switch only. OT fixes the exterior predictor and raw trial pattern.

Scene | Comparison | Design leads | Precision leads | Tied
--- | --- | ---: | ---: | ---:
Injected | Nested | 3/3 | 0/3 | 0/3
Injected | Design first | 3/3 | 0/3 | 0/3
Injected | Precision first | 3/3 | 0/3 | 0/3
Injected | AA | 3/3 | 0/3 | 0/3
Injected | AB | 3/3 | 0/3 | 0/3
Injected | BA | 3/3 | 0/3 | 0/3
Injected | BB | 3/3 | 0/3 | 0/3
Control | Nested | 3/3 | 0/3 | 0/3
Control | Design first | 3/3 | 0/3 | 0/3
Control | Precision first | 3/3 | 0/3 | 0/3
Control | AA | 3/3 | 0/3 | 0/3
Control | AB | 3/3 | 0/3 | 0/3
Control | BA | 3/3 | 0/3 | 0/3
Control | BB | 3/3 | 0/3 | 0/3

## All sites and moving extrema

RMS over trial pairs and over the injected signal term alone. Magnitudes do not add. Last columns give signed changes in best inside minus best outside for injections or maximum for controls. Undefined regions are N/A.

Site | Nearby | Scene | Design | Precision | Signal Design | Signal Precision | Extremum Design | Extremum Precision
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | Control | 1.320568 | 0.003489162 | 0 | 0 | 0.0226644 | -0.003346988
40818/162 | False | Control | 0.782915 | 0.001601599 | 0 | 0 | -0.9715978 | 0.001170353
40818/147 | False | Injected | 1.334022 | 0.006665496 | 0.01381977 | 0.0001041352 | 1.299525 | 0.002742986
40818/162 | False | Injected | 0.8771281 | 0.001596831 | 0.003537686 | 1.923377e-05 | N/A | N/A
135499/113 | True | Control | 0.4237892 | 0.0002460393 | 0 | 0 | 0.7125313 | -0.0005570009
135499/114 | True | Control | 0.4304716 | 0.0001715273 | 0 | 0 | -0.1248856 | 0.0001855143
135499/199 | False | Control | 0.4088311 | 0.0003918422 | 0 | 0 | 0.1579106 | 0.0002270794
135499/113 | True | Injected | 0.4452062 | 0.0001588044 | 0.01929162 | 1.829943e-05 | -0.09852806 | 0.0001063753
135499/114 | True | Injected | 0.5126542 | 0.0002656937 | 0.01889743 | 2.026343e-05 | -0.4849002 | 3.885579e-05
135499/199 | False | Injected | 0.3532188 | 0.0004034916 | 0.004984249 | 1.99831e-05 | N/A | N/A
38709/86 | False | Control | 0.779111 | 0.001761746 | 0 | 0 | 0.8104231 | -0.001465128
38709/167 | False | Control | 1.582789 | 0.00745073 | 0 | 0 | -1.595583 | -0.01424375
38709/210 | True | Control | 1.787583 | 0.0007560793 | 0 | 0 | 1.811654 | -0.0001844207
38709/86 | False | Injected | 0.5484773 | 0.002003387 | 0.01960975 | 3.754805e-05 | N/A | N/A
38709/167 | False | Injected | 3.316248 | 0.008545936 | 0.09085634 | 7.737877e-05 | N/A | N/A
38709/210 | True | Injected | 1.555375 | 0.001083202 | 0.6204925 | 0.0002914588 | -0.3730626 | 0.0007683334

## Sensitivity to switch order

Site | Scene | Design first · Design | Design first · Precision | Precision first · Design | Precision first · Precision
--- | --- | ---: | ---: | ---: | ---:
40818/147 | Control | 1.322273 | 0.004549465 | 1.318865 | 0.003767979
40818/162 | Control | 0.7828446 | 0.00186317 | 0.7829855 | 0.001348262
40818/147 | Injected | 1.333854 | 0.005908458 | 1.33419 | 0.007437302
40818/162 | Injected | 0.8770173 | 0.001887418 | 0.8772389 | 0.00131221
135499/113 | Control | 0.4237684 | 0.0001779111 | 0.42381 | 0.0003276734
135499/114 | Control | 0.430457 | 0.0003532347 | 0.4304864 | 0.0002916298
135499/199 | Control | 0.408711 | 0.0003576867 | 0.4089512 | 0.0005091749
135499/113 | Injected | 0.4452869 | 0.0002144433 | 0.4451255 | 0.0003094519
135499/114 | Injected | 0.5126535 | 0.0003801992 | 0.512655 | 0.0002109132
135499/199 | Injected | 0.3530808 | 0.0003393375 | 0.3533568 | 0.0005572423
38709/86 | Control | 0.7802829 | 0.00264437 | 0.7779394 | 0.001571937
38709/167 | Control | 1.583168 | 0.007571816 | 1.582412 | 0.00807463
38709/210 | Control | 1.787545 | 0.0004828859 | 1.787621 | 0.00117854
38709/86 | Injected | 0.5489977 | 0.002535511 | 0.5479575 | 0.001667537
38709/167 | Injected | 3.316023 | 0.009481511 | 3.316475 | 0.00844745
38709/210 | Injected | 1.5554 | 0.000669169 | 1.555352 | 0.002319521

## Fixed winner contrasts

Only distinct original winners. Positive favors B’s winner over A’s. Columns include the total signed effects and their smooth and injected terms.

Site | Scene | A | B | Design | Precision | Smooth Design | Smooth Precision | Signal Design | Signal Precision
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | Control | 8 | 1 | 0.3066602 | -0.0006055838 | 0.2657693 | -0.0004536333 | 0 | 0
40818/162 | Control | 17 | 10 | 0.5610394 | 0.0001283374 | 0.6830618 | 4.4219e-05 | 0 | 0
40818/147 | Injected | 30 | 40 | -0.5361942 | -0.0002756148 | -0.5924469 | -0.0007969432 | 0.009338573 | 6.960464e-05
40818/162 | Injected | 17 | 10 | 0.592631 | 0.0001073498 | 0.719638 | 1.958226e-05 | -0.00398131 | 1.620168e-06
135499/114 | Control | 14 | 21 | 0.07339896 | -7.487956e-05 | -0.00852617 | 0.0001080499 | 0 | 0
135499/199 | Control | 1 | 5 | 0.5723695 | 7.006011e-05 | 0.6437754 | 9.078096e-06 | 0 | 0
135499/113 | Injected | 14 | 13 | 0.583453 | -0.0001284578 | 0.5779375 | -4.045078e-05 | 0.002999138 | 1.604363e-07
135499/114 | Injected | 14 | 20 | 0.5193457 | -3.98228e-05 | 0.431495 | 3.267116e-05 | 0.02306647 | -3.806263e-06
38709/167 | Control | 43 | 44 | 1.42937 | -0.001846682 | 1.307438 | -0.001837477 | 0 | 0
38709/210 | Control | 21 | 38 | 3.577044 | 0.0002231514 | 2.297004 | -0.0003356237 | 0 | 0
38709/167 | Injected | 43 | 44 | 3.831992 | -0.002839989 | 3.901526 | -0.002847034 | -0.01163229 | 4.362129e-06
38709/210 | Injected | 21 | 44 | 2.712884 | -0.001594356 | 2.971393 | -0.003050254 | 0.3602165 | 0.000415769

## Full-grid winners from each original fit

Keep O,T,M,L fixed at the starting fit. Each column exchanges only the named inputs inside source uncertainty with the opposite exposure. Ties list all grid indices.

Site | Scene | Start | Original | Design | Precision | Both
--- | --- | --- | ---: | ---: | ---: | ---:
40818/147 | Control | A | 8 | 33 | 8 | 33
40818/147 | Control | B | 1 | 40 | 1 | 40
40818/162 | Control | A | 17 | 16 | 17 | 16
40818/162 | Control | B | 10 | 17 | 10 | 17
40818/147 | Injected | A | 30 | 44 | 30 | 44
40818/147 | Injected | B | 40 | 40 | 40 | 40
40818/162 | Injected | A | 17 | 16 | 17 | 16
40818/162 | Injected | B | 10 | 17 | 10 | 17
135499/113 | Control | A | 6 | 6 | 6 | 6
135499/113 | Control | B | 6 | 6 | 6 | 6
135499/114 | Control | A | 14 | 14 | 14 | 14
135499/114 | Control | B | 21 | 15 | 21 | 15
135499/199 | Control | A | 1 | 5 | 1 | 5
135499/199 | Control | B | 5 | 1 | 5 | 1
135499/113 | Injected | A | 14 | 6 | 14 | 6
135499/113 | Injected | B | 13 | 15 | 13 | 15
135499/114 | Injected | A | 14 | 20 | 14 | 20
135499/114 | Injected | B | 20 | 14 | 20 | 14
135499/199 | Injected | A | 1 | 5 | 1 | 5
135499/199 | Injected | B | 1 | 1 | 1 | 1
38709/86 | Control | A | 5 | 1 | 5 | 1
38709/86 | Control | B | 5 | 5 | 5 | 5
38709/167 | Control | A | 43 | 44 | 43 | 44
38709/167 | Control | B | 44 | 44 | 44 | 44
38709/210 | Control | A | 21 | 44 | 21 | 44
38709/210 | Control | B | 38 | 21 | 38 | 21
38709/86 | Injected | A | 5 | 5 | 5 | 5
38709/86 | Injected | B | 5 | 5 | 5 | 5
38709/167 | Injected | A | 43 | 44 | 43 | 44
38709/167 | Injected | B | 44 | 43 | 44 | 43
38709/210 | Injected | A | 21 | 6 | 21 | 6
38709/210 | Injected | B | 44 | 44 | 44 | 44

Maximum count-coordinate covariance discrepancy 1.997687e-07. Maximum total condition number 278314.3. All signed score terms and mixed contexts are retained in the archive.
