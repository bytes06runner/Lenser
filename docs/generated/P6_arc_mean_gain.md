# Does partial protection preserve the injected halo?

D-349 · [Archive](../../results/p6/s3_arc_mean_gain_v1.json) · [Method](../research/P6_arc_bank_error.md) · [Hard constraint](P6_arc_bank_error.md)

Soft high-overlap screen **fail**. Control contrast error below all required alternatives in 4/6 groups. Simulated development diagnostics only.

All counts compare with no correction. Control peaks cover every disk. Position, frozen signed response and paired change after refit cover near injections only. Absolute drift is the median absolute change of the correction at the nearest trial, in score units. Template loss is the median across images and disks of removed power divided by modeled target power. The hard arm rejects the modeled bank algebraically.

Method | Lower error | Peak no higher | Closer | Frozen preserved | Refit preserved | Absolute drift | Template loss
---|---:|---:|---:|---:|---:|---:|---:
high | 6/6 | 8/16 | 2/6 | 1/6 | 2/6 | 0.1033051 | —
mean_only | 6/6 | 8/16 | 2/6 | 0/6 | 4/6 | 0.0768449 | 0.0078236
soft_low | 6/6 | 10/16 | 3/6 | 2/6 | 3/6 | 0.0872791 | 0.006366
soft_high | 6/6 | 8/16 | 2/6 | 0/6 | 4/6 | 0.0767878 | 0.0077753

## Mean squared error of smooth control score differences

Group | none | self | low | high | mean_only | soft_low | soft_high
---|---:|---:|---:|---:|---:|---:|---:
38709 A | 1.0482870 | 0.8981299 | 1.1815746 | 0.6343799 | 0.3384832 | 0.2958718 | 0.3383531
38709 B | 1.1364843 | 0.7924961 | 1.2355224 | 0.8990028 | 0.4382818 | 0.3365914 | 0.4383001
40818 A | 1.2672853 | 1.0800767 | 1.3251355 | 1.2334957 | 0.9072861 | 0.9597138 | 0.9074678
40818 B | 3.1336398 | 2.7570518 | 2.9354085 | 2.8593736 | 2.1538084 | 2.4785207 | 2.1539439
135499 A | 0.6112335 | 0.5220583 | 0.4078557 | 0.3847865 | 0.0190217 | 0.0419101 | 0.0190829
135499 B | 0.5755903 | 0.5076165 | 0.3886550 | 0.4077430 | 0.0604575 | 0.0615891 | 0.0605417

## Near sites

Galaxy | Stream | Disk | Method | Control peak | Distance in arcsec | Frozen | Paired change
---|---|---|---|---:|---:|---:|---:
135499 | A | 113 | none | 0.1543546 | 0.2342716 | 0.0267276 | 0.0261995
135499 | A | 113 | high | 0.2470036 | 0.2342716 | 0.0265300 | -0.0041878
135499 | A | 113 | soft_high | 0.2309976 | 0.2342716 | 0.0263059 | 0.0292131
135499 | A | 114 | none | 1.1367076 | 0.3042329 | 0.0285699 | -0.1794422
135499 | A | 114 | high | 1.0636644 | 0.3147551 | 0.0282417 | -0.2249587
135499 | A | 114 | soft_high | 0.3630363 | 0.3440697 | 0.0270069 | -0.1138384
135499 | B | 113 | none | 0.1401034 | 0.2742641 | 0.0284596 | -0.0355551
135499 | B | 113 | high | 0.0955802 | 0.2560064 | 0.0279798 | -0.1642314
135499 | B | 113 | soft_high | 0.0762276 | 0.2630630 | 0.0270635 | 0.0014908
135499 | B | 114 | none | 0.4627998 | 0.2758747 | 0.0260952 | 0.0645556
135499 | B | 114 | high | 0.5770967 | 0.2383142 | 0.0256808 | -0.0133783
135499 | B | 114 | soft_high | 0.2247254 | 0.3440697 | 0.0240427 | -0.0490048
38709 | A | 210 | none | 0.6695472 | 0.3042021 | 0.5273691 | 0.1475820
38709 | A | 210 | high | 0.9730842 | 0.3544200 | 0.5270089 | 0.5948888
38709 | A | 210 | soft_high | 1.1280714 | 0.2413027 | 0.5248388 | 0.3853575
38709 | B | 210 | none | 0.2432618 | 0.1282203 | 0.5306384 | 0.4565703
38709 | B | 210 | high | 0.2661508 | 0.1282203 | 0.5337782 | 0.5915430
38709 | B | 210 | soft_high | 0.2973288 | 0.1282203 | 0.5239768 | 0.3685984
