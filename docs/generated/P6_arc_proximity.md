# Did the local search include the position closest to the injection?

D-323 · [Saved inputs](../../results/p6/s3_arc_neighborhood_v1.json) · [Design](../research/P6_arc_overlap.md). Smaller template on existing nearby disks only. Distances in arcseconds. Ranks start at one. The nearest point uses simulation truth.

- joint_base includes a closest grid point in 6/6. It ranks first by injected score in 0/6, and by paired change in 2/6. Control and injection share a winning position in 5/6.
- joint includes a closest grid point in 6/6. It ranks first by injected score in 0/6, and by paired change in 2/6. Control and injection share a winning position in 6/6.
- base includes a closest grid point in 6/6. It ranks first by injected score in 0/6, and by paired change in 2/6. Control and injection share a winning position in 5/6.

## Absolute scores

Galaxy | Site | Stream | Arm | Included | Nearest | Distance | Control there | Injected there | Rank | Control winner | Injected winner | Winner distance | Nearest minus best
---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:
135499 | 113 | A | joint_base | True | 113 | +0.05070 | +0.17012 | +0.66579 | 4 | 146 | 146 | +0.12404 | -0.21216
135499 | 113 | A | joint | True | 113 | +0.05070 | +0.17025 | +0.66581 | 4 | 146 | 146 | +0.12404 | -0.21217
135499 | 113 | A | base | True | 113 | +0.05070 | +0.19767 | +0.56551 | 4 | 146 | 146 | +0.12404 | -0.19935
135499 | 114 | A | joint_base | True | 113 | +0.05070 | -0.23284 | -0.05079 | 6 | 146 | 146 | +0.12404 | -0.16017
135499 | 114 | A | joint | True | 113 | +0.05070 | -0.23291 | -0.05089 | 6 | 146 | 146 | +0.12404 | -0.16017
135499 | 114 | A | base | True | 113 | +0.05070 | -0.12175 | +0.02773 | 7 | 146 | 146 | +0.12404 | -0.15776
135499 | 113 | B | joint_base | True | 113 | +0.05070 | -0.84727 | -0.61043 | 13 | 26 | 26 | +0.22213 | -0.92279
135499 | 113 | B | joint | True | 113 | +0.05070 | -0.84717 | -0.61033 | 13 | 26 | 26 | +0.22213 | -0.92271
135499 | 113 | B | base | True | 113 | +0.05070 | -0.72120 | -0.55149 | 13 | 26 | 26 | +0.22213 | -1.01459
135499 | 114 | B | joint_base | True | 113 | +0.05070 | -0.82903 | -0.75718 | 13 | 116 | 116 | +0.36861 | -0.82355
135499 | 114 | B | joint | True | 113 | +0.05070 | -0.82883 | -0.75698 | 13 | 116 | 116 | +0.36861 | -0.82298
135499 | 114 | B | base | True | 113 | +0.05070 | -0.57217 | -0.50468 | 12 | 116 | 116 | +0.36861 | -0.84818
38709 | 210 | A | joint_base | True | 51 | +0.05652 | -4.72469 | -3.07834 | 11 | 180 | 241 | +0.28174 | -3.06467
38709 | 210 | A | joint | True | 51 | +0.05652 | -4.27113 | -2.94252 | 11 | 241 | 241 | +0.28174 | -3.00931
38709 | 210 | A | base | True | 51 | +0.05652 | -3.14123 | -1.74010 | 10 | 180 | 241 | +0.28174 | -2.29300
38709 | 210 | B | joint_base | True | 51 | +0.05652 | -4.91285 | -3.44584 | 10 | 241 | 241 | +0.28174 | -3.37304
38709 | 210 | B | joint | True | 51 | +0.05652 | -3.45385 | -2.37522 | 9 | 210 | 210 | +0.19161 | -3.31546
38709 | 210 | B | base | True | 51 | +0.05652 | -3.08257 | -2.09294 | 9 | 241 | 241 | +0.28174 | -2.74867

## Change from matched control

Uniform is the log mean of exponentiated changes. Mixed uses the normalized control likelihood ratios as weights. The nearest weight is its share of that control sum.

Galaxy | Site | Stream | Arm | Centre | Nearest | Nearest rank | Best | Mean | Uniform | Mixed | Nearest weight
---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:
135499 | 113 | A | joint_base | +0.49567 | +0.49567 | 2 | +0.55658 | +0.27452 | +0.28958 | +0.30621 | +0.07730
135499 | 113 | A | joint | +0.49555 | +0.49555 | 2 | +0.55647 | +0.27447 | +0.28951 | +0.30616 | +0.07731
135499 | 113 | A | base | +0.36784 | +0.36784 | 2 | +0.40302 | +0.15368 | +0.16555 | +0.17609 | +0.07690
135499 | 114 | A | joint_base | +0.17939 | +0.18205 | 1 | +0.18205 | +0.09972 | +0.10124 | +0.10363 | +0.06979
135499 | 114 | A | joint | +0.17934 | +0.18202 | 1 | +0.18202 | +0.09970 | +0.10121 | +0.10361 | +0.06979
135499 | 114 | A | base | +0.14579 | +0.14948 | 1 | +0.14948 | +0.06689 | +0.06842 | +0.07064 | +0.06904
135499 | 113 | B | joint_base | +0.23684 | +0.23684 | 1 | +0.23684 | +0.12558 | +0.12745 | +0.11175 | +0.04278
135499 | 113 | B | joint | +0.23684 | +0.23684 | 1 | +0.23684 | +0.12558 | +0.12745 | +0.11175 | +0.04278
135499 | 113 | B | base | +0.16971 | +0.16971 | 1 | +0.16971 | +0.05901 | +0.06076 | +0.04491 | +0.04186
135499 | 114 | B | joint_base | +0.11599 | +0.07185 | 3 | +0.11709 | +0.02646 | +0.02780 | +0.01894 | +0.04733
135499 | 114 | B | joint | +0.11601 | +0.07186 | 3 | +0.11712 | +0.02647 | +0.02781 | +0.01895 | +0.04733
135499 | 114 | B | base | +0.11303 | +0.06749 | 3 | +0.11697 | +0.02328 | +0.02466 | +0.01525 | +0.04767
38709 | 210 | A | joint_base | +0.51423 | +1.64635 | 2 | +1.87457 | +0.60214 | +0.87042 | +0.20401 | +0.00252
38709 | 210 | A | joint | +0.12427 | +1.32860 | 2 | +1.47207 | +0.37816 | +0.57309 | +0.08285 | +0.00328
38709 | 210 | A | base | +0.30942 | +1.40113 | 2 | +1.58215 | +0.38732 | +0.63037 | +0.14498 | +0.00603
38709 | 210 | B | joint_base | +0.75251 | +1.46701 | 2 | +1.73882 | +0.72687 | +0.88773 | +0.50078 | +0.00390
38709 | 210 | B | joint | +0.10757 | +1.07863 | 2 | +1.29417 | +0.38943 | +0.49367 | +0.16908 | +0.00503
38709 | 210 | B | base | +0.29154 | +0.98962 | 2 | +1.17873 | +0.26967 | +0.40585 | +0.15445 | +0.00798

A score winner inside a previously chosen disk is not a blind localization. Paired differences are unavailable to the detector.
