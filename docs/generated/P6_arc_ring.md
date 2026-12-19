# Does covering the annulus help locate the halo?

D-279 · `scripts/s3_arc_ring.py --report` · [Rectangular baseline](P6_arc_context.md). Exploratory ranking on the same previously examined simulations. No alarm threshold.

Sector records — [40818](../../results/p6/s3_arc_ring_v1_0.json), [135499](../../results/p6/s3_arc_ring_v1_1.json), [38709](../../results/p6/s3_arc_ring_v1_2.json).

The primary comparison is matched Gaussian sector versus rectangle error. The alternative allows an independent scale per window using a multivariate Student distribution with 4 degrees of freedom and Gaussian covariance as its shape matrix. Distances are arcseconds. Tolerance 0.3.

Galaxy | Windows | Failures | Bound fits | Predicted pixels | Control loss alone → matched | Injected loss alone → matched
---|---|---:|---:|---:|---:|---:
40818 | rectangles | 0 | 1 | 528 | 5.591 → 5.570 | 6.146 → 6.693
40818 | sectors | 0 | 1 | 968 | 5.554 → 5.500 | 5.586 → 5.542
135499 | rectangles | 0 | 0 | 528 | 5.731 → 5.142 | 5.635 → 5.142
135499 | sectors | 0 | 0 | 968 | 5.613 → 5.167 | 5.555 → 5.116
38709 | rectangles | 0 | 0 | 528 | 13.672 → 6.252 | 13.697 → 6.528
38709 | sectors | 0 | 0 | 968 | 7.238 → 6.109 | 7.272 → 6.142

Loss comparisons use the same pixels within a row. Neither the target pixels nor score scales are identical across window layouts. A forced maximum can be close by chance.

Galaxy | Windows | Donor | Score | Control peak | Injection peak | Peak separation | Error | Near
---|---|---|---|---:|---:|---:|---:|---
40818 | rectangles | context | Gaussian | 1.452 | 2.509 | 2.184 | 0.670 | no
40818 | rectangles | context | Student | 0.975 | 0.844 | 0.000 | 1.845 | no
40818 | rectangles | matched | Gaussian | 2.363 | 4.840 | 1.861 | 1.514 | no
40818 | rectangles | matched | Student | 1.502 | 1.001 | 0.000 | 1.845 | no
40818 | rectangles | scrambled | Gaussian | 5.085 | 19.673 | 1.437 | 1.598 | no
40818 | rectangles | scrambled | Student | 1.790 | 1.644 | 1.346 | 1.673 | no
40818 | sectors | context | Gaussian | 1.080 | 1.647 | 0.180 | 1.845 | no
40818 | sectors | context | Student | 0.771 | 1.066 | 0.000 | 1.845 | no
40818 | sectors | matched | Gaussian | 1.366 | 2.057 | 0.180 | 1.845 | no
40818 | sectors | matched | Student | 0.977 | 1.395 | 0.180 | 1.845 | no
40818 | sectors | scrambled | Gaussian | 4.493 | 4.102 | 0.931 | 1.845 | no
40818 | sectors | scrambled | Student | 1.259 | 1.726 | 0.180 | 1.845 | no
135499 | rectangles | context | Gaussian | 0.563 | 0.500 | 0.150 | 2.432 | no
135499 | rectangles | context | Student | 0.253 | 0.358 | 0.658 | 1.975 | no
135499 | rectangles | matched | Gaussian | 0.729 | 1.065 | 1.249 | 1.835 | no
135499 | rectangles | matched | Student | 0.520 | 0.998 | 0.360 | 1.835 | no
135499 | rectangles | scrambled | Gaussian | 26.740 | 23.500 | 0.466 | 1.024 | no
135499 | rectangles | scrambled | Student | 2.745 | 2.361 | 0.411 | 0.717 | no
135499 | sectors | context | Gaussian | 0.576 | 0.457 | 0.503 | 2.313 | no
135499 | sectors | context | Student | 0.514 | 0.442 | 0.244 | 2.135 | no
135499 | sectors | matched | Gaussian | 1.075 | 1.028 | 0.000 | 1.949 | no
135499 | sectors | matched | Student | 0.906 | 1.058 | 0.000 | 1.949 | no
135499 | sectors | scrambled | Gaussian | 16.216 | 14.953 | 0.150 | 1.144 | no
135499 | sectors | scrambled | Student | 1.288 | 1.846 | 0.150 | 2.135 | no
38709 | rectangles | context | Gaussian | 6.433 | 5.286 | 0.000 | 0.876 | no
38709 | rectangles | context | Student | 1.413 | 1.153 | 2.402 | 2.517 | no
38709 | rectangles | matched | Gaussian | 1.976 | 7.017 | 2.227 | 0.386 | no
38709 | rectangles | matched | Student | 1.061 | 1.520 | 2.421 | 0.745 | no
38709 | rectangles | scrambled | Gaussian | 50.450 | 34.755 | 0.803 | 0.581 | no
38709 | rectangles | scrambled | Student | 9.596 | 7.088 | 1.443 | 2.396 | no
38709 | sectors | context | Gaussian | 2.477 | 1.800 | 0.150 | 0.644 | no
38709 | sectors | context | Student | 0.799 | 1.104 | 2.103 | 2.346 | no
38709 | sectors | matched | Gaussian | 2.915 | 2.052 | 0.803 | 1.789 | no
38709 | sectors | matched | Student | 1.467 | 0.936 | 1.976 | 0.372 | no
38709 | sectors | scrambled | Gaussian | 51.491 | 69.266 | 1.094 | 1.998 | no
38709 | sectors | scrambled | Student | 7.053 | 7.281 | 0.300 | 1.998 | no
