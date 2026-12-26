# D-416 · Does freezing the original fit recover the location?

[Protocol](../research/P6_arc_lens_freeze.md) · [Projections](P6_arc_lens_cross.md)

Development diagnostics. C uses the control fit and I the injected fit. First letter supplies the predicted light, second the whole filter. II is original. HC and HI score isolated halo light under each filter. The hidden measurement is clean. These comparisons share galaxies and exposures.


## Location outcomes

Count directions except Repeat, which counts disks winning nearest on both pairs. Clear requires a nearest win higher than the full control maximum and zero. Each gain or loss concerns a nearest win relative to II or relative to the direct map H with the same filter. No calibrated alarm applied.

Group | Map | Nearest | Repeat | Regional | Clear | Gain vs II | Loss vs II | Gain vs H | Loss vs H
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | II | 0/16 | 0/8 | 3/16 | 0/16 | 0/16 | 0/16 | 0/16 | 5/16
All | CI | 0/16 | 0/8 | 3/16 | 0/16 | 0/16 | 0/16 | 0/16 | 5/16
All | IC | 0/16 | 0/8 | 3/16 | 0/16 | 0/16 | 0/16 | 0/16 | 5/16
All | CC | 0/16 | 0/8 | 3/16 | 0/16 | 0/16 | 0/16 | 0/16 | 5/16
All | HC | 5/16 | 2/8 | 6/16 | N/A | 5/16 | 0/16 | N/A | N/A
All | HI | 5/16 | 2/8 | 6/16 | N/A | 5/16 | 0/16 | N/A | N/A
Nearby | II | 0/6 | 0/3 | 3/6 | 0/6 | 0/6 | 0/6 | 0/6 | 4/6
Nearby | CI | 0/6 | 0/3 | 3/6 | 0/6 | 0/6 | 0/6 | 0/6 | 4/6
Nearby | IC | 0/6 | 0/3 | 3/6 | 0/6 | 0/6 | 0/6 | 0/6 | 4/6
Nearby | CC | 0/6 | 0/3 | 3/6 | 0/6 | 0/6 | 0/6 | 0/6 | 4/6
Nearby | HC | 4/6 | 2/3 | 6/6 | N/A | 4/6 | 0/6 | N/A | N/A
Nearby | HI | 4/6 | 2/3 | 6/6 | N/A | 4/6 | 0/6 | N/A | N/A

## Margins

Nearest versus strongest rival including zero. Average pairs per disk, disks per galaxy, galaxies equally. Smooth compares target and original direct rival. Subtract switch cost to obtain the difference from H. Directions within 1e-7 absolute or relative tolerance of II are unresolved.

Group | Omit | Map | Gap | Change vs II | Direction | Smooth | Cost | Change vs H
--- | --- | --- | --- | --- | --- | --- | --- | ---
All | None | II | -10.87501 | 0 | unresolved | -3.706497 | 7.034836 | -10.74133
All | None | CI | -10.98641 | -0.1114008 | down | -3.664591 | 7.188142 | -10.85273
All | None | IC | -10.24928 | 0.6257277 | up | -4.04983 | 6.051617 | -10.10145
All | None | CC | -10.34819 | 0.5268166 | up | -3.891305 | 6.309054 | -10.20036
All | None | HC | -0.1478349 | 10.72718 | up | N/A | N/A | N/A
All | None | HI | -0.1336777 | 10.74133 | up | N/A | N/A | N/A
All | 135499 | II | -15.57404 | 0 | unresolved | -5.449007 | 9.926975 | -15.37598
All | 135499 | CI | -15.72127 | -0.1472365 | down | -5.395504 | 10.12771 | -15.52322
All | 135499 | IC | -14.63131 | 0.9427262 | up | -5.958379 | 8.453633 | -14.41201
All | 135499 | CC | -14.76838 | 0.8056591 | up | -5.727532 | 8.821548 | -14.54908
All | 135499 | HC | -0.219299 | 15.35474 | up | N/A | N/A | N/A
All | 135499 | HI | -0.1980566 | 15.37598 | up | N/A | N/A | N/A
All | 38709 | II | -5.838043 | 0 | unresolved | -0.3158013 | 5.461469 | -5.777271
All | 38709 | CI | -6.081327 | -0.2432842 | down | -0.2781667 | 5.742388 | -6.020555
All | 38709 | IC | -5.296506 | 0.5415365 | up | -0.3114864 | 4.911132 | -5.222619
All | 38709 | CC | -5.478436 | 0.3596063 | up | -0.07373811 | 5.330811 | -5.404549
All | 38709 | HC | -0.07388754 | 5.764155 | up | N/A | N/A | N/A
All | 38709 | HI | -0.06077212 | 5.777271 | up | N/A | N/A | N/A
All | 40818 | II | -11.21295 | 0 | unresolved | -5.354682 | 5.716064 | -11.07075
All | 40818 | CI | -11.15663 | 0.05631838 | up | -5.320102 | 5.694325 | -11.01443
All | 40818 | IC | -10.82003 | 0.3929206 | up | -5.879625 | 4.790086 | -10.66971
All | 40818 | CC | -10.79777 | 0.4151846 | up | -5.872643 | 4.774804 | -10.64745
All | 40818 | HC | -0.1503182 | 11.06263 | up | N/A | N/A | N/A
All | 40818 | HI | -0.1422044 | 11.07075 | up | N/A | N/A | N/A
Nearby | None | II | -1.152283 | 0 | unresolved | 0.1820326 | 1.35923 | -1.177198
Nearby | None | CI | -1.216219 | -0.06393569 | down | 0.1668022 | 1.407935 | -1.241133
Nearby | None | IC | -1.128342 | 0.02394122 | up | 0.2469168 | 1.401429 | -1.154512
Nearby | None | CC | -1.185708 | -0.03342454 | down | 0.2310449 | 1.442923 | -1.211878
Nearby | None | HC | 0.02617034 | 1.178453 | up | N/A | N/A | N/A
Nearby | None | HI | 0.02491445 | 1.177198 | up | N/A | N/A | N/A
Nearby | 135499 | II | -1.172217 | 0 | unresolved | 0.047633 | 1.273209 | -1.225576
Nearby | 135499 | CI | -1.184244 | -0.01202694 | down | 0.05545253 | 1.293055 | -1.237603
Nearby | 135499 | IC | -1.064528 | 0.1076887 | up | 0.1118192 | 1.232556 | -1.120737
Nearby | 135499 | CC | -1.087529 | 0.0846877 | up | 0.1231906 | 1.266929 | -1.143738
Nearby | 135499 | HC | 0.05620858 | 1.228426 | up | N/A | N/A | N/A
Nearby | 135499 | HI | 0.05335871 | 1.225576 | up | N/A | N/A | N/A
Nearby | 38709 | II | -1.132349 | 0 | unresolved | 0.3164321 | 1.445251 | -1.128819
Nearby | 38709 | CI | -1.248194 | -0.1158444 | down | 0.2781518 | 1.522815 | -1.244664
Nearby | 38709 | IC | -1.192155 | -0.0598063 | down | 0.3820144 | 1.570302 | -1.188287
Nearby | 38709 | CC | -1.283886 | -0.1515368 | down | 0.3388991 | 1.618917 | -1.280018
Nearby | 38709 | HC | -0.003867896 | 1.128481 | up | N/A | N/A | N/A
Nearby | 38709 | HI | -0.003529814 | 1.128819 | up | N/A | N/A | N/A

## Every direction

Indices start at zero. Offsets are in arcseconds for unique positive leaders. Zero is a rival, none means no positive leader. The full maps share the no-halo control maximum. Direct maps have no control comparison.

Site | Nearby | Pair | Target | Map | Leader | Offset | Rivals | Gap | Nearest | Regional | Control max | Clear | Smooth | Cost
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | A | 3 | II | 40 | 0.787756 | 40 | -10.99901 | False | False | 2.882462 | False | -5.122947 | 5.791716
40818/147 | False | A | 3 | CI | 40 | 0.787756 | 40 | -11.78734 | False | False | 2.882462 | False | -4.851107 | 6.851877
40818/147 | False | A | 3 | IC | 1 | 0.3228957 | 1 | -8.406676 | False | False | 2.882462 | False | -3.24817 | 4.995064
40818/147 | False | A | 3 | CC | 1 | 0.3228957 | 1 | -8.684086 | False | False | 2.882462 | False | -1.629146 | 6.891498
40818/147 | False | A | 3 | HC | 20 | 0.5754787 | 20 | -0.1634417 | False | False | N/A | N/A | N/A | N/A
40818/147 | False | A | 3 | HI | 21 | 0.5520966 | 21 | -0.08435119 | False | False | N/A | N/A | N/A | N/A
40818/147 | False | B | 3 | II | 33 | 0.727238 | 33 | -10.76432 | False | False | 8.186908 | False | -4.886155 | 5.80831
40818/147 | False | B | 3 | CI | 40 | 0.787756 | 40 | -11.94126 | False | False | 8.186908 | False | -5.176112 | 6.695288
40818/147 | False | B | 3 | IC | 33 | 0.727238 | 33 | -8.877608 | False | False | 8.186908 | False | -5.342869 | 3.455345
40818/147 | False | B | 3 | CC | 40 | 0.787756 | 40 | -10.09939 | False | False | 8.186908 | False | -5.292754 | 4.727242
40818/147 | False | B | 3 | HC | 13 | 0.5015238 | 13 | -0.07939352 | False | False | N/A | N/A | N/A | N/A
40818/147 | False | B | 3 | HI | 21 | 0.5520966 | 21 | -0.06985628 | False | False | N/A | N/A | N/A | N/A
40818/162 | False | A | 6 | II | 11 | 1.99621 | 11 | -9.387497 | False | False | 10.34271 | False | 4.543601 | 13.78224
40818/162 | False | A | 6 | CI | 11 | 1.99621 | 11 | -9.32187 | False | False | 10.34271 | False | 4.588559 | 13.76157
40818/162 | False | A | 6 | IC | 11 | 1.99621 | 11 | -9.386597 | False | False | 10.34271 | False | 4.167352 | 13.40065
40818/162 | False | A | 6 | CC | 11 | 1.99621 | 11 | -9.338114 | False | False | 10.34271 | False | 4.190359 | 13.37518
40818/162 | False | A | 6 | HC | 29 | 1.855219 | 29 | -0.1532948 | False | False | N/A | N/A | N/A | N/A
40818/162 | False | A | 6 | HI | 29 | 1.855219 | 29 | -0.1488607 | False | False | N/A | N/A | N/A | N/A
40818/162 | False | B | 6 | II | 11 | 1.99621 | 11 | -9.645688 | False | False | 10.11005 | False | 3.824997 | 13.30726
40818/162 | False | B | 6 | CI | 11 | 1.99621 | 11 | -9.533417 | False | False | 10.11005 | False | 4.024386 | 13.39437
40818/162 | False | B | 6 | IC | 11 | 1.99621 | 11 | -9.760273 | False | False | 10.11005 | False | 2.862725 | 12.44765
40818/162 | False | B | 6 | CC | 11 | 1.99621 | 11 | -9.674609 | False | False | 10.11005 | False | 3.017034 | 12.5163
40818/162 | False | B | 6 | HC | 29 | 1.855219 | 29 | -0.1753435 | False | False | N/A | N/A | N/A | N/A
40818/162 | False | B | 6 | HI | 29 | 1.855219 | 29 | -0.1634289 | False | False | N/A | N/A | N/A | N/A
135499/113 | True | A | 22 | II | 12 | 0.3362336 | 12 | -1.028722 | False | False | 0.5163709 | False | -0.1643746 | 0.8845171
135499/113 | True | A | 22 | CI | 12 | 0.3362336 | 12 | -1.056551 | False | False | 0.5163709 | False | -0.1262525 | 0.9504678
135499/113 | True | A | 22 | IC | 12 | 0.3362336 | 12 | -1.113801 | False | False | 0.5163709 | False | -0.2401657 | 0.8907749
135499/113 | True | A | 22 | CC | 12 | 0.3362336 | 12 | -1.166778 | False | False | 0.5163709 | False | -0.2182293 | 0.9656875
135499/113 | True | A | 22 | HC | 22 | 0.03243458 | 21 | 0.01713931 | True | True | N/A | N/A | N/A | N/A
135499/113 | True | A | 22 | HI | 22 | 0.03243458 | 21 | 0.02016981 | True | True | N/A | N/A | N/A | N/A
135499/113 | True | B | 22 | II | 13 | 0.2111319 | 13 | -0.5182752 | False | True | 0.03229894 | False | -0.1165593 | 0.4232614
135499/113 | True | B | 22 | CI | 13 | 0.2111319 | 13 | -0.9254057 | False | True | 0.03229894 | False | -0.2601912 | 0.68676
135499/113 | True | B | 22 | IC | 18 | 0.2284108 | 18 | -0.312668 | False | True | 0.03229894 | False | -0.03622966 | 0.2987202
135499/113 | True | B | 22 | CC | 13 | 0.2111319 | 13 | -0.6891052 | False | True | 0.03229894 | False | -0.1736618 | 0.5377252
135499/113 | True | B | 22 | HC | 22 | 0.03243458 | 21 | 0.02228186 | True | True | N/A | N/A | N/A | N/A
135499/113 | True | B | 22 | HI | 22 | 0.03243458 | 21 | 0.02154546 | True | True | N/A | N/A | N/A | N/A
135499/114 | True | A | 30 | II | 25 | 0.1934116 | 25 | -1.262135 | False | True | 2.145538 | False | 0.8777691 | 2.113156
135499/114 | True | A | 30 | CI | 25 | 0.1934116 | 25 | -1.311749 | False | True | 2.145538 | False | 0.8816969 | 2.166697
135499/114 | True | A | 30 | IC | 25 | 0.1934116 | 25 | -1.463563 | False | True | 2.145538 | False | 0.9449065 | 2.380956
135499/114 | True | A | 30 | CC | 25 | 0.1934116 | 25 | -1.479891 | False | True | 2.145538 | False | 0.9389574 | 2.391335
135499/114 | True | A | 30 | HC | 29 | 0.06423592 | 29 | -0.02751367 | False | True | N/A | N/A | N/A | N/A
135499/114 | True | A | 30 | HI | 29 | 0.06423592 | 29 | -0.02674857 | False | True | N/A | N/A | N/A | N/A
135499/114 | True | B | 30 | II | 25 | 0.1934116 | 25 | -1.720264 | False | True | 2.165593 | False | 0.6688933 | 2.360071
135499/114 | True | B | 30 | CI | 25 | 0.1934116 | 25 | -1.699069 | False | True | 2.165593 | False | 0.6173539 | 2.287337
135499/114 | True | B | 30 | IC | 25 | 0.1934116 | 25 | -1.878589 | False | True | 2.165593 | False | 0.8595464 | 2.710756
135499/114 | True | B | 30 | CC | 25 | 0.1934116 | 25 | -1.79977 | False | True | 2.165593 | False | 0.8085303 | 2.580921
135499/114 | True | B | 30 | HC | 29 | 0.06423592 | 29 | -0.02737909 | False | True | N/A | N/A | N/A | N/A
135499/114 | True | B | 30 | HI | 29 | 0.06423592 | 29 | -0.02908597 | False | True | N/A | N/A | N/A | N/A
135499/199 | False | A | 33 | II | 1 | 1.844871 | 1 | -2.20719 | False | False | 3.389372 | False | -1.29271 | 0.9062613
135499/199 | False | A | 33 | CI | 1 | 1.844871 | 1 | -2.13703 | False | False | 3.389372 | False | -1.298957 | 0.8298544
135499/199 | False | A | 33 | IC | 1 | 1.844871 | 1 | -2.272159 | False | False | 3.389372 | False | -1.309802 | 0.9549093
135499/199 | False | A | 33 | CC | 1 | 1.844871 | 1 | -2.201444 | False | False | 3.389372 | False | -1.315463 | 0.8785336
135499/199 | False | A | 33 | HC | 12 | 2.123396 | 12 | -0.007447668 | False | False | N/A | N/A | N/A | N/A
135499/199 | False | A | 33 | HI | 12 | 2.123396 | 12 | -0.008218243 | False | False | N/A | N/A | N/A | N/A
135499/199 | False | B | 33 | II | 1 | 1.844871 | 1 | -2.125146 | False | False | 2.063614 | False | -1.301877 | 0.8160867
135499/199 | False | B | 33 | CI | 1 | 1.844871 | 1 | -1.970303 | False | False | 2.063614 | False | -1.03024 | 0.9328806
135499/199 | False | B | 33 | IC | 1 | 1.844871 | 1 | -1.870567 | False | False | 2.063614 | False | -1.61465 | 0.2493959
135499/199 | False | B | 33 | CC | 1 | 1.844871 | 1 | -1.709953 | False | False | 2.063614 | False | -1.35323 | 0.350202
135499/199 | False | B | 33 | HC | 12 | 2.123396 | 12 | -0.006521074 | False | False | N/A | N/A | N/A | N/A
135499/199 | False | B | 33 | HI | 12 | 2.123396 | 12 | -0.00718234 | False | False | N/A | N/A | N/A | N/A
38709/86 | False | A | 1 | II | none | N/A | zero | -24.86353 | False | False | 0 | False | -0.8543113 | 24.01367
38709/86 | False | A | 1 | CI | none | N/A | zero | -24.53387 | False | False | 0 | False | -0.8050569 | 23.73326
38709/86 | False | A | 1 | IC | none | N/A | zero | -24.44277 | False | False | 0 | False | -1.05415 | 23.3893
38709/86 | False | A | 1 | CC | none | N/A | zero | -24.21802 | False | False | 0 | False | -1.029243 | 23.18945
38709/86 | False | A | 1 | HC | 1 | 1.036718 | 6 | 0.0006705593 | True | False | N/A | N/A | N/A | N/A
38709/86 | False | A | 1 | HI | 1 | 1.036718 | 6 | 0.004452141 | True | False | N/A | N/A | N/A | N/A
38709/86 | False | B | 1 | II | none | N/A | zero | -26.02565 | False | False | 0 | False | -2.208971 | 23.81149
38709/86 | False | B | 1 | CI | none | N/A | zero | -25.88856 | False | False | 0 | False | -2.197328 | 23.68605
38709/86 | False | B | 1 | IC | none | N/A | zero | -24.37497 | False | False | 0 | False | -2.145448 | 22.22239
38709/86 | False | B | 1 | CC | none | N/A | zero | -24.33292 | False | False | 0 | False | -2.150005 | 22.17578
38709/86 | False | B | 1 | HC | 6 | 1.046093 | 6 | -0.007131589 | False | False | N/A | N/A | N/A | N/A
38709/86 | False | B | 1 | HI | 6 | 1.046093 | 6 | -0.005186909 | False | False | N/A | N/A | N/A | N/A
38709/167 | False | A | 6 | II | 43 | 2.425351 | 43 | -33.75391 | False | False | 3.918642 | False | -31.21512 | 1.605833
38709/167 | False | A | 6 | CI | 43 | 2.425351 | 43 | -33.53351 | False | False | 3.918642 | False | -31.03101 | 1.569535
38709/167 | False | A | 6 | IC | 44 | 2.485033 | 44 | -33.40909 | False | False | 3.918642 | False | -32.39072 | 0
38709/167 | False | A | 6 | CC | 44 | 2.485033 | 44 | -33.441 | False | False | 3.918642 | False | -32.42263 | 0
38709/167 | False | A | 6 | HC | 44 | 2.485033 | 44 | -1.018372 | False | False | N/A | N/A | N/A | N/A
38709/167 | False | A | 6 | HI | 44 | 2.485033 | 44 | -0.9329587 | False | False | N/A | N/A | N/A | N/A
38709/167 | False | B | 6 | II | none | N/A | zero | -38.70615 | False | False | 0 | False | -28.74419 | 9.112004
38709/167 | False | B | 6 | CI | none | N/A | zero | -38.45505 | False | False | 0 | False | -28.70214 | 8.902948
38709/167 | False | B | 6 | IC | none | N/A | zero | -36.57312 | False | False | 0 | False | -33.79243 | 1.918732
38709/167 | False | B | 6 | CC | none | N/A | zero | -36.35925 | False | False | 0 | False | -33.80313 | 1.694159
38709/167 | False | B | 6 | HC | 43 | 2.425351 | 43 | -0.8619626 | False | False | N/A | N/A | N/A | N/A
38709/167 | False | B | 6 | HI | 42 | 2.366868 | 42 | -0.849957 | False | False | N/A | N/A | N/A | N/A
38709/210 | True | A | 10 | II | 44 | 0.4119651 | 44 | -1.432682 | False | False | 1.417955 | False | 0.08842908 | 1.567114
38709/210 | True | A | 10 | CI | 44 | 0.4119651 | 44 | -1.43177 | False | False | 1.417955 | False | 0.09661021 | 1.574383
38709/210 | True | A | 10 | IC | 44 | 0.4119651 | 44 | -1.561275 | False | False | 1.417955 | False | 0.1007637 | 1.710486
38709/210 | True | A | 10 | CC | 44 | 0.4119651 | 44 | -1.526132 | False | False | 1.417955 | False | 0.1063866 | 1.680967
38709/210 | True | A | 10 | HC | 10 | 0.01593416 | 9 | 0.04844792 | True | True | N/A | N/A | N/A | N/A
38709/210 | True | A | 10 | HI | 10 | 0.01593416 | 9 | 0.04600277 | True | True | N/A | N/A | N/A | N/A
38709/210 | True | B | 10 | II | 42 | 0.4175393 | 42 | -0.911752 | False | False | 0.4844152 | False | 0.006836917 | 0.9793036
38709/210 | True | B | 10 | CI | 42 | 0.4175393 | 42 | -0.9367181 | False | False | 0.4844152 | False | 0.01429485 | 1.011728
38709/210 | True | B | 10 | IC | 43 | 0.4069732 | 43 | -0.5677823 | False | False | 0.4844152 | False | 0.1228747 | 0.7546262
38709/210 | True | B | 10 | CC | none | N/A | zero | -0.6489265 | False | False | 0.4844152 | False | 0.1399946 | 0.8528903
38709/210 | True | B | 10 | HC | 10 | 0.01593416 | 9 | 0.06396924 | True | True | N/A | N/A | N/A | N/A
38709/210 | True | B | 10 | HI | 10 | 0.01593416 | 11 | 0.06071465 | True | True | N/A | N/A | N/A | N/A
