# What happens if the binding lens parameters cannot vary?

D-313 · [Archive](../../results/p6/s3_arc_partner_bound_v1.json) · [Wide replay](P6_arc_partner_wide.md). Minus and plus indicate lower and upper bounds. Gradient is the optimizer’s maximum absolute projected gradient over all scaled coordinates. Loss differences below zero favour the fixed version. Variance ratio is fixed divided by unrestricted.

COSMOS | Site | Scene | Stream | Active | Gradient | Loss vs D-312 | Loss vs D-307 | Variance ratio
---|---:|---|---|---|---:|---:|---:|---:
40818 | 147 | control | A | m3a+, m4a- | 0.9991 | +0.195845 | +3.735060 | 0.71682
40818 | 162 | control | A | m4a+ | 13.17 | -0.082172 | +0.918378 | 0.95259
40818 | 147 | control | B | m4a- | 11.86 | -0.270773 | +11.729384 | 0.85115
40818 | 162 | control | B | m3a-, m4a+ | 17.62 | -0.003197 | +1.042188 | 0.93651
40818 | 147 | small | A | m4a- | 9.333 | +0.511514 | +8.517919 | 0.85693
40818 | 162 | small | A | m4a+ | 21.32 | -0.078254 | +1.349059 | 0.94922
40818 | 147 | small | B | m4a- | 8.742 | -0.215661 | +9.623734 | 0.80129
40818 | 162 | small | B | m3a-, m4a+ | 20.8 | +0.109364 | +1.026740 | 0.93011
135499 | 113 | control | A | m3b+, m4b+ | 0.4115 | +0.767009 | +3.200210 | 0.88944
135499 | 114 | control | A | m4a+, m4b+ | 4.429 | +0.145745 | +0.670938 | 0.93273
135499 | 199 | control | A | m4b+ | 8.727 | +0.003948 | +0.597466 | 0.95446
135499 | 113 | control | B | m3b+, m4b+ | 1.373 | +0.215203 | +2.170642 | 0.89269
135499 | 114 | control | B | m3a+, m3b+, m4b+ | 1.238 | +0.161310 | +3.359473 | 0.70143
135499 | 199 | control | B | m4b+ | 3.679 | -0.005687 | +0.509307 | 0.97624
135499 | 113 | small | A | m3b+, m4b+ | 4.219 | +0.572679 | +2.607204 | 0.89628
135499 | 114 | small | A | m4a+, m4b+ | 1.467 | +0.140208 | +0.658111 | 0.93383
135499 | 199 | small | A | m4b+ | 5.968 | -0.030923 | +0.728319 | 0.94767
135499 | 113 | small | B | m3b+, m4b+ | 4.971 | +0.286601 | +2.580056 | 0.89003
135499 | 114 | small | B | m3a+, m3b+, m4b+ | 1.994 | +0.293683 | +3.629910 | 0.69931
135499 | 199 | small | B | m4a-, m4b+ | 0.1907 | -0.010406 | +0.601538 | 0.85946
38709 | 86 | control | A | slope+ | 5.148 | -0.000110 | +0.821081 | 0.99776
38709 | 167 | control | A | m3a+, m4a+, m4b+ | 3.153 | +1.296354 | +3.708881 | 0.58621
38709 | 210 | control | A | m4b- | 3.659 | -0.027680 | +0.514257 | 0.83799
38709 | 86 | control | B | m4a+, m4b-, slope+ | 2.358 | -0.067407 | +0.349714 | 0.81561
38709 | 167 | control | B | m3a+, m4a+, m4b+ | 1.977 | +1.086903 | +4.016821 | 0.35184
38709 | 210 | control | B | m3a- | 0.8689 | -0.018914 | +0.595159 | 0.65346
38709 | 86 | small | A | m3b-, m4a+, slope+ | 3.845 | -0.088400 | +0.557746 | 0.93137
38709 | 167 | small | A | m3a+, m4a+, m4b+ | 4.815 | +1.341050 | +3.735766 | 0.59908
38709 | 210 | small | A | m4b- | 2.685 | -0.032402 | +0.557869 | 0.82553
38709 | 86 | small | B | m4a+, m4b-, slope+ | 4.021 | -0.055686 | +0.346179 | 0.79699
38709 | 167 | small | B | m3a+, m4a+, m4b+ | 3.638 | +1.167926 | +3.960366 | 0.35532
38709 | 210 | small | B | m3a- | 3.085 | -0.033204 | +2.189149 | 0.67673

Fixed-coordinate sensitivity only. A boundary permits inward variation. No localization test.
