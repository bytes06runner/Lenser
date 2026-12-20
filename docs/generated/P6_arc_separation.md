# How much spatial information does the target score use?

D-358 · [Archive](../../results/p6/s3_arc_separation_v1.json) · [Derivation](../research/P6_arc_response.md)

Supplied light, geometry and profile. Separations are in noise standard deviations under the injected mean. Crop, target and support are best linear comparisons on those pixels. Support includes the exterior. Actual is the frozen projected filter. Its signal margin is half its separation. Signed smooth and noise terms add to that margin. Positive favors the physical center. These are diagnostics, not significances.

Null compares against no halo. Nearest uses the closest grid point. Peak uses the highest observed score beyond tolerance. Weakest uses the lowest crop separation beyond tolerance. Both distant rows are omitted if no such trial exists. Different sites can reuse the same crop.

Rival | Views | Median crop | Median target | Median support | Median actual | Median actual / crop | Center wins
---|---:|---:|---:|---:|---:|---:|---:
null | 6 | 4.0349 | 2.0275 | 2.4455 | 0.41333 | 0.096853 | 3/6
nearest | 6 | 0.31094 | 0.25551 | 0.25768 | 0.090244 | 0.2782 | 4/6
peak | 6 | 3.2168 | 2.7353 | 2.7572 | 0.62422 | 0.18327 | 1/6
weakest | 6 | 2.1973 | 1.4421 | 1.4932 | 0.53915 | 0.19619 | 1/6

Galaxy | Stream | Site | Rival | Grid index | Crop | Target | Support | Actual | Signal margin | Smooth | Noise
---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:
135499 | A | 113 | null | — | 4.0349 | 1.6557 | 2.1706 | 0.4054 | 0.2027 | -2.8733 | 0.091993
135499 | A | 113 | nearest | 22 | 0.31094 | 0.25551 | 0.25768 | 0.090747 | 0.045374 | -0.89748 | 1.6113
135499 | A | 113 | peak | 44 | 2.8586 | 2.2723 | 2.3021 | 0.51476 | 0.25738 | -0.80472 | -1.5892
135499 | A | 113 | weakest | 19 | 1.7088 | 1.0711 | 1.1158 | 0.33845 | 0.16922 | -1.3566 | -1.2019
135499 | A | 114 | null | — | 4.0349 | 2.0275 | 2.4455 | 0.41092 | 0.20546 | 0.93219 | 1.0623
135499 | A | 114 | nearest | 30 | 0.12222 | 0.086351 | 0.087962 | 0.033698 | 0.016849 | 1.2937 | 0.54433
135499 | A | 114 | peak | 26 | 2.5073 | 1.9325 | 1.9623 | 0.59024 | 0.29512 | -3.4423 | -0.79819
135499 | A | 114 | weakest | 33 | 2.1973 | 1.4421 | 1.4932 | 0.53614 | 0.26807 | -2.2718 | -0.77593
135499 | B | 113 | null | — | 4.0349 | 1.6557 | 2.1706 | 0.37619 | 0.1881 | -4.9049 | 0.7348
135499 | B | 113 | nearest | 22 | 0.31094 | 0.25551 | 0.25768 | 0.08974 | 0.04487 | -0.1114 | -0.48112
135499 | B | 113 | peak | 5 | 1.8651 | 1.1322 | 1.1968 | 0.34027 | 0.17014 | -5.3631 | 0.55696
135499 | B | 113 | weakest | 19 | 1.7088 | 1.0711 | 1.1158 | 0.33204 | 0.16602 | -3.9657 | 0.32417
135499 | B | 114 | null | — | 4.0349 | 2.0275 | 2.4455 | 0.41574 | 0.20787 | 1.6092 | 0.37753
135499 | B | 114 | nearest | 30 | 0.12222 | 0.086351 | 0.087962 | 0.034302 | 0.017151 | 1.671 | 0.33711
135499 | B | 114 | peak | 7 | 3.575 | 3.1982 | 3.2122 | 0.6582 | 0.3291 | -4.2572 | 1.1273
135499 | B | 114 | weakest | 33 | 2.1973 | 1.4421 | 1.4932 | 0.54215 | 0.27108 | -2.1046 | 0.7687
38709 | A | 210 | null | — | 13.239 | 6.1386 | 7.2978 | 1.177 | 0.58849 | -1.2859 | 0.33767
38709 | A | 210 | nearest | 10 | 0.4943 | 0.45095 | 0.45287 | 0.12722 | 0.063612 | 0.57979 | -0.23614
38709 | A | 210 | peak | 21 | 7.3007 | 6.3527 | 6.3972 | 1.5994 | 0.7997 | -0.25937 | -1.1243
38709 | A | 210 | weakest | 6 | 5.9159 | 4.3403 | 4.4138 | 1.0828 | 0.54138 | -0.58111 | -0.15242
38709 | B | 210 | null | — | 13.239 | 6.1386 | 7.2978 | 0.96509 | 0.48255 | -0.50056 | 0.74096
38709 | B | 210 | nearest | 10 | 0.4943 | 0.45095 | 0.45287 | 0.12586 | 0.062932 | -0.15337 | -0.87393
38709 | B | 210 | peak | 6 | 5.9159 | 4.3403 | 4.4138 | 0.92403 | 0.46202 | -0.45086 | 0.16009
38709 | B | 210 | weakest | 6 | 5.9159 | 4.3403 | 4.4138 | 0.92403 | 0.46202 | -0.45086 | 0.16009
