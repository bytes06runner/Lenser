# D-433 · Reciprocal exterior prediction

[Protocol](../research/P6_arc_detail.md) · [Audit](../audits/P6_arc_detail_review.md)

Development simulations only. Native is the fold-specific conditional baseline. No original search pixels were scored. A and B are repeated noise pairs on the same galaxies. The two directions share their base fit.

## Coverage

Matched draws require adequate overlap in both directions of both scenes. Minimum is the smallest fraction of supported pixels in any view. The strip axis is an index from zero. RMS is the prior before blur.

Galaxy | Disk | Axis | F | Positive side | Negative side | Length (arcsec) | RMS (counts) | Matched draws | Minimum | Pass
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
38709 | 86 | 15 | 1693 | 42 | 42 | 0.04 | 31.96785629 | 3/4 | 0.1904761905 | True
38709 | 167 | 101 | 1653 | 42 | 42 | 0.04 | 31.96785629 | 0/4 | 0 | False
38709 | 210 | 65 | 1671 | 45 | 45 | 0.04 | 31.96785629 | 3/4 | 0.1111111111 | True
40818 | 147 | 29 | 1650 | 43 | 43 | 0.04 | 31.96785629 | 4/4 | 0.5348837209 | True
40818 | 162 | 73 | 1661 | 45 | 45 | 0.04 | 31.96785629 | 4/4 | 0.6666666667 | True
135499 | 113 | 15 | 1694 | 42 | 42 | 0.04 | 31.96785629 | 4/4 | 0.8333333333 | True
135499 | 114 | 22 | 1671 | 41 | 41 | 0.04 | 31.96785629 | 4/4 | 0.8048780488 | True
135499 | 199 | 52 | 1665 | 45 | 45 | 0.04 | 31.96785629 | 4/4 | 0.3555555556 | True

7/8 disks pass. 26/32 matched draws qualify. 64 fits, 128 directional folds, 5520 pixel evaluations. Repeated pixels are dependent.

## Detail flexibility

Mean retained columns per view and incremental effective degrees of freedom across scenes and draws. Same marginal detail covariance in both arms.

Galaxy | Disk | Rank | Native | Unshared | Shared
--- | --- | --- | --- | --- | ---
38709 | 86 | 76.5 | 0 | 0.06949391071 | 0.04182673557
38709 | 167 | 70.25 | 0 | 0.3336363228 | 0.3219723927
38709 | 210 | 74.875 | 0 | 0.1374381995 | 0.05688580503
40818 | 147 | 61 | 0 | 4.31145375 | 4.268185977
40818 | 162 | 74.25 | 0 | 0.4909649018 | 0.160329732
135499 | 113 | 61.875 | 0 | 1.151646378 | 0.4349276957
135499 | 114 | 54.25 | 0 | 1.47024106 | 0.6474307588
135499 | 199 | 56 | 0 | 1.346500426 | 0.9830500307

## Fold scores

Draw averages on all validation pixels. MSE in counts squared, joint negative log density (NLL) in nats per pixel. Lower is better for both. The direction names the donor first.

Galaxy | Disk | Scene | Direction | Native MSE | Native NLL | Unshared MSE | Unshared NLL | Shared MSE | Shared NLL
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
38709 | 86 | Control | Positive to negative | 13111403.03 | 7.914745889 | 13101740.36 | 7.911822176 | 13102621.2 | 7.914408144
38709 | 86 | Control | Negative to positive | 971333.148 | 7.007357941 | 972004.71 | 7.004609672 | 971917.5028 | 7.007195639
38709 | 86 | Injection | Positive to negative | 7902006.881 | 7.570988913 | 7896537.375 | 7.570048432 | 7896942.385 | 7.570542205
38709 | 86 | Injection | Negative to positive | 1255926.977 | 6.815890267 | 1256675.622 | 6.815159517 | 1256581.91 | 6.815653289
38709 | 167 | Control | Positive to negative | 36720339.16 | 56.22287879 | 36736269.57 | 56.08160718 | 36735691.74 | 56.08243499
38709 | 167 | Control | Negative to positive | 4585797.563 | 11.24232347 | 4611379.452 | 11.22854779 | 4610590.875 | 11.22937559
38709 | 167 | Injection | Positive to negative | 36711818.15 | 71.15518036 | 36702655.56 | 70.50784531 | 36701965.99 | 70.51476613
38709 | 167 | Injection | Negative to positive | 5732023.061 | 16.95315599 | 5738521.106 | 16.56231189 | 5738795.154 | 16.5692327
38709 | 210 | Control | Positive to negative | 145709776.1 | 575.6525964 | 145611669.9 | 563.3088754 | 145668052.7 | 575.1456195
38709 | 210 | Control | Negative to positive | 469806195.3 | 607.3946654 | 469686997.8 | 595.0176987 | 469800835.4 | 606.8544428
38709 | 210 | Injection | Positive to negative | 124587402.1 | 292.1629149 | 124488214.2 | 290.6466597 | 124536933.1 | 291.8922765
38709 | 210 | Injection | Negative to positive | 412176622.9 | 324.3540613 | 412071507.2 | 322.8042602 | 412157105 | 324.0498769
40818 | 147 | Control | Positive to negative | 21686040.76 | 3909.254897 | 27121032.77 | 1743.228048 | 27091028.61 | 1762.939896
40818 | 147 | Control | Negative to positive | 41308528.03 | 7976.148585 | 30899464.88 | 4271.332369 | 30507304.63 | 4291.044218
40818 | 147 | Injection | Positive to negative | 21678591.66 | 3944.861413 | 27076507.41 | 1752.872004 | 27098251.48 | 1771.038533
40818 | 147 | Injection | Negative to positive | 41933078.6 | 8012.367514 | 31237848.58 | 4286.984081 | 30819448.45 | 4305.150611
40818 | 162 | Control | Positive to negative | 7572125.747 | 14.94261778 | 7573062.257 | 14.76398798 | 7573643.375 | 14.92465051
40818 | 162 | Control | Negative to positive | 3353644.245 | 12.73545248 | 3339379.92 | 12.56424384 | 3357813.282 | 12.72490637
40818 | 162 | Injection | Positive to negative | 6992440.032 | 19.03825494 | 6994570.471 | 18.5428128 | 6992556.922 | 19.01777592
40818 | 162 | Injection | Negative to positive | 3874424.99 | 16.96113959 | 3861548.646 | 16.47295757 | 3878284.749 | 16.9479207
135499 | 113 | Control | Positive to negative | 2659283.399 | 32.93447651 | 2613436.885 | 25.71254033 | 2668052.501 | 32.88639859
135499 | 113 | Control | Negative to positive | 4407974.925 | 38.93837336 | 4459816.013 | 31.67217582 | 4432671.8 | 38.84603408
135499 | 113 | Injection | Positive to negative | 3427228.631 | 43.27899599 | 3365436.269 | 32.67583701 | 3437813.683 | 43.24101071
135499 | 113 | Injection | Negative to positive | 4634193.421 | 49.71097051 | 4680176.435 | 39.05904334 | 4654233.003 | 49.62421704
135499 | 114 | Control | Positive to negative | 4289427.999 | 46.21690561 | 4190866.936 | 38.35631646 | 4364174.979 | 46.00869462
135499 | 114 | Control | Negative to positive | 5002118.156 | 62.18881489 | 5046991.622 | 54.16359087 | 5048624.363 | 61.81596903
135499 | 114 | Injection | Positive to negative | 5295378.002 | 51.0663092 | 5150407.844 | 42.76104654 | 5389339.947 | 50.80276054
135499 | 114 | Injection | Negative to positive | 5869803.68 | 72.45910576 | 5924198.754 | 63.87244762 | 5924244.125 | 71.91416162
135499 | 199 | Control | Positive to negative | 2385263.292 | 33.38879118 | 2336833.728 | 28.89605911 | 2350175.209 | 33.05539116
135499 | 199 | Control | Negative to positive | 954343.1384 | 23.19155754 | 952480.4304 | 18.64050283 | 967800.4509 | 22.79983488
135499 | 199 | Injection | Positive to negative | 1987063.763 | 27.55274036 | 1971307.115 | 24.67017153 | 1980776.591 | 27.34181957
135499 | 199 | Injection | Negative to positive | 853701.8252 | 19.5750351 | 851650.1025 | 16.60540293 | 864670.6104 | 19.27705097

## Scene and galaxy averages

Equal weight within each level. No coverage pruning.

Group | Scene | Native MSE | Native NLL | Unshared MSE | Unshared NLL | Shared MSE | Shared NLL
--- | --- | --- | --- | --- | --- | --- | ---
38709 | Control | 111817474.1 | 210.9057613 | 111786677 | 206.7588601 | 111814951.6 | 210.7055794
38709 | Injection | 98060966.68 | 119.8353653 | 98025685.18 | 119.1510475 | 98048053.92 | 119.5687246
38709 | Both | 104939220.4 | 165.3705633 | 104906181.1 | 162.9549538 | 104931502.7 | 165.137152
40818 | Control | 18480084.7 | 2978.270388 | 17233234.96 | 1510.472162 | 17132447.47 | 1520.408418
40818 | Injection | 18619633.82 | 2998.30708 | 17292618.77 | 1518.717964 | 17197135.4 | 1528.03871
40818 | Both | 18549859.26 | 2988.288734 | 17262926.87 | 1514.595063 | 17164791.44 | 1524.223564
135499 | Control | 3283068.485 | 39.47648652 | 3266737.602 | 32.90686424 | 3305249.884 | 39.23538706
135499 | Injection | 3677894.887 | 43.94052616 | 3657196.086 | 36.60732483 | 3708512.993 | 43.70017007
135499 | Both | 3480481.686 | 41.70850634 | 3461966.844 | 34.75709453 | 3506881.439 | 41.46777857
All | Control | 44526875.74 | 1076.217545 | 44095549.84 | 583.3792955 | 44084216.3 | 590.1164614
All | Injection | 40119498.46 | 1054.027657 | 39658500.01 | 558.1587787 | 39651234.1 | 563.7692016
All | Both | 42323187.1 | 1065.122601 | 41877024.93 | 570.7690371 | 41867725.2 | 576.9428315

## Relative changes

Descriptive changes on unrounded aggregates. Positive is lower error for Shared. The gate below uses absolute gains with a scaled tolerance.

Comparator | MSE reduction (%) | NLL reduction (nats per pixel)
--- | --- | ---
Native | 1.076152175 | 488.1797698
Unshared | 0.02220721637 | -6.173794395

## Decision

Gains are comparator minus Shared, before rounding. Positive favors Shared. Pass requires all gains above tolerance in that row.

Omit | Native MSE gain | Native NLL gain | Unshared MSE gain | Unshared NLL gain | Pass
--- | --- | --- | --- | --- | ---
None | 455461.8987 | 488.1797698 | 9299.721536 | -6.173794395 | False
38709 | 679334.0338 | 732.152949 | 26610.41718 | -8.169592491 | False
40818 | -9341.061995 | 0.2370695183 | -35118.13194 | -4.44644112 | False
135499 | 696392.7243 | 732.1492908 | 36406.87937 | -5.905349575 | False

Coverage passes = False. Prediction passes = False. Advance to localization screen = False.
