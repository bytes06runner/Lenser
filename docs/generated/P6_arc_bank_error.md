# Predicting reconstruction error across small-halo positions

D-343 · [Predictions](../../results/p6/s3_arc_bank_error_v1.json) · [Base maps](../../results/p6/s3_arc_fine_disk_v1.json) · [Method](../research/P6_arc_bank_error.md)

High-overlap screen **fail**. Control error lower than every alternative in 2/6 galaxy and exposure groups. Development diagnostics only.

All comparisons below use unchanged disk-only scores as baseline. Peak counts all control disks. Distance, frozen response and refit change use nearby injections. The latter two compare signed scores at the trial nearest to the injection. Equal counts as preserved, not closer.

Method | Lower smooth MSE | Control peak no higher | Winner closer | Frozen preserved | Refit preserved
---|---:|---:|---:|---:|---:
self | 6/6 | 12/16 | 2/6 | 6/6 | 3/6
low | 3/6 | 7/16 | 3/6 | 2/6 | 3/6
high | 6/6 | 8/16 | 2/6 | 1/6 | 2/6

## Control mean squared error of signed offset contrasts

Galaxy | Stream | none | self | low | high
---|---|---:|---:|---:|---:
38709 | A | 1.0482870 | 0.8981299 | 1.1815746 | 0.6343799
38709 | B | 1.1364843 | 0.7924961 | 1.2355224 | 0.8990028
40818 | A | 1.2672853 | 1.0800767 | 1.3251355 | 1.2334957
40818 | B | 3.1336398 | 2.7570518 | 2.9354085 | 2.8593736
135499 | A | 0.6112335 | 0.5220583 | 0.4078557 | 0.3847865
135499 | B | 0.5755903 | 0.5076165 | 0.3886550 | 0.4077430

## Near sites by method

Distances in arcsec. The same simulated galaxies and sites recur. Peak is the maximum local control score, not a thresholded alarm.

Galaxy | Stream | Site | Method | Peak | Distance | Frozen | Refit change
---|---|---|---|---:|---:|---:|---:
135499 | A | 113 | none | 0.1543546 | 0.2342716 | 0.0267276 | 0.0261995
135499 | A | 113 | self | 0.2236920 | 0.2342716 | 0.0267276 | 0.0267671
135499 | A | 113 | low | 0.2120131 | 0.2342716 | 0.0264363 | 0.0231286
135499 | A | 113 | high | 0.2470036 | 0.2342716 | 0.0265300 | -0.0041878
135499 | A | 114 | none | 1.1367076 | 0.3042329 | 0.0285699 | -0.1794422
135499 | A | 114 | self | 1.1193851 | 0.3042329 | 0.0285699 | -0.1991988
135499 | A | 114 | low | 1.0221554 | 0.3042329 | 0.0285104 | -0.1373588
135499 | A | 114 | high | 1.0636644 | 0.3147551 | 0.0282417 | -0.2249587
135499 | B | 113 | none | 0.1401034 | 0.2742641 | 0.0284596 | -0.0355551
135499 | B | 113 | self | 0.1197895 | 0.2742641 | 0.0284596 | -0.0190459
135499 | B | 113 | low | 0.1431531 | 0.2111319 | 0.0284068 | -0.0184961
135499 | B | 113 | high | 0.0955802 | 0.2560064 | 0.0279798 | -0.1642314
135499 | B | 114 | none | 0.4627998 | 0.2758747 | 0.0260952 | 0.0645556
135499 | B | 114 | self | 0.4132122 | 0.2383142 | 0.0260952 | 0.0646371
135499 | B | 114 | low | 0.5679183 | 0.3147551 | 0.0255845 | -0.0062497
135499 | B | 114 | high | 0.5770967 | 0.2383142 | 0.0256808 | -0.0133783
38709 | A | 210 | none | 0.6695472 | 0.3042021 | 0.5273691 | 0.1475820
38709 | A | 210 | self | 0.7804423 | 0.3021616 | 0.5273691 | -0.0208343
38709 | A | 210 | low | 0.6724486 | 0.2413027 | 0.5273877 | 0.2208115
38709 | A | 210 | high | 0.9730842 | 0.3544200 | 0.5270089 | 0.5948888
38709 | B | 210 | none | 0.2432618 | 0.1282203 | 0.5306384 | 0.4565703
38709 | B | 210 | self | 0.1255913 | 0.1282203 | 0.5306384 | 0.4257099
38709 | B | 210 | low | 0.2363922 | 0.0946879 | 0.5331741 | 0.2544792
38709 | B | 210 | high | 0.2661508 | 0.1282203 | 0.5337782 | 0.5915430
