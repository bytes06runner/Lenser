# Can grid changes predict the error in a hidden region?

D-365 · [Archive](../../results/p6/s3_arc_grid_error_v1.json) · [Parent](P6_arc_eligible.md) · [Design](../research/P6_arc_response.md#d-365--predict-grid-errors-from-the-rest-of-the-galaxy)

Diagnostic **fail**. Controls cover 3 development galaxies. Nearby views reuse 2 galaxies. No candidate locations or presence decisions were changed.

Required check | Views passing
---|---:
Control smooth above random | 6/16
Lower control error against noiseless light | 8/16
Lower control error against observed light | 7/16
Both control errors lower | 7/16
Nearby smooth above random | 3/6
Smooth above halo | 2/6
Smooth above halo and paired random gap | 2/6
Fixed halo term preserved | 3/6

Fractions are squared alignments. Random columns use the upper empirical 95th percentile from 256 isotropic frames with the same rank. Expected fraction is rank / pixels. The random gap uses the same frame for smooth and halo. These are descriptive comparisons.

## No-halo controls

Error ratios are corrected / original squared whitened error. Below unity favors correction. The noiseless comparison keeps the actual noisy exterior.

Galaxy | Stream | Site | Rank / pixels | Expected | Smooth | Random | Noise | Noiseless ratio | Observed ratio
---|---|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | 147 | 3 / 344 | 0.00872093 | 0.004878639 | 0.02073686 | 0.001030417 | 1.000803 | 1.00157
40818 | A | 162 | 3 / 361 | 0.008310249 | 0.005723484 | 0.02278117 | 0.008018529 | 1.000408 | 1.001419
40818 | B | 147 | 3 / 344 | 0.00872093 | 0.03004785 | 0.02227852 | 0.002854743 | 1.005024 | 1.004474
40818 | B | 162 | 3 / 361 | 0.008310249 | 0.003105874 | 0.02145723 | 0.01811199 | 1.003579 | 1.002931
135499 | A | 113 | 3 / 340 | 0.008823529 | 0.03937291 | 0.02616209 | 0.01626222 | 0.9747787 | 0.9912987
135499 | A | 114 | 3 / 345 | 0.008695652 | 0.02238556 | 0.02082524 | 0.003861376 | 0.9966913 | 0.9953752
135499 | A | 199 | 3 / 356 | 0.008426966 | 0.03267666 | 0.02428302 | 0.004624786 | 0.9897618 | 0.9925091
135499 | B | 113 | 3 / 340 | 0.008823529 | 0.01178836 | 0.02396526 | 0.00861435 | 0.9988783 | 1.003766
135499 | B | 114 | 3 / 345 | 0.008695652 | 0.01643407 | 0.02436146 | 0.006329931 | 1.012286 | 1.01086
135499 | B | 199 | 3 / 356 | 0.008426966 | 0.00651215 | 0.02220812 | 0.006758559 | 0.999367 | 0.9998197
38709 | A | 86 | 3 / 349 | 0.008595989 | 0.02107257 | 0.02535331 | 0.01172361 | 0.9982273 | 0.9981546
38709 | A | 167 | 3 / 359 | 0.008356546 | 0.02911304 | 0.02184966 | 0.01395662 | 1.003018 | 1.002372
38709 | A | 210 | 3 / 345 | 0.008695652 | 0.01907851 | 0.02073455 | 0.005583949 | 1.024099 | 1.029114
38709 | B | 86 | 3 / 349 | 0.008595989 | 0.009591511 | 0.02196792 | 0.006150065 | 0.9985675 | 0.9982645
38709 | B | 167 | 3 / 359 | 0.008356546 | 0.006129898 | 0.02221793 | 0.008179965 | 1.000684 | 1.000531
38709 | B | 210 | 3 / 345 | 0.008695652 | 0.02506707 | 0.02347276 | 0.01545384 | 0.9825627 | 0.9811381

## Nearby injections

Last columns show the signed nearest template response at fixed fit and filter and its predicted change from propagating the exterior halo through the mean-grid adjustment. Negative means weaker.

Galaxy | Stream | Site | Rank / pixels | Expected | Smooth | Random | Halo | Noise | Gap | Random gap | Fixed | Change
---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:
135499 | A | 113 | 3 / 340 | 0.008823529 | 0.03068112 | 0.02567683 | 0.005136106 | 0.01665743 | 0.02554501 | 0.0175562 | 0.278523 | -0.0001568703
135499 | A | 114 | 3 / 345 | 0.008695652 | 0.04014543 | 0.02126312 | 0.004806043 | 0.00478813 | 0.03533939 | 0.01537608 | 0.2029407 | 0.0001309149
135499 | B | 113 | 3 / 340 | 0.008823529 | 0.01830326 | 0.02563832 | 0.04710001 | 0.004082777 | -0.02879675 | 0.01517466 | 0.2438445 | -0.00051395
135499 | B | 114 | 3 / 345 | 0.008695652 | 0.01416862 | 0.02261375 | 0.04808533 | 0.0180331 | -0.03391671 | 0.01641831 | 0.2016083 | 0.0005209246
38709 | A | 210 | 3 / 345 | 0.008695652 | 0.01001397 | 0.02256495 | 0.05621865 | 0.002656345 | -0.04620468 | 0.0164129 | 2.45764 | 0.003982285
38709 | B | 210 | 3 / 345 | 0.008695652 | 0.02395714 | 0.02383602 | 0.07745139 | 0.01646631 | -0.05349424 | 0.01777032 | 2.721634 | -0.01561867

## Post hoc check across noise streams

Sites must meet each listed condition on both streams. These counts are descriptive and do not change the decision.

Condition | Sites passing twice
---|---:
Both control errors lower | 2/8
Smooth above halo and paired random gap | 0/3
Fixed halo term preserved | 1/3

Change relative to the positive fixed term ranges from -0.5739% to +0.2584%. These are changes in a signed response, not probabilities.

Median change in noiseless control squared error -0.01127%.

Median change in observed control squared error +0.09751%.
