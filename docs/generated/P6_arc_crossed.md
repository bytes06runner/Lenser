# Does the combined correction change the winner?

D-287 · `scripts/s3_arc_crossed.py --report` · [Lens fit](P6_arc_slope.md) · [Source prior](P6_arc_adapt.md). Same development images and matched detector. Gap is best nearby minus best distant score, after ranking all positions. The post hoc combined arm is isothermal plus adaptive.

COSMOS | Lens | Prior | Control loss | Injection loss | Control peak | Gap | Error (arcsec) | Near
---|---|---|---:|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_crossed_v1_0.json) | free | original | 5.5704 | 6.6926 | 2.3628 | -3.9140 | 1.5138 | no
[40818](../../results/p6/s3_arc_crossed_v1_0.json) | free | adaptive | 5.5086 | 6.4275 | 2.0303 | -2.7853 | 1.5138 | no
[40818](../../results/p6/s3_arc_crossed_v1_0.json) | free | relaxed | 5.5144 | 6.2469 | 1.5065 | -1.7481 | 1.5138 | no
[40818](../../results/p6/s3_arc_crossed_v1_0.json) | isothermal | original | 5.5561 | 5.5068 | 2.1575 | -1.9107 | 1.8454 | no
[40818](../../results/p6/s3_arc_crossed_v1_0.json) | isothermal | adaptive | 5.4938 | 5.4559 | 1.8141 | -1.7645 | 1.8454 | no
[40818](../../results/p6/s3_arc_crossed_v1_0.json) | isothermal | relaxed | 5.5054 | 5.4846 | 1.3845 | -1.3549 | 1.8454 | no
[135499](../../results/p6/s3_arc_crossed_v1_1.json) | free | original | 5.1417 | 5.1422 | 0.7289 | -0.6960 | 1.8352 | no
[135499](../../results/p6/s3_arc_crossed_v1_1.json) | free | adaptive | 5.0884 | 5.0772 | 0.5533 | -0.5495 | 1.8352 | no
[135499](../../results/p6/s3_arc_crossed_v1_1.json) | free | relaxed | 5.1249 | 5.1107 | 0.4318 | -0.5669 | 1.8352 | no
[135499](../../results/p6/s3_arc_crossed_v1_1.json) | isothermal | original | 5.1245 | 5.1042 | 0.4158 | -0.4740 | 1.8352 | no
[135499](../../results/p6/s3_arc_crossed_v1_1.json) | isothermal | adaptive | 5.0768 | 5.0532 | 0.3653 | -0.3941 | 1.7618 | no
[135499](../../results/p6/s3_arc_crossed_v1_1.json) | isothermal | relaxed | 5.1149 | 5.0895 | 0.3210 | -0.4743 | 1.7618 | no
[38709](../../results/p6/s3_arc_crossed_v1_2.json) | free | original | 6.2522 | 6.5281 | 1.9759 | -2.8658 | 0.3862 | no
[38709](../../results/p6/s3_arc_crossed_v1_2.json) | free | adaptive | 5.7439 | 5.9575 | 2.1481 | -0.8608 | 0.3722 | no
[38709](../../results/p6/s3_arc_crossed_v1_2.json) | free | relaxed | 5.8094 | 6.0160 | 2.2837 | -0.9846 | 0.7448 | no
[38709](../../results/p6/s3_arc_crossed_v1_2.json) | isothermal | original | 6.3776 | 6.2348 | 1.7549 | -2.7497 | 0.3862 | no
[38709](../../results/p6/s3_arc_crossed_v1_2.json) | isothermal | adaptive | 5.8423 | 5.6858 | 2.0340 | -1.1150 | 0.7448 | no
[38709](../../results/p6/s3_arc_crossed_v1_2.json) | isothermal | relaxed | 5.8948 | 5.7639 | 1.8826 | -1.0469 | 0.7448 | no

Location tolerance 0.3 arcsec. Loss includes uncertainty. Scores are uncalibrated, and the same galaxies appear throughout.
