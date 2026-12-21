# D-402 · Can visible arcs warn us about misleading halo peaks?

[Protocol](../research/P6_arc_exterior_warning.md) · [Warnings](../../results/p6/s3_arc_exterior_warning_v1.json) · [Measured maps](../../results/p6/s3_arc_source_cubic_v1.json)

Previously selected development disks. The warning marks the single strongest positive predicted disagreement on a disk. It changes no score. A control peak is the largest positive fitted score on a no-halo image. Neither term denotes a calibrated alarm.

Basis | Screen | Control hits | Smooth concordant | Observed concordant | Zero peak flagged | Nearest flagged | Inside winner flagged | Warning rises at nearest
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---:
Native | fail | 0/7 | 5/8 | 6/8 | 0/1 | 0/8 | 0/8 | 5/8
Cubic | fail | 2/7 | 6/8 | 7/8 | 1/1 | 0/8 | 0/8 | 5/8

## Which injected winners could be flagged?

The screen above counts all injected disks. Here the first fraction includes only disks with at least one measured winner within the inherited tolerance. The second is an additional check for any flag within that radius, even away from a winning or nearest trial, across all injected disks.

Basis | Eligible winner flagged | Any flag inside radius
--- | ---: | ---:
Native | 0/3 | 2/8
Cubic | 0/2 | 2/8

## Attribution at unique positive control maxima

Dominance compares absolute magnitudes in signed projection space. The last column counts positive noise contributions at those trials.

Basis | Smooth larger | Smooth positive | Noise positive
--- | ---: | ---: | ---:
Native | 6/7 | 7/7 | 7/7
Cubic | 6/7 | 7/7 | 6/7

## Matched control peaks

Each row uses the indicated basis to choose the trial. Other columns evaluate the other basis at that identical trial. Signed smooth and noise projections add before clipping and squaring. Ranks start at one. Zero maxima have no positive trial. The final columns compare signed order across all trial pairs with ties contributing zero.

Site | Basis | Trial | Score | Smooth | Noise | Other smooth | Other noise | Warning | Rank | Flag | Smooth order | Observed order
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | Native | 1 | 2.268316 | 1.041768 | 1.088169 | 4.828669 | 0.8917373 | 0.3323496 | 6 | 13 | 0.7333333 | 0.7414141
40818/147 | Cubic | 13 | 17.02876 | 4.840587 | 0.9952953 | 0.3172449 | 1.224709 | 0.448577 | 15 | 3 | 0.2525253 | 0.3313131
40818/162 | Native | 18 | 54.1124 | 9.767013 | 0.6361013 | 12.31679 | 0.6621174 | 0.1301135 | 31 | 28 | -0.2464646 | -0.1979798
40818/162 | Cubic | 18 | 84.22601 | 12.31679 | 0.6621174 | 9.767013 | 0.6361013 | 0.1951296 | 17 | 1 | 0.2767677 | 0.2666667
135499/113 | Native | 6 | 1.579456 | 0.9527365 | 0.8245963 | 0.7185725 | 0.9729353 | 0.1412721 | 6 | 13 | -0.1252525 | 0.2505051
135499/113 | Cubic | 6 | 1.430599 | 0.7185725 | 0.9729353 | 0.9527365 | 0.8245963 | 0.08438509 | 26 | 20 | -0.1191919 | 0.04848485
135499/114 | Native | 15 | 13.90369 | 4.211914 | 1.061357 | 3.631021 | 1.246384 | 0.2037753 | 4 | 22 | 0.4121212 | 0.5474747
135499/114 | Cubic | 15 | 11.89454 | 3.631021 | 1.246384 | 4.211914 | 1.061357 | 0.156033 | 1 | 15 | 0.2 | 0.3939394
135499/199 | Native | 5 | 4.240194 | 2.878401 | 0.03370999 | 2.53935 | 0.01559065 | 0.08129523 | 14 | 39 | 0.2747475 | 0.3010101
135499/199 | Cubic | 5 | 3.263861 | 2.53935 | 0.01559065 | 2.878401 | 0.03370999 | 0.2511173 | 1 | 5 | 0.06666667 | 0.2989899
38709/86 | Native | none | 0 | N/A | N/A | N/A | N/A | N/A | N/A | none | 0.1313131 | 0.1535354
38709/86 | Cubic | none | 0 | N/A | N/A | N/A | N/A | N/A | N/A | 33 | 0.1171717 | 0.1373737
38709/167 | Native | 44 | 7.333378 | 3.466109 | 0.363611 | 2.044962 | 0.538246 | 0.05155339 | 32 | 19 | -0.189899 | -0.1878788
38709/167 | Cubic | 43 | 5.059761 | 2.696525 | 0.4845943 | 2.628001 | 0.296877 | -0.4558337 | 45 | 12 | -0.3191919 | -0.3191919
38709/210 | Native | 38 | 0.4162377 | 0.8577302 | 0.05467071 | -0.08287718 | 0.1701708 | 0.5561193 | 3 | 44 | 0.8848485 | 0.6020202
38709/210 | Cubic | 37 | 0.0345408 | 0.3443755 | -0.08154172 | 0.9575739 | -0.2787687 | -0.1545803 | 20 | none | 0.3535354 | 0.4686869

## Injection checks

Winner ties are listed together. Warning values are signed and use the nearest trial in each image. A positive change would reduce that signed paired contrast under subtraction. No subtraction or automatic rejection took place.

Site | Nearby | Basis | Nearest | Winners | Flag | Control warning | Injected warning | Change | Inside veto
--- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | Native | 3 | 40 | 6 | 0.1432493 | -0.08180233 | -0.2250516 | False
40818/147 | False | Cubic | 3 | 33 | 6 | 0.5386819 | 0.08128441 | -0.4573975 | False
40818/162 | False | Native | 6 | 11 | 35 | 0.08074022 | 0.1656382 | 0.08489799 | False
40818/162 | False | Cubic | 6 | 11 | 1 | 0.2289395 | 0.2311471 | 0.002207551 | False
135499/113 | True | Native | 22 | 13 | 4 | 0.08895769 | 0.1050328 | 0.01607512 | False
135499/113 | True | Cubic | 22 | 13 | 20 | 0.1641676 | 0.1916121 | 0.02744457 | False
135499/114 | True | Native | 30 | 14 | 29 | 0.08785843 | 0.1211721 | 0.03331368 | False
135499/114 | True | Cubic | 30 | 21 | 0 | -0.08772103 | 0.05643564 | 0.1441567 | False
135499/199 | False | Native | 33 | 5 | 39 | 0.002765433 | -0.04067896 | -0.04344439 | False
135499/199 | False | Cubic | 33 | 5 | 5 | 0.1115474 | 0.1089742 | -0.002573163 | False
38709/86 | False | Native | 1 | 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44 | 33 | -0.1703532 | 0.03647044 | 0.2068237 | False
38709/86 | False | Cubic | 1 | 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44 | 33 | -0.1272599 | -0.07861022 | 0.04864968 | False
38709/167 | False | Native | 6 | 44 | 19 | 0.173401 | 0.1676452 | -0.00575584 | False
38709/167 | False | Cubic | 6 | 43 | 12 | -0.09507509 | -0.06573558 | 0.02933952 | False
38709/210 | True | Native | 10 | 22 | 38 | -0.4330928 | -0.08700679 | 0.346086 | False
38709/210 | True | Cubic | 10 | 44 | none | -0.2493632 | -0.2676984 | -0.01833516 | False

## Additional check after the screen

A single increasing cutoff needs the lowest warning at a positive control peak to exceed the highest at a protected nearest trial. Gap is lowest minus highest. The control set is unchanged in both rows. No cutoff was selected.

Basis | Protected trials | Control site | Lowest peak warning | Injected site | Highest nearest warning | Gap
--- | --- | --- | ---: | --- | ---: | ---:
Native | All | 38709/167 | 0.05155339 | 38709/167 | 0.1676452 | -0.1160918
Native | Nearby | 38709/167 | 0.05155339 | 135499/114 | 0.1211721 | -0.06961871
Cubic | All | 38709/167 | -0.4558337 | 40818/162 | 0.2311471 | -0.6869808
Cubic | Nearby | 38709/167 | -0.4558337 | 135499/113 | 0.1916121 | -0.6474459
