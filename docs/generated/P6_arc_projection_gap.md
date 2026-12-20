# Does subtraction or weighting limit physical separation?

D-359 · [Archive](../../results/p6/s3_arc_projection_gap_v1.json) · [Method](../research/P6_arc_response.md) · [Rival definitions](P6_arc_separation.md)

Mean fractions of squared full-crop linear separation. Rows reuse selected simulated crops. Projection compares the best linear separation on the used support with the optimum after joint subtraction. Weighting compares that optimum with the actual score. Center wins include the observed offsets. No estimated detection probabilities.

Rival | Omitted pixels | Joint projection | Weighting | Retained | Projection gap larger than weighting | Center wins fixed | Center wins reweighted
---|---:|---:|---:|---:|---:|---:|---:
null | 0.679797 | 0.301071 | 0.0102999 | 0.00883221 | 6/6 | 3/6 | 0/6
nearest | 0.3186 | 0.536153 | 0.0695224 | 0.0757248 | 6/6 | 4/6 | 3/6
peak | 0.365901 | 0.546182 | 0.0500147 | 0.037903 | 6/6 | 1/6 | 1/6
weakest | 0.518375 | 0.38828 | 0.0507951 | 0.04255 | 6/6 | 1/6 | 0/6

## Noise units by site

Source and joint are best linear separations after each subtraction. Smooth and noise are signed contributions, positive toward the known center. Distant rivals stay fixed to the earlier selection.

Galaxy | Stream | Site | Rival | Source | Joint | Actual | Fixed smooth | Fixed noise | Reweighted smooth | Reweighted noise
---|---|---:|---|---:|---:|---:|---:|---:|---:|---:
135499 | A | 113 | null | 1.0003 | 0.60157 | 0.4054 | -2.8733 | 0.091993 | -7.3442 | 0.4439
135499 | A | 113 | nearest | 0.15465 | 0.13305 | 0.090747 | -0.89748 | 1.6113 | -5.9704 | -0.17011
135499 | A | 113 | peak | 0.99895 | 0.71357 | 0.51476 | -0.80472 | -1.5892 | -4.2475 | -0.53925
135499 | A | 113 | weakest | 0.643 | 0.50118 | 0.33845 | -1.3566 | -1.2019 | -3.49 | -0.14664
135499 | A | 114 | null | 1.1211 | 0.61651 | 0.41092 | 0.93219 | 1.0623 | -3.8827 | 1.4033
135499 | A | 114 | nearest | 0.05897 | 0.048221 | 0.033698 | 1.2937 | 0.54433 | 7.5627 | 1.0649
135499 | A | 114 | peak | 1.1575 | 0.93029 | 0.59024 | -3.4423 | -0.79819 | -10.569 | 0.10375
135499 | A | 114 | weakest | 0.95937 | 0.82322 | 0.53614 | -2.2718 | -0.77593 | -9.0698 | 0.20243
135499 | B | 113 | null | 0.95912 | 0.58601 | 0.37619 | -4.9049 | 0.7348 | -9.0856 | -0.28221
135499 | B | 113 | nearest | 0.15565 | 0.13167 | 0.08974 | -0.1114 | -0.48112 | -7.2301 | -0.70707
135499 | B | 113 | peak | 0.6505 | 0.5204 | 0.34027 | -5.3631 | 0.55696 | -8.6757 | -0.39308
135499 | B | 113 | weakest | 0.63988 | 0.49976 | 0.33204 | -3.9657 | 0.32417 | -5.4738 | -0.75719
135499 | B | 114 | null | 1.1691 | 0.64564 | 0.41574 | 1.6092 | 0.37753 | -2.1752 | -0.1972
135499 | B | 114 | nearest | 0.0602 | 0.050795 | 0.034302 | 1.671 | 0.33711 | 9.0248 | 0.81182
135499 | B | 114 | peak | 1.6479 | 1.1677 | 0.6582 | -4.2572 | 1.1273 | -10.853 | -0.039463
135499 | B | 114 | weakest | 0.97335 | 0.84532 | 0.54215 | -2.1046 | 0.7687 | -8.8472 | 0.14462
38709 | A | 210 | null | 2.3686 | 1.604 | 1.177 | -1.2859 | 0.33767 | -3.6139 | -0.13685
38709 | A | 210 | nearest | 0.18614 | 0.15203 | 0.12722 | 0.57979 | -0.23614 | 1.6226 | -0.16133
38709 | A | 210 | peak | 2.6757 | 2.3384 | 1.5994 | -0.25937 | -1.1243 | 0.9546 | -0.73908
38709 | A | 210 | weakest | 1.6262 | 1.4461 | 1.0828 | -0.58111 | -0.15242 | -2.7341 | 0.12202
38709 | B | 210 | null | 1.7535 | 1.1723 | 0.96509 | -0.50056 | 0.74096 | -1.9933 | -0.75603
38709 | B | 210 | nearest | 0.17335 | 0.14501 | 0.12586 | -0.15337 | -0.87393 | -0.73684 | -0.79845
38709 | B | 210 | peak | 1.5226 | 1.189 | 0.92403 | -0.45086 | 0.16009 | -2.4174 | -1.4469
38709 | B | 210 | weakest | 1.5226 | 1.189 | 0.92403 | -0.45086 | 0.16009 | -2.4174 | -1.4469
