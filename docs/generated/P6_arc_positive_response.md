# D-411 · Brightness constraints and small halo response

[Protocol](../research/P6_arc_positive_response.md) · [Cost pilot](P6_arc_positive_cost.md) · [Previous spatial check](P6_arc_refit_radius.md)

Development only. The disks share parent galaxies. Joint is the D-407 Cubic signed source and lens filter. Signed allows source changes alone. Positive refits nonnegative source brightness alone. All use the same control covariance for the physical probe, and the respective scene’s unchanged covariance for ranking.


## Known injection on frozen controls

Add only the true clean exterior signal to the control and subtract the predicted change in hidden light. Norm measures whitened signal magnitude relative to raw. Aligned measures the component in the original direction relative to raw. Unity is unchanged. Pool squared norms within disk, then average disks per galaxy and weight galaxies equally. Omission rows recompute those means. Changes are positive source minus signed source. No light loss or detection probability is estimated.

Group | Galaxy selection | Disks | Galaxies | Signed norm | Positive norm | Change | Signed aligned | Positive aligned | Change aligned | Tolerance
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | All | 8 | 3 | 1.04707 | 1.04676 | -0.0003101104 | 0.8873325 | 0.8872043 | -0.0001281466 | 5.690292e-08
All | Only 135499 | 3 | 1 | 0.9942303 | 0.9942247 | -5.578094e-06 | 0.9076518 | 0.9076479 | -3.975284e-06 | 7.496795e-08
All | Omit 135499 | 5 | 2 | 1.07349 | 1.073028 | -0.0004623766 | 0.8771728 | 0.8769825 | -0.0001902323 | 4.78704e-08
All | Only 38709 | 3 | 1 | 1.086258 | 1.086312 | 5.32835e-05 | 0.7798443 | 0.7799542 | 0.000109857 | 3.034241e-08
All | Omit 38709 | 5 | 2 | 1.027476 | 1.026985 | -0.0004918073 | 0.9410765 | 0.9408294 | -0.0002471485 | 7.018317e-08
All | Only 40818 | 2 | 1 | 1.060722 | 1.059744 | -0.0009780366 | 0.9745012 | 0.9740109 | -0.0004903216 | 6.539839e-08
All | Omit 40818 | 6 | 2 | 1.040244 | 1.040268 | 2.38527e-05 | 0.8437481 | 0.843801 | 5.294087e-05 | 5.265518e-08
Nearby | All | 3 | 2 | 1.024821 | 1.024774 | -4.7152e-05 | 0.9698771 | 0.9698486 | -2.85434e-05 | 5.494437e-08
Nearby | Only 135499 | 2 | 1 | 1.028054 | 1.028046 | -8.445254e-06 | 0.9491236 | 0.9491184 | -5.220622e-06 | 8.307833e-08
Nearby | Omit 135499 | 1 | 1 | 1.021587 | 1.021502 | -8.585874e-05 | 0.9906306 | 0.9905787 | -5.186618e-05 | 2.68104e-08
Nearby | Only 38709 | 1 | 1 | 1.021587 | 1.021502 | -8.585874e-05 | 0.9906306 | 0.9905787 | -5.186618e-05 | 2.68104e-08
Nearby | Omit 38709 | 2 | 1 | 1.028054 | 1.028046 | -8.445254e-06 | 0.9491236 | 0.9491184 | -5.220622e-06 | 8.307833e-08

## Direction by disk

A and B are independent exterior exposure pairs. Pooled is the norm of stacked whitened signals. Direction labels compare positive against signed with the calculated numerical tolerance.

Galaxy/disk | Nearby | Raw norm | Joint norm ratio | Signed norm ratio | Positive norm ratio | Change | Norm verdict | Aligned verdict | A verdict | B verdict
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | 1.554755 | 1.057992 | 1.082442 | 1.081097 | -0.001345361 | weaker | weaker | weaker | weaker
40818/162 | False | 1.50468 | 0.9845186 | 1.039002 | 1.038392 | -0.0006107125 | weaker | weaker | weaker | weaker
135499/113 | True | 1.272014 | 1.002865 | 1.034651 | 1.034648 | -2.266929e-06 | weaker | weaker | stronger | weaker
135499/114 | True | 1.142665 | 1.011591 | 1.021458 | 1.021443 | -1.462358e-05 | weaker | weaker | weaker | weaker
135499/199 | False | 1.702406 | 0.8421192 | 0.9265824 | 0.9265826 | 1.562252e-07 | stronger | weaker | stronger | weaker
38709/86 | False | 1.996028 | 1.518296 | 1.288853 | 1.289652 | 0.0007995885 | stronger | stronger | stronger | stronger
38709/167 | False | 7.097959 | 0.8974856 | 0.9483352 | 0.9477813 | -0.0005538792 | weaker | weaker | weaker | weaker
38709/210 | True | 3.731939 | 1.012675 | 1.021587 | 1.021502 | -8.585874e-05 | weaker | weaker | weaker | weaker

## Search on clean hidden light

Search the full inherited grid before using locations. A win requires a unique positive leader. Inside uses the D-409 radius. Distinct also requires beating the control peak with the control absent or uniquely outside. Control rises and target changes compare with the preceding method in joint → signed → positive order. Ties within uncertainty do not count as rises. A negative target gap means zero or a rival wins.

Group | Pair | Transfer | Nearest | Inside | Distinct | Unresolved gap | Paired lift | Control rises | Gap improves | Gap worsens
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | A | joint | 0/8 | 1/8 | 1/8 | 0/8 | 5/8 | N/A | N/A | N/A
All | A | signed | 0/8 | 0/8 | 0/8 | 0/8 | 5/8 | 2/8 | 5/8 | 3/8
All | A | positive | 0/8 | 0/8 | 0/8 | 0/8 | 5/8 | 3/8 | 5/8 | 3/8
All | B | joint | 0/8 | 2/8 | 1/8 | 0/8 | 5/8 | N/A | N/A | N/A
All | B | signed | 0/8 | 1/8 | 0/8 | 0/8 | 4/8 | 3/8 | 4/8 | 4/8
All | B | positive | 0/8 | 1/8 | 0/8 | 0/8 | 4/8 | 3/8 | 3/8 | 5/8
Nearby | A | joint | 0/3 | 1/3 | 1/3 | 0/3 | 3/3 | N/A | N/A | N/A
Nearby | A | signed | 0/3 | 0/3 | 0/3 | 0/3 | 3/3 | 1/3 | 1/3 | 2/3
Nearby | A | positive | 0/3 | 0/3 | 0/3 | 0/3 | 3/3 | 1/3 | 3/3 | 0/3
Nearby | B | joint | 0/3 | 2/3 | 1/3 | 0/3 | 3/3 | N/A | N/A | N/A
Nearby | B | signed | 0/3 | 1/3 | 0/3 | 0/3 | 3/3 | 2/3 | 0/3 | 3/3
Nearby | B | positive | 0/3 | 1/3 | 0/3 | 0/3 | 3/3 | 1/3 | 1/3 | 2/3

## Which switch moves the search more?

For every exposure pair compute the absolute change in the nearest margin, averaged first within a galaxy and then across galaxies. The lens column removes the lens part of template transfer at fixed geometry. The floor column then enforces nonnegative light. These are ordered switches. No lens is refitted. Changes in control maxima use the same aggregation.

Group | Galaxy selection | Lens gap shift | Floor gap shift | Lens control shift | Floor control shift | Floor peak changes | Floor margin bound
--- | --- | --- | --- | --- | --- | --- | ---
All | All | 2.012535 | 0.04904346 | 1.380215 | 0.04312378 | 0/16 | 3.765096e-09
All | Omit 135499 | 2.787808 | 0.07353718 | 1.842959 | 0.06461196 | 0/10 | 5.097508e-09
All | Omit 38709 | 0.8909737 | 0.009517335 | 1.647499 | 0.002187391 | 0/10 | 2.168939e-09
All | Omit 40818 | 2.358824 | 0.06407586 | 0.6501877 | 0.06257199 | 0/12 | 4.028843e-09
Nearby | All | 0.2154641 | 0.002657378 | 0.4642713 | 0.002345478 | 0/6 | 1.304348e-09
Nearby | Omit 135499 | 0.12401 | 0.005266906 | 0.4104972 | 0.004573128 | 0/2 | 1.631821e-09
Nearby | Omit 38709 | 0.3069181 | 4.784894e-05 | 0.5180453 | 0.0001178273 | 0/4 | 9.76876e-10

## Optimization checks

Search counts above are nominal. Stable inside and stable distinct count only wins that survive the optimization allowance. Uncertain columns count all unresolved comparisons including negative decisions. The height check compares the signed injected maximum to the clipped control maximum.

Group | Pair | Transfer | Stable nearest | Stable inside | Stable distinct | Uncertain leader | Uncertain control | Uncertain height | Uncertain lift
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | A | joint | 0/8 | 1/8 | 1/8 | 0/8 | 0/8 | 0/8 | 0/8
All | A | signed | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
All | A | positive | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
All | B | joint | 0/8 | 2/8 | 1/8 | 0/8 | 0/8 | 0/8 | 0/8
All | B | signed | 0/8 | 1/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
All | B | positive | 0/8 | 1/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8
Nearby | A | joint | 0/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3
Nearby | A | signed | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3
Nearby | A | positive | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3
Nearby | B | joint | 0/3 | 2/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3
Nearby | B | signed | 0/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3
Nearby | B | positive | 0/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3

## Search details

Offset is in arcseconds for a unique positive peak. Control is a nonnegative clipped signed maximum. Target splits into the direct signal and smooth residual. Paired lift is the injected target minus its separately fitted control at that location. Bounds cover optimization only, conditional on the original scoring residual and frozen designs.

Galaxy/disk | Pair | Transfer | Nearest trial | Leader | Offset | Control | Target | Direct | Smooth | Paired lift | Gap | Gap error | Control error
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | A | joint | 3 | 40 | 0.787756 | 2.882462 | -1.122661 | 0.2595782 | -1.382239 | 4.648128 | -10.99901 | 0 | 0
40818/147 | A | signed | 3 | none | N/A | 0 | -10.95215 | 0.2861451 | -11.23829 | 5.188452 | -10.95215 | 0 | 0
40818/147 | A | positive | 3 | none | N/A | 0 | -11.00161 | 0.2857662 | -11.28737 | 5.209941 | -11.00161 | 2.678135e-09 | 1.628311e-09
40818/147 | B | joint | 3 | 33 | 0.727238 | 8.186908 | 0.4061689 | 0.2768087 | 0.1293603 | 2.600735 | -10.76432 | 0 | 0
40818/147 | B | signed | 3 | 40 | 0.787756 | 0 | -8.446985 | 0.3037597 | -8.750745 | 3.144629 | -8.471949 | 0 | 0
40818/147 | B | positive | 3 | 40 | 0.787756 | 0 | -8.334704 | 0.3036336 | -8.638337 | 3.188944 | -8.491854 | 2.367341e-09 | 1.425594e-09
40818/162 | A | joint | 6 | 11 | 1.99621 | 10.34271 | 0.7349229 | -0.05333385 | 0.7882567 | -0.3220923 | -9.387497 | 0 | 0
40818/162 | A | signed | 6 | 11 | 1.99621 | 10.21498 | 2.273341 | 0.02122507 | 2.252115 | -0.09887041 | -7.951576 | 0 | 0
40818/162 | A | positive | 6 | 11 | 1.99621 | 10.22942 | 2.283077 | 0.02123174 | 2.261845 | -0.09854767 | -7.957304 | 4.047114e-09 | 2.916451e-09
40818/162 | B | joint | 6 | 11 | 1.99621 | 10.11005 | 0.1384841 | -0.06745086 | 0.205935 | -0.3607275 | -9.645688 | 0 | 0
40818/162 | B | signed | 6 | 11 | 1.99621 | 9.946072 | 1.598063 | 0.0141768 | 1.583886 | -0.1931748 | -8.141016 | 0 | 0
40818/162 | B | positive | 6 | 11 | 1.99621 | 9.948543 | 1.604655 | 0.01422938 | 1.590425 | -0.1899097 | -8.140192 | 3.857826e-09 | 2.689444e-09
135499/113 | A | joint | 22 | 12 | 0.3362336 | 0.5163709 | -0.5081595 | 0.5141731 | -1.022333 | 0.4315086 | -1.028722 | 0 | 0
135499/113 | A | signed | 22 | none | N/A | 0 | -1.478552 | 0.5272129 | -2.005765 | 0.3332063 | -1.478552 | 0 | 0
135499/113 | A | positive | 22 | none | N/A | 0 | -1.47852 | 0.5272134 | -2.005734 | 0.3332207 | -1.47852 | 8.778224e-10 | 5.895332e-10
135499/113 | B | joint | 22 | 13 | 0.2111319 | 0.03229894 | -0.2319531 | 0.5410644 | -0.7730175 | 0.7901349 | -0.5182752 | 0 | 0
135499/113 | B | signed | 22 | 13 | 0.2111319 | 0.6830823 | -0.05132208 | 0.556951 | -0.6082731 | 0.3546299 | -0.5421621 | 0 | 0
135499/113 | B | positive | 22 | 13 | 0.2111319 | 0.6830321 | -0.05139116 | 0.5569517 | -0.6083428 | 0.3546513 | -0.5421912 | 8.492392e-10 | 4.633388e-10
135499/114 | A | joint | 30 | 25 | 0.1934116 | 2.145538 | 1.95729 | 0.447205 | 1.510085 | 1.48432 | -1.262135 | 0 | 0
135499/114 | A | signed | 30 | 20 | 0.3147551 | 1.605805 | 0.2898482 | 0.3950684 | -0.1052202 | 0.6960974 | -0.7673236 | 0 | 0
135499/114 | A | positive | 30 | 20 | 0.3147551 | 1.606179 | 0.2902105 | 0.3950625 | -0.104852 | 0.6959732 | -0.7672373 | 1.116942e-09 | 5.442995e-10
135499/114 | B | joint | 30 | 25 | 0.1934116 | 2.165593 | 0.6383598 | 0.4196057 | 0.218754 | 0.451799 | -1.720264 | 0 | 0
135499/114 | B | signed | 30 | 20 | 0.3147551 | 1.800299 | -0.2670881 | 0.3839655 | -0.6510535 | 0.2187081 | -1.979408 | 0 | 0
135499/114 | B | positive | 30 | 20 | 0.3147551 | 1.800345 | -0.2668727 | 0.3839636 | -0.6508362 | 0.2188545 | -1.979364 | 1.0635e-09 | 5.719783e-10
135499/199 | A | joint | 33 | 1 | 1.844871 | 3.389372 | 1.156003 | 0.1478845 | 1.008119 | 0.1301619 | -2.20719 | 0 | 0
135499/199 | A | signed | 33 | 1 | 1.844871 | 2.899995 | -0.1478211 | 0.05326977 | -0.2010908 | 0.07539333 | -2.999692 | 0 | 0
135499/199 | A | positive | 33 | 1 | 1.844871 | 2.899864 | -0.1479465 | 0.05326756 | -0.2012141 | 0.07538571 | -2.999683 | 1.342209e-09 | 6.746192e-10
135499/199 | B | joint | 33 | 1 | 1.844871 | 2.063614 | 0.2551224 | 0.1282659 | 0.1268566 | 0.05532932 | -2.125146 | 0 | 0
135499/199 | B | signed | 33 | 1 | 1.844871 | 1.896803 | -1.024815 | 0.03777202 | -1.062587 | -0.2859675 | -2.876909 | 0 | 0
135499/199 | B | positive | 33 | 1 | 1.844871 | 1.89652 | -1.025132 | 0.03777299 | -1.062905 | -0.2857751 | -2.877045 | 1.351927e-09 | 6.986266e-10
38709/86 | A | joint | 1 | none | N/A | 0 | -24.86353 | 0.07241062 | -24.93594 | -0.5951088 | -24.86353 | 0 | 0
38709/86 | A | signed | 1 | none | N/A | 0 | -17.46066 | 0.1037679 | -17.56443 | -0.3719722 | -17.46066 | 0 | 0
38709/86 | A | positive | 1 | none | N/A | 0 | -17.47792 | 0.1038861 | -17.5818 | -0.389461 | -17.47792 | 1.58927e-08 | 1.028063e-08
38709/86 | B | joint | 1 | none | N/A | 0 | -26.02565 | 0.06252385 | -26.08817 | -1.624939 | -26.02565 | 0 | 0
38709/86 | B | signed | 1 | none | N/A | 0 | -19.55415 | 0.08613317 | -19.64028 | -1.020948 | -19.55415 | 0 | 0
38709/86 | B | positive | 1 | none | N/A | 0 | -19.57899 | 0.08609676 | -19.66509 | -1.026898 | -19.57899 | 1.433286e-08 | 8.269506e-09
38709/167 | A | joint | 6 | 43 | 2.425351 | 3.918642 | -30.76118 | -0.212034 | -30.54915 | -2.257191 | -33.75391 | 0 | 0
38709/167 | A | signed | 6 | 43 | 2.425351 | 6.596583 | -24.1532 | 0.05850036 | -24.2117 | -2.055249 | -29.88018 | 0 | 0
38709/167 | A | positive | 6 | 43 | 2.425351 | 6.844517 | -23.60458 | 0.0562448 | -23.66082 | -2.015011 | -29.61497 | 3.868793e-09 | 2.445715e-09
38709/167 | B | joint | 6 | none | N/A | 0 | -38.70615 | -0.2557032 | -38.45045 | -2.593097 | -38.70615 | 0 | 0
38709/167 | B | signed | 6 | 43 | 2.425351 | 1.574946 | -30.63291 | 0.0116888 | -30.6446 | -2.130076 | -31.16832 | 0 | 0
38709/167 | B | positive | 6 | 43 | 2.425351 | 2.067846 | -29.70008 | 0.009777373 | -29.70986 | -2.090122 | -30.71759 | 4.386475e-09 | 2.367885e-09
38709/210 | A | joint | 10 | 44 | 0.4119651 | 1.417955 | -0.225454 | 1.83398 | -2.059434 | 2.192028 | -1.432682 | 0 | 0
38709/210 | A | signed | 10 | 44 | 0.4119651 | 1.969416 | 0.1395619 | 1.83353 | -1.693968 | 2.156899 | -1.659869 | 0 | 0
38709/210 | A | positive | 10 | 44 | 0.4119651 | 1.960544 | 0.1351469 | 1.833432 | -1.698285 | 2.153886 | -1.651031 | 1.738668e-09 | 1.389932e-09
38709/210 | B | joint | 10 | 42 | 0.4175393 | 0.4844152 | -0.6322437 | 1.69914 | -2.331384 | 1.738581 | -0.911752 | 0 | 0
38709/210 | B | signed | 10 | 43 | 0.4069732 | 0.7539483 | -0.3919343 | 1.700085 | -2.092019 | 1.710961 | -0.932585 | 0 | 0
38709/210 | B | positive | 10 | 43 | 0.4069732 | 0.7536739 | -0.3942865 | 1.699916 | -2.094202 | 1.712083 | -0.9342803 | 1.524973e-09 | 1.038902e-09

## Physical probe per exposure

Each fit uses the same frozen detector noise amplitude before and after perturbation. The positive fit is polished for differencing. The norm column for raw light is in whitened units. Other values are ratios.

Galaxy/disk | Pair | Exposure | Raw | Joint norm | Signed norm | Positive norm | Joint aligned | Signed aligned | Positive aligned | Tolerance
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | A | 0 | 0.7972037 | 1.042155 | 1.052758 | 1.050756 | 0.9227607 | 0.9496095 | 0.9483558 | 1.254462e-07
40818/147 | A | 1 | 0.825261 | 1.025535 | 1.046548 | 1.045915 | 0.9133284 | 0.9475169 | 0.9466295 | 1.211809e-07
40818/147 | B | 0 | 0.7408948 | 1.084997 | 1.119488 | 1.118098 | 0.9544847 | 1.009322 | 1.008538 | 1.349811e-07
40818/147 | B | 1 | 0.7427975 | 1.087913 | 1.121545 | 1.12013 | 0.9591424 | 1.011186 | 1.010222 | 1.346345e-07
40818/162 | A | 0 | 0.7431977 | 0.9872861 | 1.042224 | 1.041533 | 0.9213471 | 0.9759409 | 0.9758514 | 1.345638e-07
40818/162 | A | 1 | 0.7737941 | 0.9775127 | 1.029136 | 1.028836 | 0.9182932 | 0.9623781 | 0.9625305 | 1.292443e-07
40818/162 | B | 0 | 0.7444992 | 0.9886861 | 1.038516 | 1.037653 | 0.9213118 | 0.9722849 | 0.9722057 | 1.34329e-07
40818/162 | B | 1 | 0.7474499 | 0.985117 | 1.046789 | 1.046178 | 0.9219045 | 0.9796229 | 0.9796147 | 1.337989e-07
135499/113 | A | 0 | 0.6270842 | 0.9621843 | 0.9966561 | 0.996659 | 0.876558 | 0.9298166 | 0.9298151 | 1.594819e-07
135499/113 | A | 1 | 0.6333193 | 1.028504 | 1.055328 | 1.055339 | 0.9369079 | 0.9902855 | 0.990295 | 1.579114e-07
135499/113 | B | 0 | 0.6435382 | 1.010551 | 1.041476 | 1.041467 | 0.9255404 | 0.9825404 | 0.9825347 | 1.55404e-07
135499/113 | B | 1 | 0.6399613 | 1.007887 | 1.043051 | 1.043037 | 0.9173107 | 0.9837791 | 0.9837757 | 1.562716e-07
135499/114 | A | 0 | 0.5694996 | 1.012133 | 1.013964 | 1.013943 | 0.9386105 | 0.9242093 | 0.92419 | 1.75606e-07
135499/114 | A | 1 | 0.5970419 | 1.01849 | 1.012573 | 1.01256 | 0.9462242 | 0.9231927 | 0.9231871 | 1.675045e-07
135499/114 | B | 0 | 0.5861979 | 1.004157 | 1.020533 | 1.020529 | 0.9287611 | 0.9317136 | 0.93171 | 1.706048e-07
135499/114 | B | 1 | 0.5303453 | 1.011241 | 1.042198 | 1.042176 | 0.9161899 | 0.9259749 | 0.9259616 | 1.885712e-07
135499/199 | A | 0 | 0.8401399 | 0.8451824 | 0.9363494 | 0.9363538 | 0.7738714 | 0.8261994 | 0.8261994 | 1.190346e-07
135499/199 | A | 1 | 0.8559316 | 0.8506075 | 0.9341163 | 0.9341155 | 0.7792995 | 0.8310906 | 0.8310893 | 1.168388e-07
135499/199 | B | 0 | 0.8650413 | 0.8289518 | 0.912273 | 0.9122689 | 0.7665584 | 0.8236143 | 0.82361 | 1.15608e-07
135499/199 | B | 1 | 0.8434657 | 0.8440289 | 0.9239826 | 0.9239839 | 0.7746124 | 0.8178073 | 0.8178071 | 1.185652e-07
38709/86 | A | 0 | 1.044797 | 1.443639 | 1.263136 | 1.263875 | 0.3475112 | 0.4106932 | 0.4112991 | 9.573945e-08
38709/86 | A | 1 | 0.9563581 | 1.576766 | 1.314282 | 1.314637 | 0.2865569 | 0.4211483 | 0.4218966 | 1.045881e-07
38709/86 | B | 0 | 0.9917896 | 1.489916 | 1.282024 | 1.283355 | 0.3259673 | 0.415596 | 0.4158999 | 1.008537e-07
38709/86 | B | 1 | 0.9971261 | 1.570348 | 1.299873 | 1.300631 | 0.2793522 | 0.4287098 | 0.4290695 | 1.003136e-07
38709/167 | A | 0 | 3.61127 | 0.8935948 | 0.9378757 | 0.9371101 | 0.8799144 | 0.920489 | 0.9201558 | 2.769401e-08
38709/167 | A | 1 | 3.595421 | 0.8962428 | 0.9412113 | 0.9407197 | 0.8829496 | 0.9243132 | 0.9242539 | 2.781617e-08
38709/167 | B | 0 | 3.443563 | 0.9011587 | 0.9620459 | 0.9611924 | 0.8858027 | 0.9424132 | 0.9420932 | 2.904284e-08
38709/167 | B | 1 | 3.543244 | 0.899319 | 0.9533908 | 0.953275 | 0.884759 | 0.934422 | 0.9346452 | 2.822537e-08
38709/210 | A | 0 | 1.922747 | 1.006476 | 1.012457 | 1.012334 | 0.9805442 | 0.9872983 | 0.9872375 | 5.202342e-08
38709/210 | A | 1 | 1.933524 | 1.015509 | 1.026622 | 1.026608 | 0.9857875 | 0.9973614 | 0.997528 | 5.173499e-08
38709/210 | B | 0 | 1.674169 | 1.016864 | 1.027174 | 1.026983 | 0.9757551 | 0.984235 | 0.98391 | 5.974627e-08
38709/210 | B | 1 | 1.920692 | 1.012801 | 1.021325 | 1.021283 | 0.9833278 | 0.9920081 | 0.9919513 | 5.207766e-08

## Step and solver checks

All trial directions include both scenes. The physical probe uses controls. Whitened slope differences compare opposite signs at full and half step, forward and backward halving, and the centered estimates. A change counts only beyond summed slope errors and numerical tolerance. Changed face counts directions with a change in any step. The projection remainder is in hidden count units.

Set | Directions | Changed face | Opposite full | Opposite half | Forward halving | Backward halving | Centered halving | Max gap | Max slope error | Max remainder
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
Trials | 2880 | 2828/2880 | 2539/2880 | 2101/2880 | 1857/2880 | 2007/2880 | 2455/2880 | 1.732663e-22 | 6.751283e-11 | 3.545844e-08
Probe | 32 | 29/32 | 29/32 | 23/32 | 24/32 | 20/32 | 26/32 | 1.090356e-22 | 5.996987e-11 | 1.998399e-08

Reproduced 64 original fits. Largest polished baseline gap 1.35498e-22. Positive transfer differs from signed beyond the optimization allowance in 2880/2880 unit trial directions. Trial counts are dependent.
