# Does returning unused sectors improve prediction?

D-328 · [Archive](../../results/p6/s3_arc_sector_pairs_v1.json) · [Method](../research/P6_arc_sector_error.md) · [Original screen](P6_arc_sector_error.md). Same selected development windows. Four learns from all other windows. Shared uses only the opposite one with the original fit. Restored uses the opposite one and refits on the expanded exterior.

- Shared retained 78.1% to 81.3% of the exterior. 17/32 fits reached a lens bound.
- Restored retained 88.8% to 90.8% of the exterior. 11/64 fits reached a lens bound.

## Observed error across fits

Mean squared residual on control windows in counts squared, equal weight per window then site. Lower is better. Compare shared and restored to isolate the change in fit.

Galaxy | Stream | Shared none | Shared self | Four learned | Shared learned | Restored none | Restored self | Restored learned
---|---|---:|---:|---:|---:|---:|---:|---:
40818 | A | 1057596.7373190 | 864086.6258917 | 742063.1919490 | 875917.6086571 | 596514.9230227 | 559248.0078273 | 529790.3733320
40818 | B | 1380346.0195273 | 1176715.0164261 | 962640.7401879 | 1151511.7268358 | 636603.2207740 | 550699.2268037 | 490269.6973154
135499 | A | 138416.7672119 | 128643.6226191 | 116300.5760779 | 142126.1798686 | 87759.7522750 | 89292.1653705 | 89643.8957802
135499 | B | 121998.3758457 | 117494.6145705 | 96245.1296774 | 121063.0072154 | 92563.8644841 | 91922.7314155 | 95596.5293305
38709 | A | 17742720.2841346 | 13605118.4178023 | 6622000.4036000 | 5767687.0129261 | 13418265.3899284 | 11296327.7398975 | 4525138.1881961
38709 | B | 16772873.4503962 | 13592083.6637747 | 8793234.1483633 | 7518890.8314927 | 13587918.6468520 | 11990734.6765110 | 7731881.4872578

Restored learned beats four learned in 6/6 groups.

Restored learned beats shared learned in 5/6 groups.

## Shared transfer — fail

Whitened control error beats both references in 3/6 observed, 3/6 conditional and 3/6 smooth comparisons. Compare within a fit only. The screen requires all observed and conditional wins.

Galaxy | Stream | Observed none | Self | Learned | Conditional none | Self | Learned | Smooth none | Self | Learned
---|---|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | 6.2890970 | 6.2265755 | 6.9901978 | 5.8372454 | 5.7649271 | 6.5312780 | 5.7593728 | 5.6306460 | 6.4000505
40818 | B | 5.9502324 | 5.4960772 | 5.3574603 | 5.6635049 | 5.1890563 | 5.0783962 | 5.5369956 | 5.0228127 | 5.0075382
135499 | A | 1.5101564 | 1.4628731 | 1.5502041 | 0.9450276 | 0.9229952 | 1.0012978 | 0.8913962 | 0.8417835 | 0.8827141
135499 | B | 1.3254134 | 1.3158184 | 1.3555647 | 0.9145529 | 0.9159713 | 0.9467892 | 0.8642089 | 0.8353669 | 0.8663400
38709 | A | 15.7975115 | 12.4766372 | 6.7531667 | 15.5754437 | 12.2950125 | 6.6235400 | 15.4068854 | 12.1400590 | 6.6002973
38709 | B | 15.6316745 | 12.5978777 | 8.2012936 | 15.4310425 | 12.3884969 | 8.0180653 | 15.3068570 | 12.2281012 | 8.1289497

Mean signed alignment on controls and normalized injection projections. Refits include the change of reconstruction. Weak reference signals can inflate ratios.

Galaxy | Stream | Observed | Conditional | Smooth | Frozen response | Energy ratio | Paired none | Paired self | Paired learned
---|---|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | -0.1645256 | -0.1609915 | -0.1343141 | 1.0197009 | 1.0956396 | -1.2590918 | -0.9411113 | 4.1764633
40818 | B | 0.4968195 | 0.4929878 | 0.4651622 | 1.0113357 | 1.0678912 | 7.9298572 | 10.3975397 | 11.2110252
135499 | A | 0.0172506 | 0.0091394 | 0.0416155 | 0.9616764 | 1.0330095 | -6.9324141 | -6.5925434 | -7.0729696
135499 | B | 0.0172852 | 0.0162427 | 0.0312954 | 0.9390557 | 0.9944741 | 0.8572924 | 0.3212802 | 0.1567472
38709 | A | 10.1177129 | 10.0714923 | 9.9988345 | 1.0316845 | 1.2028542 | 1.4575486 | -0.3668666 | -0.2652611
38709 | B | 10.0375488 | 10.0288470 | 9.9113120 | 1.0133368 | 1.1242991 | -0.0852320 | 0.6774699 | 1.3249451

## Restored transfer — fail

Whitened control error beats both references in 4/6 observed, 4/6 conditional and 4/6 smooth comparisons. Compare within a fit only. The screen requires all observed and conditional wins.

Galaxy | Stream | Observed none | Self | Learned | Conditional none | Self | Learned | Smooth none | Self | Learned
---|---|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | 7.1036771 | 7.0109680 | 6.6718144 | 6.4141149 | 6.2913190 | 5.9612607 | 6.0744917 | 5.9023109 | 5.6441223
40818 | B | 6.6380760 | 6.2545025 | 5.9918513 | 7.0926242 | 6.6934214 | 6.4853004 | 6.4955086 | 6.0513545 | 5.8306269
135499 | A | 1.3756918 | 1.3868336 | 1.4090178 | 0.7458194 | 0.7766250 | 0.7944629 | 0.6176738 | 0.6142811 | 0.6332016
135499 | B | 1.3469028 | 1.3662572 | 1.4145750 | 0.8892463 | 0.9095216 | 0.9558465 | 0.8110271 | 0.7856619 | 0.8620752
38709 | A | 15.1621461 | 13.0657403 | 7.7338791 | 14.9470872 | 12.8528394 | 7.5671269 | 14.6050285 | 12.4546311 | 7.5143137
38709 | B | 15.1177948 | 13.2681570 | 9.9900037 | 14.7610458 | 12.8747573 | 9.7074868 | 14.1400536 | 12.2401588 | 9.6912868

Mean signed alignment on controls and normalized injection projections. Refits include the change of reconstruction. Weak reference signals can inflate ratios.

Galaxy | Stream | Observed | Conditional | Smooth | Frozen response | Energy ratio | Paired none | Paired self | Paired learned
---|---|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | 0.4085809 | 0.4190766 | 0.4078342 | 1.0021479 | 1.1182667 | 0.6637630 | 0.9942613 | 0.8922336
40818 | B | 0.5254067 | 0.5059563 | 0.5347352 | 0.9818231 | 0.9917354 | 1.1378302 | 0.8221437 | 0.8358972
135499 | A | 0.0149044 | 0.0072457 | 0.0238035 | 0.9591126 | 1.0964018 | 1.5075374 | 1.8382815 | 1.7337111
135499 | B | -0.0023557 | -0.0018197 | 0.0059564 | 0.9776865 | 1.1228206 | 0.8321491 | 0.1037148 | 0.2859491
38709 | A | 11.0237567 | 10.9996033 | 10.8549806 | 0.9145538 | 1.1003586 | 1.1721555 | 1.3297206 | 1.7567006
38709 | B | 10.7066665 | 10.6695505 | 10.3671544 | 0.8653826 | 1.0375497 | 1.4016780 | 1.1830150 | 0.0369440

No blind search or detection rates. Windows and repeated fits are dependent.
