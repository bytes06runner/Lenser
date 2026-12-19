# Does modelling the fitted source response help?

D-291 · [Source intervention](P6_arc_absorb.md) · Same scene pairs. Given uses simulated deflections. Full estimates the lens and source from one image. Raw and transferred use identical weights. Reference reproduces the D-289 likelihood.

COSMOS | Lens | Method | Error (″) | Gap | Injected peak | Control peak | Near
---|---|---|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_transfer_v1_0.json) | full | reference | 1.1424 | -5.3253 | -5.4746 | -5.5432 | no
[40818](../../results/p6/s3_arc_transfer_v1_0.json) | full | raw | 1.1424 | -5.2112 | -4.7564 | -5.3526 | no
[40818](../../results/p6/s3_arc_transfer_v1_0.json) | full | transferred | 1.8454 | -4.0513 | +1.9762 | +1.4717 | no
[40818](../../results/p6/s3_arc_transfer_v1_0.json) | given | reference | 1.4599 | -5.0365 | -2.0982 | -4.9524 | no
[40818](../../results/p6/s3_arc_transfer_v1_0.json) | given | raw | 1.4599 | -5.2120 | -1.0672 | -4.4732 | no
[40818](../../results/p6/s3_arc_transfer_v1_0.json) | given | transferred | 1.4599 | -5.6323 | +5.0721 | +0.5360 | no
[135499](../../results/p6/s3_arc_transfer_v1_1.json) | full | reference | 1.3952 | -2.1037 | -2.9421 | -2.6431 | no
[135499](../../results/p6/s3_arc_transfer_v1_1.json) | full | raw | 1.3952 | -2.0683 | -2.8277 | -2.4799 | no
[135499](../../results/p6/s3_arc_transfer_v1_1.json) | full | transferred | 1.8352 | -2.4160 | +0.5984 | +0.3167 | no
[135499](../../results/p6/s3_arc_transfer_v1_1.json) | given | reference | 0.2419 | +0.1630 | +1.2047 | -2.0603 | yes
[135499](../../results/p6/s3_arc_transfer_v1_1.json) | given | raw | 0.2419 | +0.1426 | +1.4553 | -1.8616 | yes
[135499](../../results/p6/s3_arc_transfer_v1_1.json) | given | transferred | 0.6958 | -0.3270 | +4.8445 | +1.5064 | no
[38709](../../results/p6/s3_arc_transfer_v1_2.json) | full | reference | 1.5319 | -34.5955 | -23.8001 | -22.7470 | no
[38709](../../results/p6/s3_arc_transfer_v1_2.json) | full | raw | 1.5319 | -36.5397 | -23.8769 | -23.4695 | no
[38709](../../results/p6/s3_arc_transfer_v1_2.json) | full | transferred | 0.2817 | +0.1497 | -1.3373 | -1.2292 | yes
[38709](../../results/p6/s3_arc_transfer_v1_2.json) | given | reference | 2.6393 | -27.2908 | -24.2982 | -22.3516 | no
[38709](../../results/p6/s3_arc_transfer_v1_2.json) | given | raw | 2.6393 | -28.3768 | -24.3245 | -22.3664 | no
[38709](../../results/p6/s3_arc_transfer_v1_2.json) | given | transferred | 0.2817 | +1.9648 | +3.8391 | -1.8882 | yes

Near means within 0.3 arcsec. No alarm threshold. Scores use correlated residuals. Their scale has no significance interpretation.

## Known injection check after ranking

COSMOS | Lens | Predicted alignment | Measured alignment | Predicted remaining | Measured remaining
---|---|---:|---:|---:|---:
40818 | full | 0.51361 | 0.51361 | 0.46034 | 0.46034
40818 | given | 0.50912 | 0.50913 | 0.46457 | 0.46457
135499 | full | 0.57798 | 0.57796 | 0.40111 | 0.40111
135499 | given | 0.57843 | 0.57844 | 0.40029 | 0.40029
38709 | full | 0.84092 | 0.84093 | 0.14740 | 0.14740
38709 | given | 0.83775 | 0.83774 | 0.15073 | 0.15072

Alignment is projected response along the true change. Remaining compares squared weighted residual lengths. Proximity of scalar summaries does not verify every candidate vector.
