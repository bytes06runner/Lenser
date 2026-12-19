# How much of the injected change follows the fitted source?

D-290 · [Fitted searches](P6_arc_restore.md). All scores use the same noisy injection. Only the light fit changes. Both lens choices retain their original estimated translation, scale and weights. Given uses simulated deflections. Full uses estimated deflections.

COSMOS | Lens | Noise in light fit | Error without (″) | Error with (″) | Gap without | Gap with | Aligned | Residual energy ratio
---|---|---|---:|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_absorb_v1_0.json) | given | clean | 0.1144 | 1.0378 | +0.3139 | -6.1550 | 0.5091 | 0.4647
[40818](../../results/p6/s3_arc_absorb_v1_0.json) | given | noisy | 0.1144 | 1.4599 | +2.1712 | -5.0365 | 0.5091 | 0.4646
[40818](../../results/p6/s3_arc_absorb_v1_0.json) | full | clean | 0.9016 | 1.0378 | -0.9820 | -6.8755 | 0.5136 | 0.4604
[40818](../../results/p6/s3_arc_absorb_v1_0.json) | full | noisy | 0.1144 | 1.1424 | +1.4117 | -5.3253 | 0.5136 | 0.4603
[135499](../../results/p6/s3_arc_absorb_v1_1.json) | given | clean | 0.1577 | 0.6597 | +1.0796 | -0.4936 | 0.5785 | 0.4003
[135499](../../results/p6/s3_arc_absorb_v1_1.json) | given | noisy | 0.0507 | 0.2419 | +1.6006 | +0.1630 | 0.5784 | 0.4003
[135499](../../results/p6/s3_arc_absorb_v1_1.json) | full | clean | 0.3804 | 0.7850 | -0.8254 | -2.0185 | 0.5780 | 0.4011
[135499](../../results/p6/s3_arc_absorb_v1_1.json) | full | noisy | 0.1031 | 1.3952 | +0.6517 | -2.1037 | 0.5780 | 0.4011
[38709](../../results/p6/s3_arc_absorb_v1_2.json) | given | clean | 0.0970 | 2.8385 | +22.4320 | -35.8492 | 0.8380 | 0.1504
[38709](../../results/p6/s3_arc_absorb_v1_2.json) | given | noisy | 0.0565 | 2.6393 | +15.0487 | -27.2908 | 0.8377 | 0.1507
[38709](../../results/p6/s3_arc_absorb_v1_2.json) | full | clean | 0.0565 | 2.8385 | +17.5220 | -44.1938 | 0.8411 | 0.1471
[38709](../../results/p6/s3_arc_absorb_v1_2.json) | full | noisy | 0.0565 | 1.5319 | +10.3432 | -34.5955 | 0.8409 | 0.1474

Without and with refer to including the injection in the light fit. Noisy pairs share the injected exposure’s exact additive noise, including its shot term. Aligned projects the change in the predicted smooth image onto the injected change, divided by its squared length. Residual energy compares squared lengths after subtracting this response and before. Both use the same pixel weights. This intervention needs simulation truth.
