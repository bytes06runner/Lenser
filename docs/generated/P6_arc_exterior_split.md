# D-381 · Predicting from the exterior

[Protocol](../research/P6_arc_exterior_split.md) · [Archive](../../results/p6/s3_arc_exterior_split_v1.json) · [Earlier measurements](P6_arc_information_path.md)

Same fixed development fits, known smooth light and noise model. SGP supplies simulated source, rays and profile. Held uses the patch alone. Response subtracts the exterior halo prediction. Noise imports exterior noise. Residual does both. Repeats share galaxies. The intermediate cases are simulations.


## Fixed-rival separation on nearby views

Squared noise-normalized distances. Exterior is the separate information outside the patch in the D-380 union. Costs average over switch orders. Negative cost indicates a gain. Interaction is the difference of differences and is already allocated.

View | Bank | Held | Response | Noise | Residual | Exterior | Response cost | Noise cost | Interaction
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
38709/210/A | native | 1.348608 | 1.333059 | 0.4667819 | 0.4693744 | 0.03386022 | 0.006478279 | 0.872755 | 0.01814151
38709/210/A | SGP | 2.420959 | 2.373252 | 0.7308627 | 0.7316408 | 0.03965272 | 0.02346454 | 1.665854 | 0.04848524
38709/210/B | native | 2.497311 | 2.46709 | 0.8166583 | 0.8185569 | 0.03291923 | 0.01416125 | 1.664593 | 0.03211977
38709/210/B | SGP | 2.420959 | 2.430991 | 0.6168121 | 0.6180213 | 0.03965272 | -0.005620408 | 1.808558 | -0.008822276
135499/113/A | native | 0.2609721 | 0.2363569 | 0.09398949 | 0.09190916 | 0.006370326 | 0.01334774 | 0.1557152 | 0.02253484
135499/113/A | SGP | 0.2605438 | 0.2409495 | 0.1062304 | 0.105221 | 0.007410412 | 0.01030185 | 0.145021 | 0.01858487
135499/113/B | native | 0.219072 | 0.261641 | 0.08988205 | 0.08995789 | 0.0173071 | -0.02132244 | 0.1504365 | -0.0424932
135499/113/B | SGP | 0.2605438 | 0.2446257 | 0.1046001 | 0.1035443 | 0.007410412 | 0.00848695 | 0.1485126 | 0.01486229
135499/114/A | native | 0.2085447 | 0.2058031 | 0.0981936 | 0.09844529 | 0.0141653 | 0.00124496 | 0.1088545 | 0.002993309
135499/114/A | SGP | 0.1940885 | 0.1886726 | 0.09029414 | 0.08947713 | 0.006632671 | 0.003116425 | 0.1014949 | 0.004598818
135499/114/B | native | 0.1860174 | 0.1855892 | 0.08589903 | 0.08589575 | 0.01455876 | 0.000215726 | 0.09990592 | 0.0004248785
135499/114/B | SGP | 0.1940885 | 0.1963685 | 0.1015133 | 0.1016926 | 0.006632671 | -0.001229718 | 0.09362555 | -0.002100654

Averages divide each cost by the corresponding held squared distance before averaging.

Bank | Mean response cost share | Mean noise cost share | Noise cost larger | Response boosts separation with held noise
--- | ---: | ---: | ---: | ---:
native | -0.004763461 | 0.609355 | 6/6 | 1/6
SGP | 0.01486756 | 0.5945124 | 6/6 | 2/6

## Injected change against zero on nearby views

Squared noise-normalized distances. Exterior is the separate information outside the patch in the D-380 union. Costs average over switch orders. Negative cost indicates a gain. Interaction is the difference of differences and is already allocated.

View | Bank | Held | Response | Noise | Residual | Exterior | Response cost | Noise cost | Interaction
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
38709/210/A | native | 77.78355 | 44.59573 | 9.520836 | 10.14494 | 15.57612 | 16.28186 | 51.35675 | 33.81192
38709/210/A | SGP | 77.78355 | 44.59573 | 9.520836 | 10.14494 | 15.57612 | 16.28186 | 51.35675 | 33.81192
38709/210/B | native | 77.78355 | 41.39224 | 5.567642 | 5.750251 | 15.57612 | 18.10435 | 53.92895 | 36.57391
38709/210/B | SGP | 77.78355 | 41.39224 | 5.567642 | 5.750251 | 15.57612 | 18.10435 | 53.92895 | 36.57391
135499/113/A | native | 6.473054 | 4.070055 | 0.99437 | 1.053652 | 1.97027 | 1.171859 | 4.247543 | 2.462281
135499/113/A | SGP | 6.473054 | 4.070055 | 0.99437 | 1.053652 | 1.97027 | 1.171859 | 4.247543 | 2.462281
135499/113/B | native | 6.473054 | 4.190754 | 0.8319107 | 0.8594264 | 1.97027 | 1.127392 | 4.486236 | 2.309816
135499/113/B | SGP | 6.473054 | 4.190754 | 0.8319107 | 0.8594264 | 1.97027 | 1.127392 | 4.486236 | 2.309816
135499/114/A | native | 7.050311 | 5.593941 | 1.12973 | 1.171979 | 1.869531 | 0.7070602 | 5.171271 | 1.49862
135499/114/A | SGP | 7.050311 | 5.593941 | 1.12973 | 1.171979 | 1.869531 | 0.7070602 | 5.171271 | 1.49862
135499/114/B | native | 7.050311 | 5.929795 | 1.315163 | 1.341738 | 1.869531 | 0.5469702 | 5.161603 | 1.147091
135499/114/B | SGP | 7.050311 | 5.929795 | 1.315163 | 1.341738 | 1.869531 | 0.5469702 | 5.161603 | 1.147091

Averages divide each cost by the corresponding held squared distance before averaging.

Bank | Mean response cost share | Mean noise cost share | Noise cost larger | Response boosts separation with held noise
--- | ---: | ---: | ---: | ---:
native | 0.1625246 | 0.694736 | 6/6 | 0/6
SGP | 0.1625246 | 0.694736 | 6/6 | 0/6

## Nearby injections and all controls

Unique winners. Radius 0.3 arcsec. Direct uses the selected noise components. Controls have no location target. Maximum scores are uncalibrated.

Bank | Arm | Isolated nearest | Direct nearest | Direct inside | Median control peak | Largest control peak
--- | --- | ---: | ---: | ---: | ---: | ---:
native | held | 3/6 | 2/6 | 6/6 | -1.785049 | 1.940127
native | response | 3/6 | 3/6 | 6/6 | -0.6550336 | 3.01624
native | noise | 4/6 | 0/6 | 6/6 | 0.8781636 | 1.991082
native | residual | 4/6 | 0/6 | 6/6 | 0.933316 | 2.071226
SGP | held | 6/6 | 3/6 | 6/6 | -2.567571 | 2.005132
SGP | response | 6/6 | 3/6 | 6/6 | -1.821265 | 3.394698
SGP | noise | 6/6 | 1/6 | 6/6 | 0.527035 | 1.903082
SGP | residual | 6/6 | 1/6 | 6/6 | 0.7281118 | 1.669575

## Analytic expected ranks on all injected views

Lower values are better. Each arm draws fresh direct noise through its own frozen operator.

View | Bank | Nearby | j | k | held | response | noise | residual
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---:
38709/86/A | native | False | 1 | 7 | 4.396795 | 9.166937 | 24.86561 | 18.38812
38709/86/A | SGP | False | 1 | 2 | 1.205758 | 1.013922 | 15.3057 | 13.23902
38709/86/B | native | False | 1 | 7 | 3.557068 | 2.037709 | 23.81982 | 17.82271
38709/86/B | SGP | False | 1 | 2 | 1.205758 | 1.523236 | 15.84214 | 12.91871
38709/167/A | native | False | 6 | 7 | 6.871028 | 17.76183 | 25.49666 | 26.03425
38709/167/A | SGP | False | 6 | 13 | 3.05965 | 12.39467 | 18.40915 | 19.71478
38709/167/B | native | False | 6 | 7 | 6.812162 | 16.39867 | 24.39919 | 25.42551
38709/167/B | SGP | False | 6 | 13 | 3.05965 | 12.30669 | 17.80987 | 19.29428
38709/210/A | native | True | 10 | 11 | 1.978858 | 1.99023 | 5.192392 | 5.165522
38709/210/A | SGP | True | 10 | 11 | 2.155314 | 2.198018 | 4.908131 | 4.889599
38709/210/B | native | True | 10 | 11 | 2.999862 | 2.521378 | 7.256376 | 7.19545
38709/210/B | SGP | True | 10 | 11 | 2.155314 | 2.231604 | 5.493267 | 5.471665
40818/147/A | native | False | 3 | 9 | 16.38008 | 13.46779 | 22.52208 | 21.57787
40818/147/A | SGP | False | 3 | 8 | 11.09182 | 10.89024 | 16.84572 | 16.98711
40818/147/B | native | False | 3 | 9 | 16.42221 | 14.29268 | 22.51342 | 21.5598
40818/147/B | SGP | False | 3 | 8 | 11.09182 | 11.46261 | 16.90727 | 17.0026
40818/162/A | native | False | 6 | 13 | 15.75114 | 44.99701 | 26.84684 | 30.75089
40818/162/A | SGP | False | 6 | 7 | 7.086422 | 42.79079 | 14.06618 | 14.96164
40818/162/B | native | False | 6 | 1 | 16.73261 | 44.99804 | 26.96023 | 30.20956
40818/162/B | SGP | False | 6 | 7 | 7.086422 | 43.73846 | 14.25792 | 14.83232
135499/113/A | native | True | 22 | 28 | 11.36161 | 11.71637 | 15.58703 | 15.55821
135499/113/A | SGP | True | 22 | 0 | 13.09373 | 13.27304 | 16.75153 | 16.80766
135499/113/B | native | True | 22 | 16 | 11.41522 | 11.28196 | 15.98873 | 15.98176
135499/113/B | SGP | True | 22 | 0 | 13.09373 | 13.23139 | 16.98597 | 17.05314
135499/114/A | native | True | 30 | 24 | 10.55569 | 10.73818 | 16.1833 | 16.2554
135499/114/A | SGP | True | 30 | 31 | 11.17523 | 11.39414 | 15.18666 | 15.21817
135499/114/B | native | True | 30 | 24 | 10.84385 | 10.81504 | 15.84158 | 15.925
135499/114/B | SGP | True | 30 | 31 | 11.17523 | 11.35759 | 14.9381 | 14.96686
135499/199/A | native | False | 33 | 34 | 15.24328 | 23.4005 | 19.35237 | 20.50681
135499/199/A | SGP | False | 33 | 26 | 10.03816 | 17.12665 | 14.07808 | 15.04627
135499/199/B | native | False | 33 | 34 | 16.01039 | 26.01696 | 20.11443 | 21.20343
135499/199/B | SGP | False | 33 | 34 | 10.03816 | 19.1934 | 13.99706 | 14.84798

## Per-view checks

Each cell gives isolated winners / direct winners / direct radius success for injections, or direct peak score for controls. Ties list every index.

View | Bank | Scene | held | response | noise | residual
--- | --- | --- | ---: | ---: | ---: | ---:
38709/86/A | native | control | -2.629661 | 0.2352483 | 0.2018439 | 1.342743
38709/86/A | SGP | control | -11.16688 | -1.898363 | -1.790581 | 0.1567522
38709/86/A | native | injected | 2 / 5 / False | 5 / 5 / False | 5 / 40 / False | 3 / 40 / False
38709/86/A | SGP | injected | 1 / 1 / False | 1 / 1 / False | 2 / 13 / False | 1 / 13 / False
38709/86/B | native | control | -1.80264 | -0.4258944 | 0.1737939 | 0.4031652
38709/86/B | SGP | control | -6.796697 | 0.2278025 | 0.4709945 | 0.7031442
38709/86/B | native | injected | 1 / 2 / False | 6 / 6 / False | 4 / 22 / False | 3 / 22 / False
38709/86/B | SGP | injected | 1 / 2 / False | 6 / 6 / False | 2 / 4 / False | 1 / 28 / False
38709/167/A | native | control | -2.258603 | -2.972757 | 1.991082 | 1.540518
38709/167/A | SGP | control | -12.68981 | -11.96785 | -1.446087 | -2.103696
38709/167/A | native | injected | 6 / 6 / False | 26 / 21 / False | 44 / 37 / False | 39 / 44 / False
38709/167/A | SGP | injected | 6 / 6 / False | 33 / 26 / False | 12 / 38 / False | 12 / 39 / False
38709/167/B | native | control | -1.58816 | -3.058645 | 1.199498 | 1.515838
38709/167/B | SGP | control | -10.46423 | -9.784048 | 0.9903156 | 0.9812692
38709/167/B | native | injected | 6 / 6 / False | 26 / 42 / False | 44 / 5 / False | 39 / 5 / False
38709/167/B | SGP | injected | 6 / 6 / False | 33 / 42 / False | 12 / 1 / False | 12 / 5 / False
38709/210/A | native | control | -19.44525 | -6.163014 | 1.093904 | 1.189772
38709/210/A | SGP | control | -25.10386 | -11.45776 | 0.1943774 | 0.3018619
38709/210/A | native | injected | 10 / 10 / True | 10 / 10 / True | 10 / 18 / True | 10 / 18 / True
38709/210/A | SGP | injected | 10 / 10 / True | 10 / 10 / True | 10 / 10 / True | 10 / 10 / True
38709/210/B | native | control | -23.16463 | -4.038547 | 1.066587 | 0.7797703
38709/210/B | SGP | control | -28.31604 | -6.861629 | 1.903082 | 1.460509
38709/210/B | native | injected | 9 / 9 / True | 10 / 10 / True | 10 / 16 / True | 10 / 16 / True
38709/210/B | SGP | injected | 10 / 10 / True | 10 / 10 / True | 10 / 16 / True | 10 / 16 / True
40818/147/A | native | control | -5.380318 | -2.040186 | 1.415653 | 2.071226
40818/147/A | SGP | control | -2.708695 | -3.715944 | 0.5830756 | 1.073657
40818/147/A | native | injected | 1 / 5 / False | 1 / 5 / False | 20 / 22 / False | 20 / 17 / False
40818/147/A | SGP | injected | 4 / 44 / False | 1 / 44 / False | 6 / 23 / False | 6 / 23 / False
40818/147/B | native | control | -2.070928 | -6.232294 | 0.6945868 | 0.5101762
40818/147/B | SGP | control | -0.8813573 | -2.98589 | -0.1315394 | -0.2286873
40818/147/B | native | injected | 1 / 3 / True | 1 / 3 / True | 20 / 3 / True | 20 / 3 / True
40818/147/B | SGP | injected | 4 / 3 / True | 1 / 3 / True | 6 / 8 / False | 6 / 8 / False
40818/162/A | native | control | 1.666155 | -1.61123 | 0.7763987 | 0.8479017
40818/162/A | SGP | control | -0.06459051 | -5.160102 | -0.9416567 | -0.5444943
40818/162/A | native | injected | 20 / 6 / False | 39 / 44 / False | 25 / 6 / False | 39 / 13 / False
40818/162/A | SGP | injected | 13 / 6 / False | 39 / 25 / False | 39 / 6 / False | 39 / 6 / False
40818/162/B | native | control | -2.944721 | 0.7964546 | 0.2036793 | 0.004918389
40818/162/B | SGP | control | -5.015218 | -0.6032963 | -0.6030764 | -1.005796
40818/162/B | native | injected | 13 / 44 / False | 39 / 39 / False | 25 / 32 / False | 32 / 32 / False
40818/162/B | SGP | injected | 13 / 33 / False | 39 / 44 / False | 20 / 44 / False | 39 / 44 / False
135499/113/A | native | control | 1.940127 | 3.01624 | 0.8393455 | 0.6079613
135499/113/A | SGP | control | 2.005132 | 3.394698 | 0.8537765 | 0.7530794
135499/113/A | native | injected | 22 / 28 / True | 28 / 28 / True | 22 / 8 / True | 22 / 15 / True
135499/113/A | SGP | injected | 22 / 28 / True | 22 / 28 / True | 22 / 8 / True | 22 / 8 / True
135499/113/B | native | control | 0.3557119 | 0.2330381 | 0.9169816 | 1.077615
135499/113/B | SGP | control | 0.2314027 | 0.4438735 | 0.9230685 | 1.023494
135499/113/B | native | injected | 22 / 21 / True | 22 / 21 / True | 22 / 20 / True | 22 / 20 / True
135499/113/B | SGP | injected | 22 / 26 / True | 22 / 26 / True | 22 / 20 / True | 22 / 20 / True
135499/114/A | native | control | 1.117177 | 2.0908 | 1.079799 | 1.01873
135499/114/A | SGP | control | 0.8437993 | 1.458512 | 0.2768794 | -0.05386789
135499/114/A | native | injected | 36 / 30 / True | 36 / 30 / True | 29 / 28 / True | 29 / 28 / True
135499/114/A | SGP | injected | 30 / 30 / True | 30 / 30 / True | 30 / 28 / True | 30 / 29 / True
135499/114/B | native | control | -1.767458 | -0.8841727 | 0.1881659 | 0.8038589
135499/114/B | SGP | control | -1.312615 | -0.6698788 | 0.6290266 | 1.201657
135499/114/B | native | injected | 36 / 28 / True | 36 / 28 / True | 29 / 27 / True | 29 / 28 / True
135499/114/B | SGP | injected | 30 / 28 / True | 30 / 28 / True | 30 / 0 / True | 30 / 0 / True
135499/199/A | native | control | -1.124956 | 0.511079 | 1.086939 | 1.204194
135499/199/A | SGP | control | -2.426448 | -1.744167 | 1.48155 | 1.382936
135499/199/A | native | injected | 12 / 1 / False | 12 / 1 / False | 12 / 1 / False | 5 / 1 / False
135499/199/A | SGP | injected | 33 / 6 / False | 42 / 1 / False | 33 / 1 / False | 33 / 1 / False
135499/199/B | native | control | -0.6939529 | 0.2276098 | 0.2037566 | 0.5208449
135499/199/B | SGP | control | -0.5876633 | 0.7143047 | 1.391198 | 1.669575
135499/199/B | native | injected | 12 / 32 / False | 12 / 25 / False | 5 / 32 / False | 5 / 25 / False
135499/199/B | SGP | injected | 33 / 32 / False | 42 / 32 / False | 33 / 32 / False | 33 / 32 / False

No blind detection or refit performance is measured. The original noise still affected the fit.
