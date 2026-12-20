# Local protection for small changes in halo position

D-353 · [Archive](../../results/p6/s3_arc_local_gain_v1.json) · [Method](../research/P6_arc_bank_error.md) · Selected development disks, not a blind search.

Local high-overlap screen **fail**. Lower smooth contrast error than each required alternative in 0/6 groups. All counts below compare with unchanged scores. Peaks use every control disk. Other counts and median distances use nearby injections. Response comparisons use the trial nearest the simulated position.

Method | Control peak no higher | Closer | Frozen preserved | Refit preserved | Median distance (arcsec)
---|---:|---:|---:|---:|---:
none | — | — | — | — | 0.2750694
self | 12/16 | 2/6 | 6/6 | 3/6 | 0.2562892
high | 8/16 | 2/6 | 1/6 | 2/6 | 0.2471603
soft_high | 8/16 | 2/6 | 0/6 | 4/6 | 0.2521829
trial | 9/16 | 2/6 | 2/6 | 4/6 | 0.2521829
local_low | 10/16 | 3/6 | 3/6 | 3/6 | 0.2521829
local_high | 9/16 | 2/6 | 2/6 | 4/6 | 0.2521829

## Smooth contrast error by galaxy and exposure

Group | none | self | high | soft_high | trial | local_low | local_high
---|---:|---:|---:|---:|---:|---:|---:
38709 A | 1.0482870 | 0.8981299 | 0.6343799 | 0.3383531 | 0.4463568 | 0.3518629 | 0.3744865
38709 B | 1.1364843 | 0.7924961 | 0.8990028 | 0.4383001 | 0.5810474 | 0.5634926 | 0.4637805
40818 A | 1.2672853 | 1.0800767 | 1.2334957 | 0.9074678 | 0.8848969 | 0.9552416 | 0.9885192
40818 B | 3.1336398 | 2.7570518 | 2.8593736 | 2.1539439 | 2.2317417 | 2.5363878 | 2.1841390
135499 A | 0.6112335 | 0.5220583 | 0.3847865 | 0.0190829 | 0.0231965 | 0.2843386 | 0.2484666
135499 B | 0.5755903 | 0.5076165 | 0.4077430 | 0.0605417 | 0.0591986 | 0.2751869 | 0.2537478

## Local high versus unchanged per nearby injection

Galaxy | Stream | Site | Unchanged distance | Local distance | Frozen change | Refit change
---|---|---|---:|---:|---:|---:
135499 | A | 113 | 0.2342716 | 0.2342716 | -0.0002987 | 0.0056872
135499 | A | 114 | 0.3042329 | 0.3440697 | -0.0006320 | 0.0555486
135499 | B | 113 | 0.2742641 | 0.2630630 | -0.0015811 | 0.0492379
135499 | B | 114 | 0.2758747 | 0.3440697 | -0.0007133 | -0.0932592
38709 | A | 210 | 0.3042021 | 0.2413027 | 0.0026021 | 0.4348072
38709 | B | 210 | 0.1282203 | 0.1282203 | 0.0023458 | -0.0863628
