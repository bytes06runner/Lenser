# D-413 · Does the other fit predict a misleading peak?

[Protocol](../research/P6_arc_lens_repeat.md) · [Input](P6_arc_positive_response.md) · [Previous switch](P6_arc_lens_rivals.md)

Development simulations. A and B have independent exterior noise and share clean hidden light. J uses joint transfer, S drops lens transfer, D = S − J. X adds the other pair’s D to J. J and S have their own energy normalization. X has no new normalization. The average X map equals the average S map by construction. Only the directional comparisons test transfer. No holdout, threshold changes or new fits.


## Prediction errors

Lower absolute error is better. Each triplet compares zero, the opposite map mean and the same trial on that map. Smooth D is primary. Agreement is the fraction matching its sign including zero. Total D includes the direct signal. Smooth J tests prediction of the underlying peak with opposite J. Leaders condition on positive J. Grid includes all trials. Average within ties, disks and galaxies in turn. Directions and galaxies show usable / eligible.

Group | Omit | Scene | Scope | Directions | Galaxies | Smooth D zero | Mean | Same | Agreement | Total D zero | Mean | Same | Smooth J zero | Mean | Same | D passes
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | None | Control | Leaders | 13/16 | 3/3 | 2.359883 | 1.117667 | 0.7831629 | 0.8888889 | 2.359883 | 1.117667 | 0.7831629 | 4.011415 | 8.685337 | 2.733269 | True
All | None | Control | Grid | 16/16 | 3/3 | 3.636466 | 1.219109 | 0.8374911 | 0.8765432 | 3.636466 | 1.219109 | 0.8374911 | 8.460605 | 3.99649 | 2.606208 | check only
All | None | Injection | Leaders | 13/16 | 3/3 | 2.911234 | 1.502795 | 0.857811 | 0.7222222 | 2.945964 | 1.450274 | 0.8316403 | 4.601581 | 8.482054 | 1.645211 | True
All | None | Injection | Grid | 16/16 | 3/3 | 3.68351 | 1.170722 | 0.7447327 | 0.8753086 | 3.736224 | 1.174035 | 0.7394061 | 8.628337 | 3.496745 | 1.689101 | check only
All | 135499 | Control | Leaders | 7/10 | 2/2 | 3.197085 | 1.240692 | 0.7634087 | 1 | 3.197085 | 1.240692 | 0.7634087 | 5.157723 | 12.26109 | 3.718861 | True
All | 135499 | Control | Grid | 10/10 | 2/2 | 5.116903 | 1.428865 | 0.880781 | 0.9962963 | 5.116903 | 1.428865 | 0.880781 | 12.26126 | 5.56918 | 3.563724 | check only
All | 135499 | Injection | Leaders | 7/10 | 2/2 | 3.791772 | 1.80572 | 0.8596362 | 0.75 | 3.827002 | 1.730504 | 0.8239924 | 5.979419 | 12.03141 | 2.093814 | True
All | 135499 | Injection | Grid | 10/10 | 2/2 | 5.141376 | 1.36482 | 0.7543977 | 0.9814815 | 5.204961 | 1.367927 | 0.7473515 | 12.51492 | 4.815111 | 2.162099 | check only
All | 38709 | Control | Leaders | 10/10 | 2/2 | 2.953413 | 0.9867945 | 0.7926869 | 0.8333333 | 2.953413 | 0.9867945 | 0.7926869 | 4.799665 | 5.353701 | 2.261947 | True
All | 38709 | Control | Grid | 10/10 | 2/2 | 2.97551 | 0.9713094 | 0.7981141 | 0.8185185 | 2.97551 | 0.9713094 | 0.7981141 | 2.976545 | 3.347457 | 2.237402 | check only
All | 38709 | Injection | Leaders | 10/10 | 2/2 | 3.630004 | 1.61131 | 0.8420744 | 0.5833333 | 3.63055 | 1.568441 | 0.8387309 | 6.02058 | 5.155496 | 0.7593395 | True
All | 38709 | Injection | Grid | 10/10 | 2/2 | 2.966172 | 0.8783406 | 0.6810408 | 0.8203704 | 2.99607 | 0.8845989 | 0.6725173 | 2.658817 | 2.538836 | 0.8409006 | check only
All | 40818 | Control | Leaders | 9/12 | 2/2 | 0.9291517 | 1.125513 | 0.7933931 | 0.8333333 | 0.9291517 | 1.125513 | 0.7933931 | 2.076855 | 8.441225 | 2.218998 | True
All | 40818 | Control | Grid | 12/12 | 2/2 | 2.816984 | 1.257152 | 0.8335782 | 0.8148148 | 2.816984 | 1.257152 | 0.8335782 | 10.14401 | 3.072832 | 2.017499 | check only
All | 40818 | Injection | Leaders | 9/12 | 2/2 | 1.311926 | 1.091354 | 0.8717224 | 0.8333333 | 1.380341 | 1.051878 | 0.8321976 | 1.804745 | 8.259256 | 2.082479 | True
All | 40818 | Injection | Grid | 12/12 | 2/2 | 2.942982 | 1.269004 | 0.7987597 | 0.8240741 | 3.007642 | 1.26958 | 0.7983496 | 10.71127 | 3.13629 | 2.064305 | check only
Nearby | None | Control | Leaders | 6/6 | 2/2 | 0.6015931 | 0.6896254 | 0.6477396 | 0.75 | 0.6015931 | 0.6896254 | 0.6477396 | 1.083067 | 1.975629 | 0.7068926 | False
Nearby | None | Control | Grid | 6/6 | 2/2 | 0.6177855 | 0.6255014 | 0.6042749 | 0.75 | 0.6177855 | 0.6255014 | 0.6042749 | 1.327947 | 0.8908057 | 0.5012472 | check only
Nearby | None | Injection | Leaders | 6/6 | 2/2 | 0.9296053 | 0.7810561 | 0.7316327 | 0.75 | 0.9676484 | 0.7899545 | 0.7405311 | 1.280242 | 1.597584 | 0.7812335 | True
Nearby | None | Injection | Grid | 6/6 | 2/2 | 0.6492634 | 0.6174662 | 0.6134489 | 0.75 | 0.6672229 | 0.6216298 | 0.6177733 | 1.23844 | 0.9856861 | 0.8119856 | check only
Nearby | 135499 | Control | Leaders | 2/2 | 1/1 | 0.359962 | 0.1768978 | 0.1808579 | 1 | 0.359962 | 0.1768978 | 0.1808579 | 0.9511848 | 2.63932 | 0.9335393 | False
Nearby | 135499 | Control | Grid | 2/2 | 1/1 | 0.4239287 | 0.1842333 | 0.1729378 | 1 | 0.4239287 | 0.1842333 | 0.1729378 | 1.820419 | 0.9951793 | 0.4253446 | check only
Nearby | 135499 | Injection | Leaders | 2/2 | 1/1 | 0.3696788 | 0.2488066 | 0.2061945 | 1 | 0.419337 | 0.261696 | 0.2190839 | 1.237723 | 2.15268 | 0.9297807 | True
Nearby | 135499 | Injection | Grid | 2/2 | 1/1 | 0.3846392 | 0.1838565 | 0.1765381 | 1 | 0.4041326 | 0.1831358 | 0.17766 | 1.637711 | 1.176441 | 0.9644164 | check only
Nearby | 38709 | Control | Leaders | 4/4 | 1/1 | 0.8432241 | 1.202353 | 1.114621 | 0.5 | 0.8432241 | 1.202353 | 1.114621 | 1.21495 | 1.311938 | 0.4802459 | False
Nearby | 38709 | Control | Grid | 4/4 | 1/1 | 0.8116424 | 1.066769 | 1.035612 | 0.5 | 0.8116424 | 1.066769 | 1.035612 | 0.835475 | 0.7864321 | 0.5771497 | check only
Nearby | 38709 | Injection | Leaders | 4/4 | 1/1 | 1.489532 | 1.313306 | 1.257071 | 0.5 | 1.51596 | 1.318213 | 1.261978 | 1.322761 | 1.042487 | 0.6326864 | True
Nearby | 38709 | Injection | Grid | 4/4 | 1/1 | 0.9138876 | 1.051076 | 1.05036 | 0.5 | 0.9303133 | 1.060124 | 1.057887 | 0.8391691 | 0.7949314 | 0.6595548 | check only

Leader forecasts passing both comparisons with galaxy coverage: 11/14.


## Signal protection

Counts over directions, not independent observations. Compare the indicated map against J for losses in signed nearest direct score and paired lift, higher control peak, smaller margin, and lost regional wins. Distinct requires a regional win above the control maximum with a quiet control in that region. No alarm threshold is applied.

Group | Map | Direct down | Lift down | Control up | Gap down | Lost region | Nearest | Region | Distinct
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | J | 0/16 | 0/16 | 0/16 | 0/16 | 0/16 | 0/16 | 3/16 | 2/16
All | S | 5/16 | 8/16 | 5/16 | 7/16 | 2/16 | 0/16 | 1/16 | 0/16
All | X | 5/16 | 8/16 | 5/16 | 7/16 | 2/16 | 0/16 | 1/16 | 0/16
Nearby | J | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 3/6 | 2/6
Nearby | S | 3/6 | 6/6 | 3/6 | 5/6 | 2/6 | 0/6 | 1/6 | 0/6
Nearby | X | 3/6 | 6/6 | 3/6 | 5/6 | 2/6 | 0/6 | 1/6 | 0/6

## Paired lift check

At the nearest trial, the change in paired lift equals the change in direct projection plus the change in the remaining paired score. The remainder includes differences in refits and filters. A reversal starts strictly positive and ends strictly negative. Counts are descriptive.

Group | Change | Remainder down | Positive to negative | Direct up but lift down
--- | --- | --- | --- | ---
All | J to S | 8/16 | 1/16 | 3/16
All | J to X | 8/16 | 3/16 | 3/16
Nearby | J to S | 6/6 | 0/6 | 3/6
Nearby | J to X | 6/6 | 2/6 | 3/6

## Whole-map replay

Direct is the projection of the injected light at the nearest trial with each filter fixed. Lift subtracts the matched control score there, including refit effects. Gap compares that trial against all rivals and zero. Offsets are in arcseconds. Peak IDs are zero-based. A control has no true location.

Site | Nearby | First | Map | Target | Direct | Lift | Gap | Leader | Offset | Control leader | Control height
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | A | J | 3 | 0.2595782 | 4.648128 | -10.99901 | 40 | 0.787756 | 1 | 2.882462
40818/147 | False | A | S | 3 | 0.2861451 | 5.188452 | -10.95215 | none | N/A | none | 0
40818/147 | False | A | X | 3 | 0.2865292 | 5.192022 | -9.975815 | none | N/A | none | 0
40818/147 | False | B | J | 3 | 0.2768087 | 2.600735 | -10.76432 | 33 | 0.727238 | 40 | 8.186908
40818/147 | False | B | S | 3 | 0.3037597 | 3.144629 | -8.471949 | 40 | 0.787756 | none | 0
40818/147 | False | B | X | 3 | 0.3033756 | 3.141059 | -9.42332 | none | N/A | none | 0
40818/162 | False | A | J | 6 | -0.05333385 | -0.3220923 | -9.387497 | 11 | 1.99621 | 11 | 10.34271
40818/162 | False | A | S | 6 | 0.02122507 | -0.09887041 | -7.951576 | 11 | 1.99621 | 11 | 10.21498
40818/162 | False | A | X | 6 | 0.02829381 | -0.1545397 | -7.882826 | 11 | 1.99621 | 11 | 10.17874
40818/162 | False | B | J | 6 | -0.06745086 | -0.3607275 | -9.645688 | 11 | 1.99621 | 11 | 10.11005
40818/162 | False | B | S | 6 | 0.0141768 | -0.1931748 | -8.141016 | 11 | 1.99621 | 11 | 9.946072
40818/162 | False | B | X | 6 | 0.007108052 | -0.1375056 | -8.209766 | 11 | 1.99621 | 11 | 9.982316
135499/113 | True | A | J | 22 | 0.5141731 | 0.4315086 | -1.028722 | 12 | 0.3362336 | 12 | 0.5163709
135499/113 | True | A | S | 22 | 0.5272129 | 0.3332063 | -1.478552 | none | N/A | none | 0
135499/113 | True | A | X | 22 | 0.5300597 | -0.003996474 | -1.055579 | 12 | 0.3362336 | 12 | 1.57812
135499/113 | True | B | J | 22 | 0.5410644 | 0.7901349 | -0.5182752 | 13 | 0.2111319 | 6 | 0.03229894
135499/113 | True | B | S | 22 | 0.556951 | 0.3546299 | -0.5421621 | 13 | 0.2111319 | 6 | 0.6830823
135499/113 | True | B | X | 22 | 0.5541042 | 0.6918326 | -1.202345 | none | N/A | none | 0
135499/114 | True | A | J | 30 | 0.447205 | 1.48432 | -1.262135 | 25 | 0.1934116 | 13 | 2.145538
135499/114 | True | A | S | 30 | 0.3950684 | 0.6960974 | -0.7673236 | 20 | 0.3147551 | 13 | 1.605805
135499/114 | True | A | X | 30 | 0.4115647 | 1.251229 | -0.7142026 | 25 | 0.1934116 | 13 | 1.770893
135499/114 | True | B | J | 30 | 0.4196057 | 0.451799 | -1.720264 | 25 | 0.1934116 | 20 | 2.165593
135499/114 | True | B | S | 30 | 0.3839655 | 0.2187081 | -1.979408 | 20 | 0.3147551 | 20 | 1.800299
135499/114 | True | B | X | 30 | 0.3674691 | -0.3364233 | -2.345199 | 20 | 0.3147551 | 20 | 1.67278
135499/199 | False | A | J | 33 | 0.1478845 | 0.1301619 | -2.20719 | 1 | 1.844871 | 1 | 3.389372
135499/199 | False | A | S | 33 | 0.05326977 | 0.07539333 | -2.999692 | 1 | 1.844871 | 1 | 2.899995
135499/199 | False | A | X | 33 | 0.0573906 | -0.2111349 | -2.958953 | 1 | 1.844871 | 1 | 3.138766
135499/199 | False | B | J | 33 | 0.1282659 | 0.05532932 | -2.125146 | 1 | 1.844871 | 1 | 2.063614
135499/199 | False | B | S | 33 | 0.03777202 | -0.2859675 | -2.876909 | 1 | 1.844871 | 5 | 1.896803
135499/199 | False | B | X | 33 | 0.03365119 | 0.0005607652 | -2.917648 | 1 | 1.844871 | 5 | 1.692496
38709/86 | False | A | J | 1 | 0.07241062 | -0.5951088 | -24.86353 | none | N/A | none | 0
38709/86 | False | A | S | 1 | 0.1037679 | -0.3719722 | -17.46066 | none | N/A | none | 0
38709/86 | False | A | X | 1 | 0.09601994 | 0.008882383 | -18.39203 | none | N/A | none | 0
38709/86 | False | B | J | 1 | 0.06252385 | -1.624939 | -26.02565 | none | N/A | none | 0
38709/86 | False | B | S | 1 | 0.08613317 | -1.020948 | -19.55415 | none | N/A | none | 0
38709/86 | False | B | X | 1 | 0.09388112 | -1.401802 | -18.62277 | none | N/A | none | 0
38709/167 | False | A | J | 6 | -0.212034 | -2.257191 | -33.75391 | 43 | 2.425351 | 44 | 3.918642
38709/167 | False | A | S | 6 | 0.05850036 | -2.055249 | -29.88018 | 43 | 2.425351 | 43 | 6.596583
38709/167 | False | A | X | 6 | 0.05535804 | -1.79417 | -29.83076 | 43 | 2.425351 | 43 | 7.754429
38709/167 | False | B | J | 6 | -0.2557032 | -2.593097 | -38.70615 | none | N/A | none | 0
38709/167 | False | B | S | 6 | 0.0116888 | -2.130076 | -31.16832 | 43 | 2.425351 | 43 | 1.574946
38709/167 | False | B | X | 6 | 0.01483112 | -2.391155 | -32.09817 | none | N/A | 43 | 0.4171002
38709/210 | True | A | J | 10 | 1.83398 | 2.192028 | -1.432682 | 44 | 0.4119651 | 43 | 1.417955
38709/210 | True | A | S | 10 | 1.83353 | 2.156899 | -1.659869 | 44 | 0.4119651 | 44 | 1.969416
38709/210 | True | A | X | 10 | 1.834925 | 2.164408 | -1.543026 | 44 | 0.4119651 | 44 | 1.762747
38709/210 | True | B | J | 10 | 1.69914 | 1.738581 | -0.911752 | 42 | 0.4175393 | 43 | 0.4844152
38709/210 | True | B | S | 10 | 1.700085 | 1.710961 | -0.932585 | 43 | 0.4069732 | 43 | 0.7539483
38709/210 | True | B | X | 10 | 1.69869 | 1.703452 | -1.014279 | 43 | 0.4069732 | 43 | 0.9348062

## Decision

Fixed-leader forecast across groups and omissions — fail.
Nearby signal protection and nearest improvement — fail.
Keep the original joint detector.


## The original joint leaders

First pair selects the trial. Read the other pair at exactly that index even if it has no positive peak. N/A means zero won the first map. A tie gets a row for each location. Signs compare opposite D with first smooth D.

Site | Scene | First | Index | Other leaders | J | Other J | Smooth J | D | Smooth D | Direct D | Other D | Other smooth D | Other direct D | Sign match
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | Control | A | 1 | 40 | 2.882462 | 1.70044 | 2.882462 | -9.494922 | -9.494922 | 0 | -8.981825 | -8.981825 | 0 | True
40818/147 | Control | B | 40 | 1 | 8.186908 | -5.212981 | 8.186908 | -11.09875 | -11.09875 | 0 | -13.56398 | -13.56398 | 0 | True
40818/147 | Injection | A | 40 | 33 | 9.876354 | 10.99166 | 9.84445 | -12.38757 | -12.4469 | 0.05933394 | -10.9667 | -11.02863 | 0.06193323 | True
40818/147 | Injection | B | 33 | 40 | 11.17049 | 9.746347 | 11.01355 | -11.77368 | -11.84004 | 0.06635426 | -13.37973 | -13.44438 | 0.06464222 | True
40818/162 | Control | A | 11 | 11 | 10.34271 | 10.11005 | 10.34271 | -0.1277334 | -0.1277334 | 0 | -0.163977 | -0.163977 | 0 | True
40818/162 | Control | B | 11 | 11 | 10.11005 | 10.34271 | 10.11005 | -0.163977 | -0.163977 | 0 | -0.1277334 | -0.1277334 | 0 | True
40818/162 | Injection | A | 11 | 11 | 10.12242 | 9.784172 | 10.12653 | 0.102496 | 0.01055819 | 0.09193784 | -0.04509305 | -0.1419014 | 0.0968084 | False
40818/162 | Injection | B | 11 | 11 | 9.784172 | 10.12242 | 9.796491 | -0.04509305 | -0.1419014 | 0.0968084 | 0.102496 | 0.01055819 | 0.09193784 | False
135499/113 | Control | A | 12 | 6 | 0.5163709 | -0.84703 | 0.5163709 | -1.817086 | -1.817086 | 0 | 1.061749 | 1.061749 | 0 | False
135499/113 | Control | B | 6 | 12 | 0.03229894 | 0.100481 | 0.03229894 | 0.6507834 | 0.6507834 | 0 | -0.6362609 | -0.6362609 | 0 | False
135499/113 | Injection | A | 12 | 13 | 0.5205624 | -0.2043908 | 0.2901404 | -2.015942 | -2.014189 | -0.001752924 | 0.2074881 | 0.1857402 | 0.02174786 | False
135499/113 | Injection | B | 13 | 12 | 0.2863221 | 0.3261666 | -0.004715177 | 0.2045179 | 0.2105853 | -0.006067448 | -0.7467274 | -0.7357617 | -0.01096575 | False
135499/114 | Control | A | 13 | 20 | 2.145538 | 1.953085 | 2.145538 | -0.5397326 | -0.5397326 | 0 | -0.3746449 | -0.3746449 | 0 | True
135499/114 | Control | B | 20 | 13 | 2.165593 | 1.868645 | 2.165593 | -0.3652944 | -0.3652944 | 0 | -0.4928129 | -0.4928129 | 0 | True
135499/114 | Injection | A | 25 | 25 | 3.219425 | 2.358624 | 2.920361 | -2.389999 | -2.323014 | -0.06698521 | -1.45338 | -1.410339 | -0.04304122 | True
135499/114 | Injection | B | 25 | 25 | 2.358624 | 3.219425 | 2.075829 | -1.45338 | -1.410339 | -0.04304122 | -2.389999 | -2.323014 | -0.06698521 | True
135499/199 | Control | A | 1 | 1 | 3.389372 | 2.063614 | 3.389372 | -0.4893775 | -0.4893775 | 0 | -0.2506061 | -0.2506061 | 0 | True
135499/199 | Control | B | 1 | 1 | 2.063614 | 3.389372 | 2.063614 | -0.2506061 | -0.2506061 | 0 | -0.4893775 | -0.4893775 | 0 | True
135499/199 | Injection | A | 1 | 1 | 3.363193 | 2.380268 | 3.379372 | -0.5113218 | -0.4643952 | -0.04692659 | -0.5281735 | -0.4784201 | -0.04975342 | True
135499/199 | Injection | B | 1 | 1 | 2.380268 | 3.363193 | 2.405015 | -0.5281735 | -0.4784201 | -0.04975342 | -0.5113218 | -0.4643952 | -0.04692659 | True
38709/86 | Control | A | none | none | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/86 | Control | B | none | none | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/86 | Injection | A | none | none | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/86 | Injection | B | none | none | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/167 | Control | A | 44 | none | 3.918642 | -2.499643 | 3.918642 | 1.985685 | 1.985685 | 0 | 3.333057 | 3.333057 | 0 | True
38709/167 | Control | B | none | 44 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/167 | Injection | A | 43 | none | 2.992726 | -3.61468 | 2.289445 | 2.73425 | 2.577711 | 0.1565397 | 4.150085 | 3.99192 | 0.1581643 | True
38709/167 | Injection | B | none | 43 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A
38709/210 | Control | A | 43 | 43 | 1.417955 | 0.4844152 | 1.417955 | 0.450391 | 0.450391 | 0 | 0.2695331 | 0.2695331 | 0 | True
38709/210 | Control | B | 43 | 43 | 0.4844152 | 1.417955 | 0.4844152 | 0.2695331 | 0.2695331 | 0 | 0.450391 | 0.450391 | 0 | True
38709/210 | Injection | A | 44 | 42 | 1.207228 | -0.0959249 | 1.692814 | 0.592203 | 0.5296554 | 0.06254759 | 0.3506536 | 0.296496 | 0.0541576 | True
38709/210 | Injection | B | 42 | 44 | 0.2795083 | 0.8534545 | 0.7826316 | 0.246471 | 0.2097022 | 0.03676885 | 0.4430894 | 0.3999732 | 0.04311619 | True
