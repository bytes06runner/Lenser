# D-388 · Ray mapping or brightness scale?

Geometry changes both ray designs together, including fitted translations on the finite source lattice. Peak changes the exterior normalization at fixed geometry. Average within each design switch of [D-387](P6_arc_source_design.md).

[Plan](../research/P6_arc_source_design.md) · [Scores](../../results/p6/s3_arc_source_design_v1.json)

8 sites, 3 nearby on 2 development galaxies. Matched control images have no injection. Radius 0.3 arcsec. Repeated simulated measurements. No alarm test or detector selection.

## Nearby sites

Count the largest RMS effect on pairwise score differences. Average signed effects before taking magnitudes. The two orders refer to the innermost switch only. OT fixes the exterior predictor and raw trial pattern.

Scene | Comparison | Geometry leads | Peak leads | Tied
--- | --- | ---: | ---: | ---:
Injected | Nested | 3/3 | 0/3 | 0/3
Injected | Geometry first | 3/3 | 0/3 | 0/3
Injected | Peak first | 3/3 | 0/3 | 0/3
Injected | AA | 3/3 | 0/3 | 0/3
Injected | AB | 3/3 | 0/3 | 0/3
Injected | BA | 3/3 | 0/3 | 0/3
Injected | BB | 3/3 | 0/3 | 0/3
Control | Nested | 3/3 | 0/3 | 0/3
Control | Geometry first | 3/3 | 0/3 | 0/3
Control | Peak first | 3/3 | 0/3 | 0/3
Control | AA | 3/3 | 0/3 | 0/3
Control | AB | 3/3 | 0/3 | 0/3
Control | BA | 3/3 | 0/3 | 0/3
Control | BB | 3/3 | 0/3 | 0/3

## All sites and moving extrema

RMS over trial pairs and over the injected signal term alone. Magnitudes do not add. Last columns give signed changes in best inside minus best outside for injections or maximum for controls. Undefined regions are N/A.

Site | Nearby | Scene | Geometry | Peak | Signal Geometry | Signal Peak | Extremum Geometry | Extremum Peak
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | Control | 1.319962 | 0.004864791 | 0 | 0 | 0.0252245 | -0.002560098
40818/162 | False | Control | 0.781267 | 0.002919267 | 0 | 0 | -0.9664876 | -0.005110247
40818/147 | False | Injected | 1.332765 | 0.004472202 | 0.01375379 | 7.215565e-05 | 1.299689 | -0.0001646649
40818/162 | False | Injected | 0.8753146 | 0.002938634 | 0.003566699 | 3.822219e-05 | N/A | N/A
135499/113 | True | Control | 0.4227696 | 0.001679337 | 0 | 0 | 0.7134238 | -0.0008924768
135499/114 | True | Control | 0.4305148 | 0.0009881384 | 0 | 0 | -0.1268978 | 0.002012196
135499/199 | False | Control | 0.4104535 | 0.002746095 | 0 | 0 | 0.1557132 | 0.002197357
135499/113 | True | Injected | 0.4443845 | 0.001842536 | 0.01935436 | 0.0006120259 | -0.09942126 | 0.0008932036
135499/114 | True | Injected | 0.5120147 | 0.001150864 | 0.01887624 | 0.0001415372 | -0.4854322 | 0.0005320184
135499/199 | False | Injected | 0.3550572 | 0.002979079 | 0.004897286 | 0.0001359331 | N/A | N/A
38709/86 | False | Control | 0.7788269 | 0.0004194482 | 0 | 0 | 0.8086486 | 0.001774553
38709/167 | False | Control | 1.498907 | 0.1111329 | 0 | 0 | -1.674899 | 0.07931543
38709/210 | True | Control | 1.787832 | 0.008302321 | 0 | 0 | 1.810549 | 0.001105339
38709/86 | False | Injected | 0.5481872 | 0.0004370086 | 0.01963028 | 2.985326e-05 | N/A | N/A
38709/167 | False | Injected | 3.243515 | 0.10888 | 0.08950929 | 0.001685558 | N/A | N/A
38709/210 | True | Injected | 1.5531 | 0.005627015 | 0.6226508 | 0.004958043 | -0.3757541 | 0.002691524

## Sensitivity to switch order

Site | Scene | Geometry first · Geometry | Geometry first · Peak | Peak first · Geometry | Peak first · Peak
--- | --- | ---: | ---: | ---: | ---:
40818/147 | Control | 1.320252 | 0.005298685 | 1.319673 | 0.004478664
40818/162 | Control | 0.7816537 | 0.002898595 | 0.7808804 | 0.003012922
40818/147 | Injected | 1.332801 | 0.004342614 | 1.33273 | 0.004606971
40818/162 | Injected | 0.8756048 | 0.002965164 | 0.8750246 | 0.002966856
135499/113 | Control | 0.422504 | 0.002369598 | 0.4230381 | 0.001598478
135499/114 | Control | 0.4304207 | 0.0009198018 | 0.4306091 | 0.00114193
135499/199 | Control | 0.4103348 | 0.003063197 | 0.4105751 | 0.002857518
135499/113 | Injected | 0.4437288 | 0.003017482 | 0.4450438 | 0.001327128
135499/114 | Injected | 0.5120333 | 0.001072671 | 0.5119966 | 0.0013671
135499/199 | Injected | 0.3547629 | 0.003165326 | 0.3553539 | 0.00309012
38709/86 | Control | 0.7788216 | 0.0004631218 | 0.7788322 | 0.0003901837
38709/167 | Control | 1.494978 | 0.1133468 | 1.502851 | 0.1092212
38709/210 | Control | 1.7892 | 0.008401673 | 1.786467 | 0.008899326
38709/86 | Injected | 0.5481835 | 0.0004964228 | 0.5481908 | 0.0003946963
38709/167 | Injected | 3.23848 | 0.1118903 | 3.248556 | 0.1061891
38709/210 | Injected | 1.5552 | 0.004994149 | 1.551007 | 0.008423686

## Fixed winner contrasts

Only distinct original winners. Positive favors B’s winner over A’s. Columns include the total signed effects and their smooth and injected terms.

Site | Scene | A | B | Geometry | Peak | Smooth Geometry | Smooth Peak | Signal Geometry | Signal Peak
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | Control | 8 | 1 | 0.3070464 | -0.0003862867 | 0.2663564 | -0.0005871626 | 0 | 0
40818/162 | Control | 17 | 10 | 0.5609658 | 7.358362e-05 | 0.6830093 | 5.253649e-05 | 0 | 0
40818/147 | Injected | 30 | 40 | -0.5346403 | -0.001553861 | -0.5909253 | -0.001521676 | 0.009290553 | 4.801919e-05
40818/162 | Injected | 17 | 10 | 0.5925675 | 6.345095e-05 | 0.7195857 | 5.230867e-05 | -0.00400017 | 1.88606e-05
135499/114 | Control | 14 | 21 | 0.07306947 | 0.0003294878 | -0.008737377 | 0.0002112067 | 0 | 0
135499/199 | Control | 1 | 5 | 0.573519 | -0.001149495 | 0.644143 | -0.0003676013 | 0 | 0
135499/113 | Injected | 14 | 13 | 0.5834265 | 2.64977e-05 | 0.5778302 | 0.0001072418 | 0.00334786 | -0.0003487219
135499/114 | Injected | 14 | 20 | 0.5195128 | -0.0001671224 | 0.4317465 | -0.0002514572 | 0.02304935 | 1.711957e-05
38709/167 | Control | 43 | 44 | 1.406174 | 0.02319611 | 1.284334 | 0.02310373 | 0 | 0
38709/210 | Control | 21 | 38 | 3.57476 | 0.002283957 | 2.298313 | -0.001308973 | 0 | 0
38709/167 | Injected | 43 | 44 | 3.808852 | 0.02314015 | 3.878841 | 0.02268503 | -0.01188848 | 0.0002561901
38709/210 | Injected | 21 | 44 | 2.711537 | 0.001346616 | 2.976412 | -0.005019255 | 0.3565694 | 0.0036471

## Full-grid winners from each original fit

Keep O,T,M,L fixed at the starting fit. Each column exchanges only the named inputs inside source uncertainty with the opposite exposure. Ties list all grid indices.

Site | Scene | Start | Original | Geometry | Peak | Both
--- | --- | --- | ---: | ---: | ---: | ---:
40818/147 | Control | A | 8 | 33 | 8 | 33
40818/147 | Control | B | 1 | 40 | 1 | 40
40818/162 | Control | A | 17 | 16 | 17 | 16
40818/162 | Control | B | 10 | 17 | 10 | 17
40818/147 | Injected | A | 30 | 44 | 30 | 44
40818/147 | Injected | B | 40 | 40 | 40 | 40
40818/162 | Injected | A | 17 | 16 | 17 | 16
40818/162 | Injected | B | 10 | 17 | 10 | 17
135499/113 | Control | A | 6 | 6 | 13 | 6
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

## Exterior normalization

Peak in counts. Ratio of effective prior precisions B over A in count units.

Site | Scene | Peak A | Peak B | Prior ratio
--- | --- | ---: | ---: | ---:
40818/147 | Control | 16410.64 | 16430.75 | 0.9975537
40818/162 | Control | 17317.84 | 17370.83 | 0.9939087
40818/147 | Injected | 16410.03 | 16430.14 | 0.9975536
40818/162 | Injected | 17321.76 | 17374.75 | 0.9939091
135499/113 | Control | 11566.5 | 11403.4 | 1.028809
135499/114 | Control | 11256.73 | 11229.51 | 1.004855
135499/199 | Control | 8049.868 | 8001.821 | 1.012045
135499/113 | Injected | 11567.44 | 11404.33 | 1.028808
135499/114 | Injected | 11259.26 | 11226.74 | 1.005802
135499/199 | Injected | 8048.352 | 7999.609 | 1.012223
38709/86 | Control | 59046.39 | 59073.15 | 0.9990945
38709/167 | Control | 22328.12 | 22080.73 | 1.022533
38709/210 | Control | 71801.26 | 72398.51 | 0.9835691
38709/86 | Injected | 59025.91 | 59052.65 | 0.9990946
38709/167 | Injected | 22265.91 | 22018.8 | 1.022571
38709/210 | Injected | 71816.5 | 72413.81 | 0.9835709

Maximum count-coordinate covariance discrepancy 1.997687e-07. Maximum total condition number 278314.3. All signed score terms and mixed contexts are retained in the archive.
