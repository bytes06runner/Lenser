# D-398 · Cubic reconstruction and halo search

[Protocol](../research/P6_arc_source_cubic.md) · [Archive](../../results/p6/s3_arc_source_cubic_v1.json) · [Reference](P6_arc_source_crossfit.md)

Primary rule fits a common strength on the mean of two score functions. Unit keeps strength fixed. Clear requires a unique nearest win above zero and the matched no-halo maximum. Inside requires a unique winner within 0.3 arcsec. Only the control veto uses every site. These are reused simulations.

Rule | Screen | Clear native | Clear cubic | Nearest native | Nearest cubic | Inside native | Inside cubic | Lost inside | Raised controls | Weaker direct | Weaker paired
--- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
Profile | fail | 0/3 | 0/3 | 0/3 | 0/3 | 3/3 | 2/3 | 1/3 | 2/8 | 0/3 | 1/3
Unit | fail | 0/3 | 0/3 | 0/3 | 0/3 | 2/3 | 2/3 | 0/3 | 3/8 | 0/3 | 1/3

## Reconstruction and nearest margin

Counts use strict improvement over native. The margin comparison uses nearby injected sites. Pixel errors include matched controls.

Lower smooth RMS | Lower observed RMS | Profile margin up | Unit margin up
---: | ---: | ---: | ---:
16/16 | 16/16 | 2/3 | 1/3

## Prediction errors

Root mean square in detector counts over held pixels and both fits to the same mean. Smooth uses the simulated smooth image at the fitted operator. Observed includes noise and any injection. Derivative error is the largest relative directional residual across both exposures and both scenes at the site.

Site | Nearby | Scene | Native smooth | Cubic smooth | Native observed | Cubic observed | Derivative error
--- | --- | --- | ---: | ---: | ---: | ---: | ---:
40818/147 | False | control | 1491.088 | 1407.903 | 1472.189 | 1387.258 | 3.747099e-10
40818/147 | False | injected | 1613.223 | 1542.505 | 1593.986 | 1531.859 | 3.747099e-10
40818/162 | False | control | 847.475 | 773.5265 | 842.7441 | 763.4942 | 4.126555e-10
40818/162 | False | injected | 852.1521 | 776.9986 | 852.2411 | 774.6561 | 4.126555e-10
135499/113 | True | control | 592.263 | 580.1374 | 594.598 | 582.1432 | 2.956498e-10
135499/113 | True | injected | 600.0185 | 586.8322 | 593.5699 | 583.4038 | 2.956498e-10
135499/114 | True | control | 515.2014 | 507.8428 | 480.5276 | 461.8064 | 3.234189e-10
135499/114 | True | injected | 532.1025 | 522.8126 | 487.0604 | 468.7174 | 3.234189e-10
135499/199 | False | control | 1017.48 | 988.4518 | 1019.821 | 983.0377 | 3.958916e-10
135499/199 | False | injected | 1016.401 | 988.7258 | 1020.479 | 984.5917 | 3.958916e-10
38709/86 | False | control | 5429.229 | 5252.927 | 5740.213 | 5391.486 | 2.465321e-10
38709/86 | False | injected | 5721.316 | 5269.139 | 6271.505 | 5631.129 | 2.465321e-10
38709/167 | False | control | 5283.009 | 5069.889 | 5242.278 | 5028.967 | 4.250915e-10
38709/167 | False | injected | 5240.867 | 5032.164 | 5232.96 | 5017.254 | 4.250915e-10
38709/210 | True | control | 1344.395 | 1154.965 | 1275.82 | 1039.834 | 3.16371e-10
38709/210 | True | injected | 1273.611 | 1102.162 | 1224.014 | 1013.829 | 3.16371e-10

## Full search

Margin compares the nearest to the strongest other trial. Gap compares it to the control maximum. Direct adds the injection projection back at fixed fit and recomputes the score. Paired compares the nearest against the same trial on its separately fitted control. Distance is undefined for ties.

Site | Nearby | Rule | Basis | Nearest | Winners | Arcsec | Margin | Control max | Gap | Direct | Paired
--- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
40818/147 | False | Profile | Native | 3 | 40 | 0.787756 | -9.152872 | 2.268316 | -2.268316 | 0 | 0
40818/147 | False | Profile | Cubic | 3 | 33 | 0.727238 | -37.87497 | 17.02876 | -16.9651 | 0.06366207 | -0.09818487
40818/147 | False | Unit | Native | 3 | 40 | 0.787756 | -4.326773 | 1.537187 | -3.397267 | 0.3322558 | 0.8802318
40818/147 | False | Unit | Cubic | 3 | 33 | 0.727238 | -5.408044 | 5.369538 | -5.447542 | 0.3822694 | -0.1721604
40818/162 | False | Profile | Native | 6 | 11 | 1.99621 | -48.86947 | 54.1124 | -54.04786 | -0.08530157 | 0.06339859
40818/162 | False | Profile | Cubic | 6 | 11 | 1.99621 | -81.51484 | 84.22601 | -84.04275 | -0.1456149 | -0.03782677
40818/162 | False | Unit | Native | 6 | 17 | 1.918973 | -2.241478 | 2.448166 | -2.393957 | -0.09464348 | 0.1561726
40818/162 | False | Unit | Cubic | 6 | 17 | 1.918973 | -3.267479 | 3.504243 | -3.322159 | -0.114498 | -0.03292125
135499/113 | True | Profile | Native | 22 | 13 | 0.2111319 | -0.5347184 | 1.579456 | -1.578908 | 0.0005481933 | 0.0005481933
135499/113 | True | Profile | Cubic | 22 | 13 | 0.2111319 | -0.6562094 | 1.430599 | -1.41257 | 0.01802933 | 0.01802933
135499/113 | True | Unit | Native | 22 | 13 | 0.2111319 | -0.4930725 | 0.7789635 | -0.8670758 | 0.2611837 | 0.2629121
135499/113 | True | Unit | Cubic | 22 | 13 | 0.2111319 | -0.520783 | 0.7602982 | -0.7875027 | 0.3015716 | 0.2994491
135499/114 | True | Profile | Native | 30 | 14 | 0.2758747 | -11.77703 | 13.90369 | -10.75188 | 1.137416 | -0.9762571
135499/114 | True | Profile | Cubic | 30 | 21 | 0.2383142 | -7.784197 | 11.89454 | -8.981968 | 1.140841 | -1.547869
135499/114 | True | Unit | Native | 30 | 14 | 0.2758747 | -1.74405 | 2.493806 | -1.565891 | 0.2022745 | -0.1331253
135499/114 | True | Unit | Cubic | 30 | 21 | 0.2383142 | -1.439729 | 2.544474 | -1.60303 | 0.2273329 | -0.2456489
135499/199 | False | Profile | Native | 33 | 5 | 2.099794 | -4.667301 | 4.240194 | -4.151111 | 0.01986677 | 0.02628272
135499/199 | False | Profile | Cubic | 33 | 5 | 2.099794 | -3.596952 | 3.263861 | -3.219222 | 0.0199238 | 0.02134008
135499/199 | False | Unit | Native | 33 | 1 | 1.844871 | -1.34864 | 1.304177 | -1.215135 | 0.02157139 | 0.02897123
135499/199 | False | Unit | Cubic | 33 | 1 | 1.844871 | -1.331736 | 1.255687 | -1.227195 | 0.03658839 | 0.03904251
38709/86 | False | Profile | Native | 1 | 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44 | N/A | 0 | 0 | 0 | 0 | 0
38709/86 | False | Profile | Cubic | 1 | 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44 | N/A | 0 | 0 | 0 | 0 | 0
38709/86 | False | Unit | Native | 1 | 5 | 1.277774 | -1.079498 | -7.722524 | -0.9985303 | -0.01637601 | -0.3362238
38709/86 | False | Unit | Cubic | 1 | 26 | 1.245844 | -2.306459 | -13.31887 | -2.311469 | -0.04591205 | -0.7194715
38709/167 | False | Profile | Native | 6 | 44 | 2.485033 | -6.619896 | 7.333378 | -7.333378 | 0 | 0
38709/167 | False | Profile | Cubic | 6 | 43 | 2.425351 | -5.263449 | 5.059761 | -5.059761 | 0 | 0
38709/167 | False | Unit | Native | 6 | 44 | 2.485033 | -30.89929 | 3.050444 | -31.06175 | -0.2560533 | -1.361674
38709/167 | False | Unit | Cubic | 6 | 43 | 2.425351 | -35.79428 | 2.707641 | -35.76864 | -0.3400745 | -1.902689
38709/210 | True | Profile | Native | 10 | 22 | 0.2413027 | -0.1821689 | 0.4162377 | -0.4162377 | 0 | 0
38709/210 | True | Profile | Cubic | 10 | 44 | 0.4119651 | -0.02227718 | 0.0345408 | -0.0345408 | 0 | 0
38709/210 | True | Unit | Native | 10 | 21 | 0.3042021 | -2.751525 | 0.09403644 | -2.759703 | 2.589637 | 1.718815
38709/210 | True | Unit | Cubic | 10 | 44 | 0.4119651 | -3.553039 | -0.3797753 | -3.706904 | 3.76348 | 3.160399
