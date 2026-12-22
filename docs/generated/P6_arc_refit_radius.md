# D-409 · Spatial offsets after fresh exterior fits

[Protocol](../research/P6_arc_refit_radius.md) · [Trial values](P6_arc_exterior_repeat.csv) · [Nearest limits](P6_arc_refit_blend.md)

The inherited radius is 0.3 arcsec. These selected disks share images. Nearby refers to the original disk center. Reachable needs any trial inside. The hidden target is clean. No new thresholds or blind evaluations.


## Geometry

Inside counts describe grid coverage only. All offsets are in arcseconds. Index is zero-based. A control uses the paired injection location only for comparison.

Galaxy/disk | Nearby | Center offset | Nearest index | Minimum offset | Inside | Trials
--- | --- | --- | --- | --- | --- | ---
40818/147 | False | 0.5389622 | 3 | 0.2998855 | 1 | 45
40818/162 | False | 1.845444 | 6 | 1.596253 | 0 | 45
135499/113 | True | 0.05070467 | 22 | 0.03243458 | 40 | 45
135499/114 | True | 0.1031476 | 30 | 0.01578382 | 34 | 45
135499/199 | False | 1.835204 | 33 | 1.547106 | 0 | 45
38709/86 | False | 1.321954 | 1 | 1.036718 | 0 | 45
38709/167 | False | 2.207938 | 6 | 1.921012 | 0 | 45
38709/210 | True | 0.1916119 | 10 | 0.01593416 | 26 | 45

## Regional wins

AA and BB use separate fresh pairs. Matched averages signed scores. Inside requires a unique positive peak. Above also beats the control maximum. Distinct additionally requires no positive control peak or a unique one outside. Direct and paired changes require simulation truth.

Group | End | Cell | Full nearest | Full inside | Control inside | Above | Distinct | Direct inside | Paired inside
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | NN | AA | 0/8 | 1/8 | 0/8 | 0/8 | 0/8 | 3/8 | 3/8
All | NN | BB | 0/8 | 2/8 | 1/8 | 1/8 | 0/8 | 3/8 | 3/8
All | NN | matched | 0/8 | 2/8 | 0/8 | 1/8 | 1/8 | 3/8 | 3/8
All | CC | AA | 0/8 | 1/8 | 0/8 | 1/8 | 1/8 | 3/8 | 3/8
All | CC | BB | 0/8 | 2/8 | 1/8 | 2/8 | 1/8 | 3/8 | 3/8
All | CC | matched | 0/8 | 2/8 | 2/8 | 2/8 | 0/8 | 3/8 | 3/8
All | both | AA | 0/8 | 1/8 | 0/8 | 1/8 | 1/8 | 3/8 | 3/8
All | both | BB | 0/8 | 1/8 | 1/8 | 1/8 | 0/8 | 3/8 | 3/8
All | both | matched | 0/8 | 2/8 | 1/8 | 2/8 | 1/8 | 3/8 | 3/8
Nearby | NN | AA | 0/3 | 1/3 | 0/3 | 0/3 | 0/3 | 3/3 | 3/3
Nearby | NN | BB | 0/3 | 2/3 | 1/3 | 1/3 | 0/3 | 3/3 | 3/3
Nearby | NN | matched | 0/3 | 2/3 | 0/3 | 1/3 | 1/3 | 3/3 | 3/3
Nearby | CC | AA | 0/3 | 1/3 | 0/3 | 1/3 | 1/3 | 3/3 | 3/3
Nearby | CC | BB | 0/3 | 2/3 | 1/3 | 2/3 | 1/3 | 3/3 | 3/3
Nearby | CC | matched | 0/3 | 2/3 | 2/3 | 2/3 | 0/3 | 3/3 | 3/3
Nearby | both | AA | 0/3 | 1/3 | 0/3 | 1/3 | 1/3 | 3/3 | 3/3
Nearby | both | BB | 0/3 | 1/3 | 1/3 | 1/3 | 0/3 | 3/3 | 3/3
Nearby | both | matched | 0/3 | 2/3 | 1/3 | 2/3 | 1/3 | 3/3 | 3/3
Reachable | NN | AA | 0/4 | 1/4 | 0/4 | 0/4 | 0/4 | 3/4 | 3/4
Reachable | NN | BB | 0/4 | 2/4 | 1/4 | 1/4 | 0/4 | 3/4 | 3/4
Reachable | NN | matched | 0/4 | 2/4 | 0/4 | 1/4 | 1/4 | 3/4 | 3/4
Reachable | CC | AA | 0/4 | 1/4 | 0/4 | 1/4 | 1/4 | 3/4 | 3/4
Reachable | CC | BB | 0/4 | 2/4 | 1/4 | 2/4 | 1/4 | 3/4 | 3/4
Reachable | CC | matched | 0/4 | 2/4 | 2/4 | 2/4 | 0/4 | 3/4 | 3/4
Reachable | both | AA | 0/4 | 1/4 | 0/4 | 1/4 | 1/4 | 3/4 | 3/4
Reachable | both | BB | 0/4 | 1/4 | 1/4 | 1/4 | 0/4 | 3/4 | 3/4
Reachable | both | matched | 0/4 | 2/4 | 1/4 | 2/4 | 1/4 | 3/4 | 3/4

## Repeatability

Both AA and BB must satisfy the same criterion on the same disk. Individual leaders need not coincide. Controls have no true position.

Group | End | Full inside | Control inside | Above | Distinct | Direct inside | Paired inside
--- | --- | --- | --- | --- | --- | --- | ---
All | NN | 0/8 | 0/8 | 0/8 | 0/8 | 3/8 | 3/8
All | CC | 1/8 | 0/8 | 1/8 | 1/8 | 3/8 | 3/8
All | both | 0/8 | 0/8 | 0/8 | 0/8 | 3/8 | 3/8
Nearby | NN | 0/3 | 0/3 | 0/3 | 0/3 | 3/3 | 3/3
Nearby | CC | 1/3 | 0/3 | 1/3 | 1/3 | 3/3 | 3/3
Nearby | both | 0/3 | 0/3 | 0/3 | 0/3 | 3/3 | 3/3
Reachable | NN | 0/4 | 0/4 | 0/4 | 0/4 | 3/4 | 3/4
Reachable | CC | 1/4 | 0/4 | 1/4 | 1/4 | 3/4 | 3/4
Reachable | both | 0/4 | 0/4 | 0/4 | 0/4 | 3/4 | 3/4

## Positions and signed margins

Gap is best inside minus the stronger of zero and the best outside. No inside trial gives N/A. An absent or tied positive leader has no single offset. Control offsets refer to the paired location. Full and control peaks are signed maxima, including when nonpositive.

Galaxy/disk | End | Cell | Map | Leaders | Offset | Inside | Gap | Peak
--- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | NN | AA | control | none | N/A | False | -10.55066 | -2.767239
40818/147 | NN | AA | full | 40 | 0.787756 | False | -10.99219 | 6.896926
40818/147 | NN | AA | direct | 21 | 0.5520966 | False | -0.0798432 | 0.3479416
40818/147 | NN | AA | paired | 34 | 0.7088793 | False | -8.778975 | 15.23437
40818/147 | NN | BB | control | 40 | 0.787756 | False | -8.755903 | 5.519461
40818/147 | NN | BB | full | 40 | 0.787756 | False | -8.590636 | 6.012723
40818/147 | NN | BB | direct | 21 | 0.5520966 | False | -0.0702082 | 0.3649831
40818/147 | NN | BB | paired | 26 | 0.6508651 | False | -1.335063 | 1.993593
40818/147 | NN | matched | control | none | N/A | False | -6.893552 | -1.213062
40818/147 | NN | matched | full | 40 | 0.787756 | False | -9.791413 | 6.454825
40818/147 | NN | matched | direct | 21 | 0.5520966 | False | -0.0750257 | 0.3564624
40818/147 | NN | matched | paired | 34 | 0.7088793 | False | -4.711363 | 8.268327
40818/147 | CC | AA | control | 1 | 0.3228957 | False | -8.653251 | 2.882462
40818/147 | CC | AA | full | 40 | 0.787756 | False | -10.99901 | 9.876354
40818/147 | CC | AA | direct | 21 | 0.5520966 | False | -0.08435119 | 0.3439294
40818/147 | CC | AA | paired | 34 | 0.7088793 | False | -10.72701 | 15.37514
40818/147 | CC | BB | control | 40 | 0.787756 | False | -10.38147 | 8.186908
40818/147 | CC | BB | full | 33 | 0.727238 | False | -10.76432 | 11.17049
40818/147 | CC | BB | direct | 21 | 0.5520966 | False | -0.06985628 | 0.3466649
40818/147 | CC | BB | paired | 26 | 0.6508651 | False | -1.112509 | 3.713244
40818/147 | CC | matched | control | 1 | 0.3228957 | False | -6.274128 | 2.291451
40818/147 | CC | matched | full | 33 | 0.727238 | False | -10.81666 | 10.45842
40818/147 | CC | matched | direct | 21 | 0.5520966 | False | -0.07710373 | 0.3452972
40818/147 | CC | matched | paired | 34 | 0.7088793 | False | -5.826354 | 9.450786
40818/147 | both | AA | control | 1 | 0.3228957 | False | -8.218337 | 0.05761128
40818/147 | both | AA | full | 40 | 0.787756 | False | -10.9956 | 8.38664
40818/147 | both | AA | direct | 21 | 0.5520966 | False | -0.0820972 | 0.3459355
40818/147 | both | AA | paired | 34 | 0.7088793 | False | -9.752994 | 15.30476
40818/147 | both | BB | control | 40 | 0.787756 | False | -9.568689 | 6.853184
40818/147 | both | BB | full | 40 | 0.787756 | False | -9.588064 | 8.502192
40818/147 | both | BB | direct | 21 | 0.5520966 | False | -0.07003224 | 0.355824
40818/147 | both | BB | paired | 26 | 0.6508651 | False | -1.223786 | 2.853419
40818/147 | both | matched | control | 1 | 0.3228957 | False | -5.798137 | 0.3600218
40818/147 | both | matched | full | 40 | 0.787756 | False | -10.29183 | 8.444416
40818/147 | both | matched | direct | 21 | 0.5520966 | False | -0.07606472 | 0.3508798
40818/147 | both | matched | paired | 34 | 0.7088793 | False | -5.268859 | 8.859556
40818/162 | NN | AA | control | 10 | 1.916217 | False | N/A | 7.068774
40818/162 | NN | AA | full | 10 | 1.916217 | False | N/A | 7.30733
40818/162 | NN | AA | direct | 29 | 1.855219 | False | N/A | 0.09328594
40818/162 | NN | AA | paired | 9 | 1.836225 | False | N/A | 0.3254054
40818/162 | NN | BB | control | 11 | 1.99621 | False | N/A | 5.712247
40818/162 | NN | BB | full | 10 | 1.916217 | False | N/A | 4.839283
40818/162 | NN | BB | direct | 28 | 1.776083 | False | N/A | 0.09313263
40818/162 | NN | BB | paired | 3 | 1.836831 | False | N/A | 0.6056586
40818/162 | NN | matched | control | 11 | 1.99621 | False | N/A | 6.36788
40818/162 | NN | matched | full | 10 | 1.916217 | False | N/A | 6.073307
40818/162 | NN | matched | direct | 29 | 1.855219 | False | N/A | 0.09301195
40818/162 | NN | matched | paired | 3 | 1.836831 | False | N/A | 0.4589095
40818/162 | CC | AA | control | 11 | 1.99621 | False | N/A | 10.34271
40818/162 | CC | AA | full | 11 | 1.99621 | False | N/A | 10.12242
40818/162 | CC | AA | direct | 29 | 1.855219 | False | N/A | 0.09552686
40818/162 | CC | AA | paired | 9 | 1.836225 | False | N/A | 0.03984294
40818/162 | CC | BB | control | 11 | 1.99621 | False | N/A | 10.11005
40818/162 | CC | BB | full | 11 | 1.99621 | False | N/A | 9.784172
40818/162 | CC | BB | direct | 29 | 1.855219 | False | N/A | 0.09597801
40818/162 | CC | BB | paired | 3 | 1.836831 | False | N/A | 0.4049553
40818/162 | CC | matched | control | 11 | 1.99621 | False | N/A | 10.22638
40818/162 | CC | matched | full | 11 | 1.99621 | False | N/A | 9.953296
40818/162 | CC | matched | direct | 29 | 1.855219 | False | N/A | 0.09575243
40818/162 | CC | matched | paired | 3 | 1.836831 | False | N/A | 0.2219115
40818/162 | both | AA | control | 11 | 1.99621 | False | N/A | 8.683113
40818/162 | both | AA | full | 11 | 1.99621 | False | N/A | 8.657448
40818/162 | both | AA | direct | 29 | 1.855219 | False | N/A | 0.0944064
40818/162 | both | AA | paired | 9 | 1.836225 | False | N/A | 0.1826242
40818/162 | both | BB | control | 11 | 1.99621 | False | N/A | 7.911148
40818/162 | both | BB | full | 11 | 1.99621 | False | N/A | 7.234669
40818/162 | both | BB | direct | 29 | 1.855219 | False | N/A | 0.09435798
40818/162 | both | BB | paired | 3 | 1.836831 | False | N/A | 0.505307
40818/162 | both | matched | control | 11 | 1.99621 | False | N/A | 8.297131
40818/162 | both | matched | full | 11 | 1.99621 | False | N/A | 7.946059
40818/162 | both | matched | direct | 29 | 1.855219 | False | N/A | 0.09438219
40818/162 | both | matched | paired | 3 | 1.836831 | False | N/A | 0.3404105
135499/113 | NN | AA | control | 19 | 0.3034641 | False | -0.06424558 | 0.2677853
135499/113 | NN | AA | full | 12 | 0.3362336 | False | -0.07264972 | 0.4155474
135499/113 | NN | AA | direct | 22 | 0.03243458 | True | 0.2529321 | 0.4825012
135499/113 | NN | AA | paired | 8 | 0.1737158 | True | 0.2925708 | 0.7392014
135499/113 | NN | BB | control | 6 | 0.2560064 | True | 0.09991317 | 0.09991317
135499/113 | NN | BB | full | 13 | 0.2111319 | True | 0.2994504 | 0.2994504
135499/113 | NN | BB | direct | 22 | 0.03243458 | True | 0.2609124 | 0.4997361
135499/113 | NN | BB | paired | 22 | 0.03243458 | True | 0.1155229 | 0.7690545
135499/113 | NN | matched | control | none | N/A | False | -0.01414011 | -0.01414011
135499/113 | NN | matched | full | 13 | 0.2111319 | True | 0.2030764 | 0.3070505
135499/113 | NN | matched | direct | 22 | 0.03243458 | True | 0.2569223 | 0.4911187
135499/113 | NN | matched | paired | 15 | 0.09599265 | True | 0.1571532 | 0.7072343
135499/113 | CC | AA | control | 12 | 0.3362336 | False | -0.09445408 | 0.5163709
135499/113 | CC | AA | full | 12 | 0.3362336 | False | -0.1035838 | 0.5205624
135499/113 | CC | AA | direct | 22 | 0.03243458 | True | 0.2769937 | 0.5141731
135499/113 | CC | AA | paired | 22 | 0.03243458 | True | 0.3113819 | 0.4315086
135499/113 | CC | BB | control | 6 | 0.2560064 | True | 0.03229894 | 0.03229894
135499/113 | CC | BB | full | 13 | 0.2111319 | True | 0.2863221 | 0.2863221
135499/113 | CC | BB | direct | 22 | 0.03243458 | True | 0.2986958 | 0.5410644
135499/113 | CC | BB | paired | 22 | 0.03243458 | True | 0.1261476 | 0.7901349
135499/113 | CC | matched | control | 6 | 0.2560064 | True | 0.06638999 | 0.06638999
135499/113 | CC | matched | full | 13 | 0.2111319 | True | 0.1481586 | 0.3062444
135499/113 | CC | matched | direct | 22 | 0.03243458 | True | 0.2878447 | 0.5276187
135499/113 | CC | matched | paired | 22 | 0.03243458 | True | 0.2187648 | 0.6108218
135499/113 | both | AA | control | 12 | 0.3362336 | False | -0.07767814 | 0.3904064
135499/113 | both | AA | full | 12 | 0.3362336 | False | -0.1476463 | 0.4680549
135499/113 | both | AA | direct | 22 | 0.03243458 | True | 0.2649629 | 0.4983372
135499/113 | both | AA | paired | 9 | 0.1780341 | True | 0.2826637 | 0.5660423
135499/113 | both | BB | control | 6 | 0.2560064 | True | 0.06610606 | 0.06610606
135499/113 | both | BB | full | 13 | 0.2111319 | True | 0.2928863 | 0.2928863
135499/113 | both | BB | direct | 22 | 0.03243458 | True | 0.2798041 | 0.5204003
135499/113 | both | BB | paired | 22 | 0.03243458 | True | 0.1208352 | 0.7795947
135499/113 | both | matched | control | 6 | 0.2560064 | True | 0.02612494 | 0.02612494
135499/113 | both | matched | full | 13 | 0.2111319 | True | 0.1756175 | 0.3066474
135499/113 | both | matched | direct | 22 | 0.03243458 | True | 0.2723835 | 0.5093687
135499/113 | both | matched | paired | 15 | 0.09599265 | True | 0.1787616 | 0.6498306
135499/114 | NN | AA | control | 13 | 0.3440697 | False | -0.1365591 | 2.927574
135499/114 | NN | AA | full | 25 | 0.1934116 | True | 0.3235132 | 2.880781
135499/114 | NN | AA | direct | 29 | 0.06423592 | True | 0.2683221 | 0.4451377
135499/114 | NN | AA | paired | 29 | 0.06423592 | True | 0.69088 | 1.431875
135499/114 | NN | BB | control | 20 | 0.3147551 | False | -0.03303242 | 2.603354
135499/114 | NN | BB | full | 20 | 0.3147551 | False | -0.1219069 | 2.563074
135499/114 | NN | BB | direct | 29 | 0.06423592 | True | 0.2037311 | 0.4165008
135499/114 | NN | BB | paired | 28 | 0.1442338 | True | 0.1093837 | 0.6479451
135499/114 | NN | matched | control | 13 | 0.3440697 | False | -0.07543356 | 2.756102
135499/114 | NN | matched | full | 14 | 0.2758747 | True | 0.08149571 | 2.641666
135499/114 | NN | matched | direct | 29 | 0.06423592 | True | 0.2360806 | 0.4308192
135499/114 | NN | matched | paired | 28 | 0.1442338 | True | 0.3479844 | 0.9877626
135499/114 | CC | AA | control | 13 | 0.3440697 | False | -0.04576447 | 2.145538
135499/114 | CC | AA | full | 25 | 0.1934116 | True | 1.279334 | 3.219425
135499/114 | CC | AA | direct | 29 | 0.06423592 | True | 0.2771403 | 0.4739536
135499/114 | CC | AA | paired | 29 | 0.06423592 | True | 0.9285052 | 1.572257
135499/114 | CC | BB | control | 20 | 0.3147551 | False | -0.03461226 | 2.165593
135499/114 | CC | BB | full | 25 | 0.1934116 | True | 0.1595882 | 2.358624
135499/114 | CC | BB | direct | 29 | 0.06423592 | True | 0.2176878 | 0.4486917
135499/114 | CC | BB | paired | 28 | 0.1442338 | True | 0.2251043 | 0.6725301
135499/114 | CC | matched | control | 25 | 0.1934116 | True | 0.06606576 | 2.115377
135499/114 | CC | matched | full | 25 | 0.1934116 | True | 0.7194613 | 2.789024
135499/114 | CC | matched | direct | 29 | 0.06423592 | True | 0.2474141 | 0.4613226
135499/114 | CC | matched | paired | 29 | 0.06423592 | True | 0.5508007 | 1.096389
135499/114 | both | AA | control | 13 | 0.3440697 | False | -0.1025254 | 2.536556
135499/114 | both | AA | full | 25 | 0.1934116 | True | 0.8014238 | 3.050103
135499/114 | both | AA | direct | 29 | 0.06423592 | True | 0.2727312 | 0.4595456
135499/114 | both | AA | paired | 29 | 0.06423592 | True | 0.8096926 | 1.502066
135499/114 | both | BB | control | 20 | 0.3147551 | False | -0.08283421 | 2.384473
135499/114 | both | BB | full | 20 | 0.3147551 | False | -0.1760392 | 2.381055
135499/114 | both | BB | direct | 29 | 0.06423592 | True | 0.2131087 | 0.4325963
135499/114 | both | BB | paired | 28 | 0.1442338 | True | 0.167244 | 0.6602376
135499/114 | both | matched | control | 13 | 0.3440697 | False | -0.03487164 | 2.402707
135499/114 | both | matched | full | 25 | 0.1934116 | True | 0.2558394 | 2.570706
135499/114 | both | matched | direct | 29 | 0.06423592 | True | 0.2429199 | 0.4460709
135499/114 | both | matched | paired | 29 | 0.06423592 | True | 0.4348241 | 1.027508
135499/199 | NN | AA | control | 5 | 2.099794 | False | N/A | 3.792931
135499/199 | NN | AA | full | 5 | 2.099794 | False | N/A | 3.807144
135499/199 | NN | AA | direct | 12 | 2.123396 | False | N/A | 0.1516329
135499/199 | NN | AA | paired | 44 | 1.870507 | False | N/A | 0.2541008
135499/199 | NN | BB | control | 5 | 2.099794 | False | N/A | 3.013777
135499/199 | NN | BB | full | 5 | 2.099794 | False | N/A | 2.905271
135499/199 | NN | BB | direct | 12 | 2.123396 | False | N/A | 0.1093876
135499/199 | NN | BB | paired | 2 | 1.906763 | False | N/A | 0.2555512
135499/199 | NN | matched | control | 5 | 2.099794 | False | N/A | 3.403354
135499/199 | NN | matched | full | 5 | 2.099794 | False | N/A | 3.356207
135499/199 | NN | matched | direct | 12 | 2.123396 | False | N/A | 0.1305102
135499/199 | NN | matched | paired | 44 | 1.870507 | False | N/A | 0.2093262
135499/199 | CC | AA | control | 1 | 1.844871 | False | N/A | 3.389372
135499/199 | CC | AA | full | 1 | 1.844871 | False | N/A | 3.363193
135499/199 | CC | AA | direct | 12 | 2.123396 | False | N/A | 0.1561027
135499/199 | CC | AA | paired | 33 | 1.547106 | False | N/A | 0.1301619
135499/199 | CC | BB | control | 1 | 1.844871 | False | N/A | 2.063614
135499/199 | CC | BB | full | 1 | 1.844871 | False | N/A | 2.380268
135499/199 | CC | BB | direct | 12 | 2.123396 | False | N/A | 0.1354482
135499/199 | CC | BB | paired | 7 | 1.794388 | False | N/A | 0.3338295
135499/199 | CC | matched | control | 1 | 1.844871 | False | N/A | 2.726493
135499/199 | CC | matched | full | 1 | 1.844871 | False | N/A | 2.87173
135499/199 | CC | matched | direct | 12 | 2.123396 | False | N/A | 0.1457755
135499/199 | CC | matched | paired | 7 | 1.794388 | False | N/A | 0.1720788
135499/199 | both | AA | control | 1 | 1.844871 | False | N/A | 3.344059
135499/199 | both | AA | full | 1 | 1.844871 | False | N/A | 3.323358
135499/199 | both | AA | direct | 12 | 2.123396 | False | N/A | 0.1538678
135499/199 | both | AA | paired | 43 | 1.796719 | False | N/A | 0.1511606
135499/199 | both | BB | control | 5 | 2.099794 | False | N/A | 2.384098
135499/199 | both | BB | full | 1 | 1.844871 | False | N/A | 2.570543
135499/199 | both | BB | direct | 12 | 2.123396 | False | N/A | 0.1224179
135499/199 | both | BB | paired | 2 | 1.906763 | False | N/A | 0.2916379
135499/199 | both | matched | control | 1 | 1.844871 | False | N/A | 2.815623
135499/199 | both | matched | full | 1 | 1.844871 | False | N/A | 2.94695
135499/199 | both | matched | direct | 12 | 2.123396 | False | N/A | 0.1381428
135499/199 | both | matched | paired | 2 | 1.906763 | False | N/A | 0.1459775
38709/86 | NN | AA | control | none | N/A | False | N/A | -14.94439
38709/86 | NN | AA | full | none | N/A | False | N/A | -15.41242
38709/86 | NN | AA | direct | 1 | 1.036718 | False | N/A | 0.09571745
38709/86 | NN | AA | paired | 35 | 1.399319 | False | N/A | 0.3006767
38709/86 | NN | BB | control | none | N/A | False | N/A | -14.3063
38709/86 | NN | BB | full | none | N/A | False | N/A | -16.39303
38709/86 | NN | BB | direct | 1 | 1.036718 | False | N/A | 0.09379339
38709/86 | NN | BB | paired | none | N/A | False | N/A | -0.9008063
38709/86 | NN | matched | control | none | N/A | False | N/A | -15.45041
38709/86 | NN | matched | full | none | N/A | False | N/A | -16.13483
38709/86 | NN | matched | direct | 1 | 1.036718 | False | N/A | 0.09475542
38709/86 | NN | matched | paired | none | N/A | False | N/A | -0.6844224
38709/86 | CC | AA | control | none | N/A | False | N/A | -23.23918
38709/86 | CC | AA | full | none | N/A | False | N/A | -24.01367
38709/86 | CC | AA | direct | 1 | 1.036718 | False | N/A | 0.07241062
38709/86 | CC | AA | paired | none | N/A | False | N/A | -0.5951088
38709/86 | CC | BB | control | none | N/A | False | N/A | -18.36195
38709/86 | CC | BB | full | none | N/A | False | N/A | -20.73297
38709/86 | CC | BB | direct | 6 | 1.046093 | False | N/A | 0.06771076
38709/86 | CC | BB | paired | none | N/A | False | N/A | -1.560786
38709/86 | CC | matched | control | none | N/A | False | N/A | -21.82496
38709/86 | CC | matched | full | none | N/A | False | N/A | -23.91258
38709/86 | CC | matched | direct | 6 | 1.046093 | False | N/A | 0.06783462
38709/86 | CC | matched | paired | none | N/A | False | N/A | -1.110024
38709/86 | both | AA | control | none | N/A | False | N/A | -19.42877
38709/86 | both | AA | full | none | N/A | False | N/A | -20.13798
38709/86 | both | AA | direct | 1 | 1.036718 | False | N/A | 0.08406403
38709/86 | both | AA | paired | none | N/A | False | N/A | -0.5315736
38709/86 | both | BB | control | none | N/A | False | N/A | -16.33413
38709/86 | both | BB | full | none | N/A | False | N/A | -19.46533
38709/86 | both | BB | direct | 6 | 1.046093 | False | N/A | 0.07861585
38709/86 | both | BB | paired | none | N/A | False | N/A | -1.262873
38709/86 | both | matched | control | none | N/A | False | N/A | -19.1179
38709/86 | both | matched | full | none | N/A | False | N/A | -20.22554
38709/86 | both | matched | direct | 1 | 1.036718 | False | N/A | 0.08111133
38709/86 | both | matched | paired | none | N/A | False | N/A | -0.8972231
38709/167 | NN | AA | control | 44 | 2.485033 | False | N/A | 5.119152
38709/167 | NN | AA | full | 44 | 2.485033 | False | N/A | 3.54175
38709/167 | NN | AA | direct | 44 | 2.485033 | False | N/A | 0.5382625
38709/167 | NN | AA | paired | 35 | 2.253762 | False | N/A | 1.667586
38709/167 | NN | BB | control | none | N/A | False | N/A | -0.2871586
38709/167 | NN | BB | full | none | N/A | False | N/A | -1.505113
38709/167 | NN | BB | direct | 44 | 2.485033 | False | N/A | 0.5020843
38709/167 | NN | BB | paired | 41 | 2.309676 | False | N/A | 1.40043
38709/167 | NN | matched | control | 44 | 2.485033 | False | N/A | 2.415997
38709/167 | NN | matched | full | 44 | 2.485033 | False | N/A | 1.018319
38709/167 | NN | matched | direct | 44 | 2.485033 | False | N/A | 0.5201734
38709/167 | NN | matched | paired | 41 | 2.309676 | False | N/A | 1.354686
38709/167 | CC | AA | control | 44 | 2.485033 | False | N/A | 3.918642
38709/167 | CC | AA | full | 43 | 2.425351 | False | N/A | 2.992726
38709/167 | CC | AA | direct | 44 | 2.485033 | False | N/A | 0.7209248
38709/167 | CC | AA | paired | 40 | 2.253872 | False | N/A | 1.455153
38709/167 | CC | BB | control | none | N/A | False | N/A | -2.309929
38709/167 | CC | BB | full | none | N/A | False | N/A | -3.61468
38709/167 | CC | BB | direct | 42 | 2.366868 | False | N/A | 0.5942538
38709/167 | CC | BB | paired | 40 | 2.253872 | False | N/A | 0.6592662
38709/167 | CC | matched | control | 43 | 2.425351 | False | N/A | 0.7798126
38709/167 | CC | matched | full | none | N/A | False | N/A | -0.3109768
38709/167 | CC | matched | direct | 43 | 2.425351 | False | N/A | 0.6469001
38709/167 | CC | matched | paired | 40 | 2.253872 | False | N/A | 1.057209
38709/167 | both | AA | control | 44 | 2.485033 | False | N/A | 4.518897
38709/167 | both | AA | full | 43 | 2.425351 | False | N/A | 3.222393
38709/167 | both | AA | direct | 44 | 2.485033 | False | N/A | 0.6295936
38709/167 | both | AA | paired | 41 | 2.309676 | False | N/A | 1.327257
38709/167 | both | BB | control | none | N/A | False | N/A | -1.393401
38709/167 | both | BB | full | none | N/A | False | N/A | -2.70181
38709/167 | both | BB | direct | 44 | 2.485033 | False | N/A | 0.5321342
38709/167 | both | BB | paired | 41 | 2.309676 | False | N/A | 0.9298178
38709/167 | both | matched | control | 44 | 2.485033 | False | N/A | 1.562748
38709/167 | both | matched | full | 43 | 2.425351 | False | N/A | 0.2602919
38709/167 | both | matched | direct | 44 | 2.485033 | False | N/A | 0.5808639
38709/167 | both | matched | paired | 41 | 2.309676 | False | N/A | 1.128537
38709/210 | NN | AA | control | 43 | 0.4069732 | False | -1.673884 | 0.8164286
38709/210 | NN | AA | full | 43 | 0.4069732 | False | -0.1395908 | 0.7727518
38709/210 | NN | AA | direct | 10 | 0.01593416 | True | 0.5417737 | 1.585851
38709/210 | NN | AA | paired | 10 | 0.01593416 | True | 1.288367 | 2.753651
38709/210 | NN | BB | control | 43 | 0.4069732 | False | -0.9838438 | 0.130147
38709/210 | NN | BB | full | 4 | 0.07469435 | True | 0.10085 | 0.10085
38709/210 | NN | BB | direct | 10 | 0.01593416 | True | 0.7730131 | 1.416551
38709/210 | NN | BB | paired | 9 | 0.09468791 | True | 0.3535487 | 1.606923
38709/210 | NN | matched | control | 43 | 0.4069732 | False | -1.376823 | 0.4732878
38709/210 | NN | matched | full | 43 | 0.4069732 | False | -0.02787175 | 0.3535478
38709/210 | NN | matched | direct | 10 | 0.01593416 | True | 0.6573934 | 1.501201
38709/210 | NN | matched | paired | 10 | 0.01593416 | True | 0.7847919 | 2.144121
38709/210 | CC | AA | control | 43 | 0.4069732 | False | -2.355662 | 1.417955
38709/210 | CC | AA | full | 44 | 0.4119651 | False | -1.432682 | 1.207228
38709/210 | CC | AA | direct | 10 | 0.01593416 | True | 0.621394 | 1.83398
38709/210 | CC | AA | paired | 10 | 0.01593416 | True | 0.632179 | 2.192028
38709/210 | CC | BB | control | 43 | 0.4069732 | False | -1.783186 | 0.4844152
38709/210 | CC | BB | full | 42 | 0.4175393 | False | -0.580347 | 0.2795083
38709/210 | CC | BB | direct | 10 | 0.01593416 | True | 0.7551823 | 1.69914
38709/210 | CC | BB | paired | 10 | 0.01593416 | True | 0.6071591 | 1.738581
38709/210 | CC | matched | control | 43 | 0.4069732 | False | -2.130597 | 0.9511848
38709/210 | CC | matched | full | 43 | 0.4069732 | False | -1.122792 | 0.6939436
38709/210 | CC | matched | direct | 10 | 0.01593416 | True | 0.6882881 | 1.76656
38709/210 | CC | matched | paired | 10 | 0.01593416 | True | 0.6196691 | 1.965304
38709/210 | both | AA | control | 43 | 0.4069732 | False | -2.014773 | 1.117192
38709/210 | both | AA | full | 43 | 0.4069732 | False | -0.739272 | 0.9431254
38709/210 | both | AA | direct | 10 | 0.01593416 | True | 0.5815838 | 1.709916
38709/210 | both | AA | paired | 10 | 0.01593416 | True | 0.9602729 | 2.472839
38709/210 | both | BB | control | 43 | 0.4069732 | False | -1.383515 | 0.3072811
38709/210 | both | BB | full | 43 | 0.4069732 | False | -0.2043603 | 0.104366
38709/210 | both | BB | direct | 10 | 0.01593416 | True | 0.7640977 | 1.557846
38709/210 | both | BB | paired | 9 | 0.09468791 | True | 0.469141 | 1.661539
38709/210 | both | matched | control | 43 | 0.4069732 | False | -1.75371 | 0.7122363
38709/210 | both | matched | full | 43 | 0.4069732 | False | -0.5928552 | 0.5237457
38709/210 | both | matched | direct | 10 | 0.01593416 | True | 0.6728408 | 1.633881
38709/210 | both | matched | paired | 10 | 0.01593416 | True | 0.7022305 | 2.054713
