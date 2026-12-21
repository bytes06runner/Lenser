# D-382 · Which prediction path carries the noise?

[Protocol](../research/P6_arc_noise_paths.md) · [Archive](../../results/p6/s3_arc_noise_paths_v1.json) · [Earlier comparison](P6_arc_exterior_split.md)

Fixed fit. Known smooth light and detector variance. SGP also supplies source, rays and profile. Local uses only the noise on held pixels. Source and lens add noise separately through the fixed-lens predictor or the incremental lens correction. Joint uses the same exterior draw through both paths. All arms retain the full response subtraction.


## Fixed-rival separation

Squared noise-normalized distances. Nearby injections only. Costs average switch orders. Interaction is already allocated. Independent shows the covariance-only alternative if the paths falsely used independent noise. Signal rows are shared across banks.

View | Bank | Local | Source | Lens | Joint | Source cost | Lens cost | Interaction | Independent
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
38709/210/A | native | 1.333059 | 0.5728479 | 0.9502975 | 0.4693744 | 0.6205669 | 0.2431173 | 0.2792876 | 0.469674
38709/210/A | SGP | 2.373252 | 0.8918092 | 1.510667 | 0.7316408 | 1.130235 | 0.5113765 | 0.7024161 | 0.732213
38709/210/B | native | 2.46709 | 0.9888209 | 1.581762 | 0.8185569 | 1.120737 | 0.5277962 | 0.7150646 | 0.8205117
38709/210/B | SGP | 2.430991 | 0.7517449 | 1.333575 | 0.6180213 | 1.1974 | 0.6155697 | 0.9636923 | 0.6190883
135499/113/A | native | 0.2363569 | 0.1188595 | 0.1409396 | 0.09190916 | 0.08326389 | 0.06118386 | 0.06846695 | 0.09148138
135499/113/A | SGP | 0.2409495 | 0.1519203 | 0.1554451 | 0.105221 | 0.06962664 | 0.06610188 | 0.03880517 | 0.1052151
135499/113/B | native | 0.261641 | 0.1506793 | 0.1628141 | 0.08995789 | 0.09190899 | 0.07977416 | 0.03810556 | 0.09011975
135499/113/B | SGP | 0.2446257 | 0.1531124 | 0.1706862 | 0.1035443 | 0.07932763 | 0.06175385 | 0.02437141 | 0.1036242
135499/114/A | native | 0.2058031 | 0.1477444 | 0.1508446 | 0.09844529 | 0.05522902 | 0.05212879 | 0.005659344 | 0.09821474
135499/114/A | SGP | 0.1886726 | 0.1255026 | 0.1352323 | 0.08947713 | 0.05446261 | 0.0447329 | 0.01741492 | 0.08944118
135499/114/B | native | 0.1855892 | 0.1320776 | 0.1290245 | 0.08589575 | 0.04832015 | 0.05137333 | 0.01038285 | 0.08572722
135499/114/B | SGP | 0.1963685 | 0.1274505 | 0.1470697 | 0.1016926 | 0.05714757 | 0.03752831 | 0.02354097 | 0.1017348

Cost shares divide by the local squared distance in each view before averaging.

Bank | Mean source share | Mean lens share | Source cost larger | Joint above independent
--- | ---: | ---: | ---: | ---:
native | 0.3586791 | 0.248363 | 5/6 | 3/6
SGP | 0.3602881 | 0.2372797 | 6/6 | 2/6

## Injected signal against zero

Squared noise-normalized distances. Nearby injections only. Costs average switch orders. Interaction is already allocated. Independent shows the covariance-only alternative if the paths falsely used independent noise. Signal rows are shared across banks.

View | Bank | Local | Source | Lens | Joint | Source cost | Lens cost | Interaction | Independent
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
38709/210/A | shared | 44.59573 | 18.60511 | 22.34341 | 10.14494 | 19.09455 | 15.35624 | 13.79215 | 9.812018
38709/210/B | shared | 41.39224 | 16.4191 | 20.31983 | 5.750251 | 19.77136 | 15.87063 | 10.40357 | 5.766405
135499/113/A | shared | 4.070055 | 2.403765 | 1.944869 | 1.053652 | 1.278754 | 1.737649 | 0.7750718 | 1.059553
135499/113/B | shared | 4.190754 | 2.206837 | 1.703765 | 0.8594264 | 1.414128 | 1.9172 | 1.139579 | 0.8765949
135499/114/A | shared | 5.593941 | 3.581005 | 1.878138 | 1.171979 | 1.359547 | 3.062414 | 1.306777 | 1.160651
135499/114/B | shared | 5.929795 | 3.72667 | 2.053457 | 1.341738 | 1.457422 | 3.130635 | 1.491406 | 1.33254

Cost shares divide by the local squared distance in each view before averaging.

Bank | Mean source share | Mean lens share | Source cost larger | Joint above independent
--- | ---: | ---: | ---: | ---:
shared | 0.3410455 | 0.4479307 | 2/6 | 3/6

## Nearby direct winners and control peaks

Radius 0.3 arcsec. Unique winners. Control scores are uncalibrated and include all sites.

Bank | Path | Nearest | Inside | Median control peak | Largest control peak
--- | --- | ---: | ---: | ---: | ---:
native | local | 3/6 | 6/6 | -0.6550336 | 3.01624
native | source | 0/6 | 6/6 | 0.6252161 | 3.113624
native | lens | 2/6 | 6/6 | 0.9339503 | 2.30584
native | joint | 0/6 | 6/6 | 0.933316 | 2.071226
SGP | local | 3/6 | 6/6 | -1.821265 | 3.394698
SGP | source | 1/6 | 6/6 | -0.108502 | 3.232026
SGP | lens | 2/6 | 6/6 | -0.2894813 | 2.683299
SGP | joint | 1/6 | 6/6 | 0.7281118 | 1.669575

## All views

Each injection cell gives analytic expected rank / archived direct winner / radius success. Control cells give peak score. Repeats share galaxies.

View | Bank | Nearest | Rival | local | source | lens | joint
--- | --- | ---: | ---: | ---: | ---: | ---: | ---:
38709/86/A | native | control | N/A | 0.2352483 | 2.261172 | 0.9536147 | 1.342743
38709/86/A | SGP | control | N/A | -1.898363 | 0.3576939 | -0.8689549 | 0.1567522
38709/86/A | native | 1 | 7 | 9.166937 / 5 / False | 5.803831 / 12 / False | 9.148057 / 34 / False | 18.38812 / 40 / False
38709/86/A | SGP | 1 | 2 | 1.013922 / 1 / False | 3.649378 / 5 / False | 9.036152 / 13 / False | 13.23902 / 13 / False
38709/86/B | native | control | N/A | -0.4258944 | 2.627878 | 2.30584 | 0.4031652
38709/86/B | SGP | control | N/A | 0.2278025 | 2.752644 | 2.683299 | 0.7031442
38709/86/B | native | 1 | 7 | 2.037709 / 6 / False | 1.331106 / 1 / False | 4.724509 / 15 / False | 17.82271 / 22 / False
38709/86/B | SGP | 1 | 2 | 1.523236 / 6 / False | 1.000002 / 1 / False | 4.550924 / 28 / False | 12.91871 / 28 / False
38709/167/A | native | control | N/A | -2.972757 | -0.8484646 | 2.147287 | 1.540518
38709/167/A | SGP | control | N/A | -11.96785 | -7.037017 | -2.299968 | -2.103696
38709/167/A | native | 6 | 7 | 17.76183 / 21 / False | 21.51126 / 44 / False | 22.09427 / 44 / False | 26.03425 / 44 / False
38709/167/A | SGP | 6 | 13 | 12.39467 / 26 / False | 11.10822 / 44 / False | 18.0561 / 39 / False | 19.71478 / 39 / False
38709/167/B | native | control | N/A | -3.058645 | -1.072321 | 1.594932 | 1.515838
38709/167/B | SGP | control | N/A | -9.784048 | -5.487241 | -3.301355 | 0.9812692
38709/167/B | native | 6 | 7 | 16.39867 / 42 / False | 21.83846 / 42 / False | 25.26772 / 43 / False | 25.42551 / 5 / False
38709/167/B | SGP | 6 | 13 | 12.30669 / 42 / False | 11.15486 / 35 / False | 19.20217 / 1 / False | 19.29428 / 5 / False
38709/210/A | native | control | N/A | -6.163014 | 0.3077147 | -0.2650793 | 1.189772
38709/210/A | SGP | control | N/A | -11.45776 | -0.2838424 | -2.412846 | 0.3018619
38709/210/A | native | 10 | 11 | 1.99023 / 10 / True | 4.330881 / 17 / True | 3.473509 / 11 / True | 5.165522 / 18 / True
38709/210/A | SGP | 10 | 11 | 2.198018 / 10 / True | 3.850987 / 10 / True | 3.156453 / 11 / True | 4.889599 / 10 / True
38709/210/B | native | control | N/A | -4.038547 | -2.036121 | 1.179512 | 0.7797703
38709/210/B | SGP | control | N/A | -6.861629 | -2.799711 | 1.842641 | 1.460509
38709/210/B | native | 10 | 11 | 2.521378 / 10 / True | 4.644107 / 9 / True | 4.443151 / 10 / True | 7.19545 / 16 / True
38709/210/B | SGP | 10 | 11 | 2.231604 / 10 / True | 4.00548 / 12 / True | 3.355312 / 10 / True | 5.471665 / 16 / True
40818/147/A | native | control | N/A | -2.040186 | -0.7700513 | 0.4093022 | 2.071226
40818/147/A | SGP | control | N/A | -3.715944 | -1.550217 | -0.5609422 | 1.073657
40818/147/A | native | 3 | 9 | 13.46779 / 5 / False | 17.43574 / 5 / False | 21.55126 / 20 / False | 21.57787 / 17 / False
40818/147/A | SGP | 3 | 8 | 10.89024 / 44 / False | 16.84376 / 44 / False | 12.54296 / 18 / False | 16.98711 / 23 / False
40818/147/B | native | control | N/A | -6.232294 | -0.6222538 | -2.414291 | 0.5101762
40818/147/B | SGP | control | N/A | -2.98589 | -0.06559654 | -1.296396 | -0.2286873
40818/147/B | native | 3 | 9 | 14.29268 / 3 / True | 17.61301 / 3 / True | 21.73191 / 2 / False | 21.5598 / 3 / True
40818/147/B | SGP | 3 | 8 | 11.46261 / 3 / True | 16.90858 / 26 / False | 12.39176 / 1 / False | 17.0026 / 8 / False
40818/162/A | native | control | N/A | -1.61123 | 1.056829 | 0.9505759 | 0.8479017
40818/162/A | SGP | control | N/A | -5.160102 | -0.1514075 | -1.486427 | -0.5444943
40818/162/A | native | 6 | 13 | 44.99701 / 44 / False | 34.96551 / 7 / False | 40.83039 / 44 / False | 30.75089 / 13 / False
40818/162/A | SGP | 6 | 7 | 42.79079 / 25 / False | 16.11299 / 6 / False | 25.68303 / 32 / False | 14.96164 / 6 / False
40818/162/B | native | control | N/A | 0.7964546 | 0.5740341 | 0.1646389 | 0.004918389
40818/162/B | SGP | control | N/A | -0.6032963 | -0.5291621 | -1.383743 | -1.005796
40818/162/B | native | 6 | 1 | 44.99804 / 39 / False | 36.29712 / 39 / False | 41.60661 / 39 / False | 30.20956 / 32 / False
40818/162/B | SGP | 6 | 7 | 43.73846 / 44 / False | 16.99055 / 44 / False | 26.91746 / 44 / False | 14.83232 / 44 / False
135499/113/A | native | control | N/A | 3.01624 | 3.113624 | 1.26177 | 0.6079613
135499/113/A | SGP | control | N/A | 3.394698 | 3.232026 | 1.542853 | 0.7530794
135499/113/A | native | 22 | 28 | 11.71637 / 28 / True | 13.56947 / 29 / True | 13.21072 / 22 / True | 15.55821 / 15 / True
135499/113/A | SGP | 22 | 0 | 13.27304 / 28 / True | 15.15998 / 29 / True | 15.37332 / 22 / True | 16.80766 / 8 / True
135499/113/B | native | control | N/A | 0.2330381 | 0.8595193 | 0.8989238 | 1.077615
135499/113/B | SGP | control | N/A | 0.4438735 | 0.9106645 | 0.867834 | 1.023494
135499/113/B | native | 22 | 16 | 11.28196 / 21 / True | 13.66203 / 21 / True | 13.32457 / 20 / True | 15.98176 / 20 / True
135499/113/B | SGP | 22 | 0 | 13.23139 / 26 / True | 15.1689 / 21 / True | 15.44714 / 20 / True | 17.05314 / 20 / True
135499/114/A | native | control | N/A | 2.0908 | 0.6763981 | 0.9173246 | 1.01873
135499/114/A | SGP | control | N/A | 1.458512 | -0.2283522 | -0.01802042 | -0.05386789
135499/114/A | native | 30 | 24 | 10.73818 / 30 / True | 12.62183 / 29 / True | 15.14365 / 29 / True | 16.2554 / 28 / True
135499/114/A | SGP | 30 | 31 | 11.39414 / 30 / True | 13.00656 / 29 / True | 14.20748 / 29 / True | 15.21817 / 29 / True
135499/114/B | native | control | N/A | -0.8841727 | 0.8728286 | 0.7479327 | 0.8038589
135499/114/B | SGP | control | N/A | -0.6698788 | 1.107482 | 0.7861556 | 1.201657
135499/114/B | native | 30 | 24 | 10.81504 / 28 / True | 12.35633 / 28 / True | 15.32366 / 27 / True | 15.925 / 28 / True
135499/114/B | SGP | 30 | 31 | 11.35759 / 28 / True | 12.76912 / 28 / True | 14.04328 / 28 / True | 14.96686 / 0 / True
135499/199/A | native | control | N/A | 0.511079 | 0.9212221 | 1.140206 | 1.204194
135499/199/A | SGP | control | N/A | -1.744167 | 0.7251268 | 0.4826669 | 1.382936
135499/199/A | native | 33 | 34 | 23.4005 / 1 / False | 18.20345 / 1 / False | 22.87222 / 1 / False | 20.50681 / 1 / False
135499/199/A | SGP | 33 | 26 | 17.12665 / 1 / False | 12.36304 / 7 / False | 15.0823 / 1 / False | 15.04627 / 1 / False
135499/199/B | native | control | N/A | 0.2276098 | -0.07124577 | 0.3027307 | 0.5208449
135499/199/B | SGP | control | N/A | 0.7143047 | 0.224218 | 1.316795 | 1.669575
135499/199/B | native | 33 | 34 | 26.01696 / 25 / False | 18.94031 / 12 / False | 24.17707 / 25 / False | 21.20343 / 25 / False
135499/199/B | SGP | 33 | 34 | 19.1934 / 32 / False | 12.34514 / 32 / False | 15.19539 / 32 / False | 14.84798 / 32 / False

This attribution depends on solving for the source first. It describes propagated pixel noise at fixed fit. It cannot measure uncertainty from repeating a nonlinear lens fit.
