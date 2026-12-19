# Where does the full-image location change?

D-289 · [Supplied-model diagnostic](P6_arc_oracle.md). Given uses simulated smooth deflection with an estimated source. Full uses an estimated lens. Horizontal and vertical name the omitted windows in the lens fit. All light fits use the full exposure. Consensus averages the three inferred-lens log ratios before maximizing.

COSMOS | Model | Error (″) | Gap | Injected peak | Control peak | Near
---|---|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_restore_v1_0.json) | supplied | 0.1144 | +0.1636 | +5.6284 | +0.8159 | yes
[40818](../../results/p6/s3_arc_restore_v1_0.json) | given | 1.4599 | -5.0365 | -2.0982 | -4.9524 | no
[40818](../../results/p6/s3_arc_restore_v1_0.json) | full | 1.1424 | -5.3253 | -5.4746 | -5.5432 | no
[40818](../../results/p6/s3_arc_restore_v1_0.json) | horizontal | 0.7233 | -5.2100 | +1.3289 | +11.1693 | no
[40818](../../results/p6/s3_arc_restore_v1_0.json) | vertical | 1.9187 | -471.9193 | +303.3016 | +35.6943 | no
[40818](../../results/p6/s3_arc_restore_v1_0.json) | consensus | 1.9187 | -148.3721 | +80.6654 | +5.1572 | no
[135499](../../results/p6/s3_arc_restore_v1_1.json) | supplied | 0.1577 | +1.3201 | +11.5438 | +0.1159 | yes
[135499](../../results/p6/s3_arc_restore_v1_1.json) | given | 0.2419 | +0.1630 | +1.2047 | -2.0603 | yes
[135499](../../results/p6/s3_arc_restore_v1_1.json) | full | 1.3952 | -2.1037 | -2.9421 | -2.6431 | no
[135499](../../results/p6/s3_arc_restore_v1_1.json) | horizontal | 1.5807 | -1.8701 | +8.9892 | -0.1905 | no
[135499](../../results/p6/s3_arc_restore_v1_1.json) | vertical | 0.3802 | -3.9750 | +28.3152 | +16.1484 | no
[135499](../../results/p6/s3_arc_restore_v1_1.json) | consensus | 0.3802 | -0.0891 | +6.6007 | +1.7492 | no
[38709](../../results/p6/s3_arc_restore_v1_2.json) | supplied | 0.0970 | +24.6770 | +68.7480 | -16.3743 | yes
[38709](../../results/p6/s3_arc_restore_v1_2.json) | given | 2.6393 | -27.2908 | -24.2982 | -22.3516 | no
[38709](../../results/p6/s3_arc_restore_v1_2.json) | full | 1.5319 | -34.5955 | -23.8001 | -22.7470 | no
[38709](../../results/p6/s3_arc_restore_v1_2.json) | horizontal | 2.1415 | -172.4228 | +93.3258 | +35.4807 | no
[38709](../../results/p6/s3_arc_restore_v1_2.json) | vertical | 2.4717 | -79.3922 | +62.5272 | +36.8876 | no
[38709](../../results/p6/s3_arc_restore_v1_2.json) | consensus | 2.1415 | -67.4404 | +14.9422 | -7.4653 | no

Near means within 0.3 arcsec. Gap is the best nearby minus best distant score. Negative peaks favour the smooth prediction everywhere. No calibrated alarm threshold.
