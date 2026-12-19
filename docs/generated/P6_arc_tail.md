# What drives the largest false peaks?

D-301 · [Calibration maps](../../results/p6/s3_arc_modes_v1_cal.json) · [Fixed directions](../../results/p6/s3_arc_tail_v1.json) · [Interpretation](../research/P6_arc_tail.md)

Previously examined no-halo simulations. Each method keeps its own selected site and mass. Only strict exceedances and ties at each locked cutoff appear in the score table. Boundary cases did not trigger. Terms are signed contributions to the archived score.

COSMOS | Method | Role | Index | Score | Noise | Light refit | Fit vs projection | Lens family | Light grid | Cost
---|---|---|---:|---:|---:|---:|---:|---:|---:|---:
17088 | expanded | boundary | 2 | +9.8545 | +0.2396 | -0.1097 | +0.4505 | -0.1162 | +12.6062 | -3.2157
106815 | original | boundary | 170 | +19.9338 | +8.1229 | -1.4985 | +0.4469 | +22.6122 | +11.9954 | -21.7451
138303 | expanded | alarm | 171 | +101.7145 | +5.6988 | -0.3579 | +103.5289 | +0.3785 | -1.6249 | -5.9089
138303 | original | alarm | 171 | +118.0122 | +7.1921 | -0.4445 | +119.1373 | +0.1136 | -0.7514 | -7.2349
84163 | expanded | alarm | 233 | +48.4960 | +2.6271 | +0.0526 | +50.4549 | +0.0584 | +0.3555 | -5.0526
84163 | original | alarm | 233 | +71.4215 | +9.1184 | -0.2540 | +69.9505 | +0.6687 | +0.7021 | -8.7642
142721 | expanded | alarm | 237 | +139.2506 | -0.0865 | -0.0214 | +151.6454 | -0.9258 | +1.0016 | -12.3628
142721 | original | alarm | 235 | +144.2696 | +3.4588 | -0.1294 | +157.4807 | +0.5723 | -1.7407 | -15.3721
43992 | expanded | alarm | 43 | +47.7284 | +3.2897 | -0.7725 | +48.4720 | -0.0792 | -0.7366 | -2.4450
43992 | original | alarm | 43 | +46.8806 | +3.3485 | -0.7485 | +47.7608 | -0.0420 | -0.9031 | -2.5351

## Refit the same noisy light at each mapping

Signed smooth mismatch at the same directions. Base uses the original grid. Wide doubles the extent. Fine halves the spacing at the original extent. Continuous supplies simulator brightness at the mapped rays. Negative values oppose the template.

COSMOS | Method | Rays | Base | Wide | Fine | Continuous | Wide change vs exact¹ | Fine change vs exact¹
---|---|---|---:|---:|---:|---:|---:|---:
17088 | expanded | fitted | +12.8307 | +12.8200 | +4.4853 | +0.0368 | +0.0037 | +1.8700
17088 | expanded | projected | +12.5508 | +12.5369 | +2.3505 | -0.2228 | +0.0005 | +0.0151
17088 | expanded | exact | +12.7256 | +12.7112 | +2.5102 | +0.0000 | +0.0000 | +0.0000
106815 | original | fitted | +33.5560 | +33.5562 | +7.3679 | +23.4265 | -0.0003 | -10.7085
106815 | original | projected | +33.3609 | +33.3613 | +7.1786 | +22.8821 | -0.0002 | -10.7028
106815 | original | exact | +10.6254 | +10.6260 | -4.8542 | -0.0000 | +0.0000 | +0.0000
138303 | expanded | fitted | +101.9246 | +101.9247 | +79.4004 | -77.4556 | +0.0001 | -21.7798
138303 | expanded | projected | -2.2357 | -2.2357 | -3.0679 | +0.2138 | -0.0001 | -0.0878
138303 | expanded | exact | -2.6549 | -2.6550 | -3.3994 | +0.0000 | +0.0000 | +0.0000
138303 | original | fitted | +118.0550 | +118.0550 | +91.1618 | -11.4697 | +0.0000 | -25.5434
138303 | original | projected | -0.7810 | -0.7811 | -2.2729 | -0.0153 | -0.0001 | -0.1421
138303 | original | exact | -0.9016 | -0.9016 | -2.2514 | +0.0000 | +0.0000 | +0.0000
84163 | expanded | fitted | +50.9214 | +50.9213 | +46.0169 | +52.3400 | +0.0000 | -4.3135
84163 | expanded | projected | -0.1464 | -0.1465 | -0.6798 | -0.0689 | -0.0000 | +0.0576
84163 | expanded | exact | -0.2155 | -0.2155 | -0.8065 | -0.0000 | +0.0000 | +0.0000
84163 | original | fitted | +71.0673 | +71.0672 | +57.3073 | +43.8664 | +0.0000 | -12.4666
84163 | original | projected | -1.0015 | -1.0017 | -2.3422 | +0.8604 | -0.0001 | -0.0474
84163 | original | exact | -1.7082 | -1.7082 | -3.0015 | -0.0000 | +0.0000 | +0.0000
142721 | expanded | fitted | +151.6999 | +151.6998 | +111.9110 | +159.4705 | -0.0000 | -37.6390
142721 | expanded | projected | +0.4800 | +0.4803 | -1.4331 | -0.6609 | +0.0004 | +0.2369
142721 | expanded | exact | +1.3748 | +1.3747 | -0.7751 | -0.0000 | +0.0000 | +0.0000
142721 | original | fitted | +156.1830 | +156.1827 | +121.8617 | +159.1936 | -0.0007 | -36.1482
142721 | original | projected | -2.5459 | -2.5457 | -1.0832 | +0.6195 | -0.0003 | -0.3643
142721 | original | exact | -3.1323 | -3.1319 | -1.3053 | +0.0000 | +0.0000 | +0.0000
43992 | expanded | fitted | +46.8838 | +46.8838 | +40.2888 | +60.9000 | +0.0002 | -6.3730
43992 | expanded | projected | -0.8959 | -0.8961 | -1.1006 | -0.1203 | -0.0001 | +0.0173
43992 | expanded | exact | -0.8171 | -0.8172 | -1.0391 | +0.0000 | +0.0000 | +0.0000
43992 | original | fitted | +46.0672 | +46.0672 | +39.7164 | +58.4008 | +0.0002 | -6.0711
43992 | original | projected | -0.9826 | -0.9828 | -1.2566 | -0.0564 | -0.0001 | +0.0057
43992 | original | exact | -0.9432 | -0.9433 | -1.2229 | +0.0000 | +0.0000 | +0.0000

¹ Grid change from base at these rays minus the same change at exact rays.

## Whole crop and source coverage

MSE uses the weighted error against the noise-free image after fitting noisy data. Missing support weights the deficit of interpolation weights by positive true brightness and throughput. It is a geometry diagnostic. Outside marks a coefficient outside the box before bounded projection.

COSMOS | Outside | Rays | Base MSE | Wide MSE | Fine MSE | Base missing | Wide missing | Fine missing
---|---|---|---:|---:|---:|---:|---:|---:
17088 | False | fitted | 0.32912 | 0.329541 | 0.238323 | 1.67106e-18 | 1.78781e-18 | 1.56086e-18
17088 | False | projected | 0.336782 | 0.337267 | 0.229964 | 1.54056e-18 | 1.53293e-18 | 1.59303e-18
17088 | False | exact | 0.336884 | 0.337374 | 0.229808 | 1.59603e-18 | 1.34232e-18 | 1.60677e-18
106815 | False | fitted | 0.290988 | 0.29099 | 0.326702 | 1.49793e-18 | 1.61853e-18 | 1.88084e-18
106815 | False | projected | 0.290902 | 0.290903 | 0.328429 | 1.43141e-18 | 1.54182e-18 | 1.69815e-18
106815 | False | exact | 0.268819 | 0.268817 | 0.311947 | 1.59744e-18 | 1.49168e-18 | 1.7116e-18
138303 | False | fitted | 7.0239 | 7.02389 | 4.26948 | 1.68895e-18 | 1.75278e-18 | 1.90721e-18
138303 | False | projected | 0.294482 | 0.294494 | 0.261842 | 1.76411e-18 | 1.69109e-18 | 1.60731e-18
138303 | False | exact | 0.292475 | 0.292485 | 0.261067 | 1.68747e-18 | 1.67488e-18 | 1.75141e-18
84163 | False | fitted | 2.54637 | 2.54637 | 1.53481 | 1.75134e-18 | 1.85858e-18 | 1.80907e-18
84163 | False | projected | 0.247872 | 0.247885 | 0.262525 | 1.78245e-18 | 1.77685e-18 | 1.59307e-18
84163 | False | exact | 0.247904 | 0.247917 | 0.262542 | 1.70956e-18 | 1.60495e-18 | 1.50813e-18
142721 | False | fitted | 2.23241 | 2.23241 | 1.33287 | 1.63914e-18 | 1.89293e-18 | 1.82372e-18
142721 | False | projected | 0.396853 | 0.396853 | 0.456996 | 1.716e-18 | 1.69741e-18 | 1.57529e-18
142721 | False | exact | 0.396857 | 0.396858 | 0.456882 | 1.67165e-18 | 1.80763e-18 | 1.63126e-18
43992 | False | fitted | 1.79822 | 1.79822 | 1.20784 | 1.63827e-18 | 1.73071e-18 | 1.64465e-18
43992 | False | projected | 0.219835 | 0.219841 | 0.221608 | 1.69349e-18 | 1.72009e-18 | 1.77818e-18
43992 | False | exact | 0.219706 | 0.219711 | 0.221532 | 1.69799e-18 | 1.83911e-18 | 1.67325e-18

## Strict alarms only

For each method count smaller absolute smooth mismatch versus its own base fitted-ray result. The projection and exact mapping retain the original grid. Wide and fine retain the fitted rays. The medians are absolute projections of the smooth error.

Method | Intervention | Smaller | Median magnitude | Median MSE
---|---|---:|---:|---:
expanded | fitted base | — | 76.42302 | 2.38939
expanded | fitted wide | 2/4 | 76.42302 | 2.38939
expanded | fitted fine | 4/4 | 62.70862 | 1.43384
expanded | projected base | 4/4 | 0.68792 | 0.271177
expanded | exact base | 4/4 | 1.09591 | 0.270189
original | fitted base | — | 94.56112 | 2.38939
original | fitted wide | 3/4 | 94.56110 | 2.38939
original | fitted fine | 4/4 | 74.23457 | 1.43384
original | projected base | 4/4 | 0.99205 | 0.271177
original | exact base | 4/4 | 1.32568 | 0.270189

All comparisons condition on peaks chosen on these controls. No reranking, new alarms or detection estimates.
