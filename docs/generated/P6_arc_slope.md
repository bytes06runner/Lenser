# Does a simpler smooth-lens fit help?

D-285 · `scripts/s3_arc_slope.py --report` · [Original matched cut](P6_arc_context.md). Same controls, grid, detector windows and masses. Restricted removes the radial slope adjustment from the fit and its uncertainty. Best selects the lower exterior loss between the original fit and a free fit restarted from the restricted solution. No target counts enter this choice.

COSMOS | Method | Control loss | Injected loss | Control peak | Injected peak | Error (arcsec) | Near
---|---|---:|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_slope_v1_0.json) | original | 5.5704 | 6.6926 | 2.3628 | 4.8397 | 1.5138 | no
[40818](../../results/p6/s3_arc_slope_v1_0.json) | restricted | 5.5561 | 5.5068 | 2.1575 | 1.7829 | 1.8454 | no
[40818](../../results/p6/s3_arc_slope_v1_0.json) | best | 5.5557 | 5.5048 | 2.1791 | 1.7767 | 1.8454 | no
[135499](../../results/p6/s3_arc_slope_v1_1.json) | original | 5.1417 | 5.1422 | 0.7289 | 1.0652 | 1.8352 | no
[135499](../../results/p6/s3_arc_slope_v1_1.json) | restricted | 5.1245 | 5.1042 | 0.4158 | 0.8607 | 1.8352 | no
[135499](../../results/p6/s3_arc_slope_v1_1.json) | best | 5.1379 | 5.1421 | 0.6977 | 1.0693 | 1.8352 | no
[38709](../../results/p6/s3_arc_slope_v1_2.json) | original | 6.2522 | 6.5281 | 1.9759 | 7.0169 | 0.3862 | no
[38709](../../results/p6/s3_arc_slope_v1_2.json) | restricted | 6.3776 | 6.2348 | 1.7549 | 5.0779 | 0.3862 | no
[38709](../../results/p6/s3_arc_slope_v1_2.json) | best | 6.3774 | 6.2355 | 1.7959 | 4.9483 | 0.3862 | no

Restart selected on 8/12 exterior fits. Failed alternatives 0. Restricted fits at another lens bound 0. Location tolerance 0.3 arcsec. A maximum is always returned for complete maps. Neither score scale is calibrated for alarms.
