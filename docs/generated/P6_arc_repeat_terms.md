# Which parts of a local score repeat across noisy exposures?

D-342 · [Development maps](../../results/p6/s3_arc_fine_disk_v1.json) · [Method](../research/P6_arc_trace.md) · [Transfer test](P6_arc_repeat_transfer.md)

RMS and agreement are medians over sites before peak selection. RMS uses score units. Agreement compares the signed shapes and amplitudes relative to center. Zero energy in both exposures makes agreement undefined. Valid counts sites.

Positive counts directions where a proposed peak beats center in the opposite exposure. Paired controls use injection-selected offsets, with the sign checked on the control itself. Lost counts positive directions that cease to be positive after dropping only that term. Counts can overlap. Shared sites and directions are dependent. No alarm or detection rates.

Pixels | Sample | Term | RMS | Agreement | Valid | Positive | Lost
---|---|---|---:|---:|---:|---:|---:
none | All controls | Smooth mismatch | 0.70802 | 0.88939 | 8/8 | 15/16 | 8/15
none | All controls | Injection | 0.00000 | N/A | 0/8 | 15/16 | 0/15
none | All controls | Direct noise | 0.16815 | -0.01189 | 8/8 | 15/16 | 0/15
none | All controls | Template cost | 0.02242 | 0.95311 | 8/8 | 15/16 | 1/15
none | All controls | Observed | 0.83668 | 0.78863 | 8/8 | 15/16 | N/A
none | Near injections | Smooth mismatch | 0.27136 | 0.65354 | 3/3 | 5/6 | 3/5
none | Near injections | Injection | 0.01777 | 0.97830 | 3/3 | 5/6 | 0/5
none | Near injections | Direct noise | 0.10166 | 0.11941 | 3/3 | 5/6 | 0/5
none | Near injections | Template cost | 0.01716 | 0.96678 | 3/3 | 5/6 | 1/5
none | Near injections | Observed | 0.28541 | 0.68207 | 3/3 | 5/6 | N/A
none | Paired controls | Smooth mismatch | 0.29557 | 0.79270 | 3/3 | 5/6 | 3/5
none | Paired controls | Injection | 0.00000 | N/A | 0/3 | 5/6 | 0/5
none | Paired controls | Direct noise | 0.10765 | -0.00906 | 3/3 | 5/6 | 0/5
none | Paired controls | Template cost | 0.01765 | 0.94234 | 3/3 | 5/6 | 1/5
none | Paired controls | Observed | 0.31656 | 0.65754 | 3/3 | 5/6 | N/A
low | All controls | Smooth mismatch | 0.77654 | 0.81522 | 8/8 | 16/16 | 6/16
low | All controls | Injection | 0.00000 | N/A | 0/8 | 16/16 | 0/16
low | All controls | Direct noise | 0.19262 | -0.00502 | 8/8 | 16/16 | 0/16
low | All controls | Template cost | 0.02454 | 0.95531 | 8/8 | 16/16 | 1/16
low | All controls | Observed | 0.87266 | 0.81090 | 8/8 | 16/16 | N/A
low | Near injections | Smooth mismatch | 0.20320 | 0.74664 | 3/3 | 5/6 | 2/5
low | Near injections | Injection | 0.02065 | 0.98392 | 3/3 | 5/6 | 1/5
low | Near injections | Direct noise | 0.11624 | 0.01835 | 3/3 | 5/6 | 0/5
low | Near injections | Template cost | 0.01925 | 0.97095 | 3/3 | 5/6 | 0/5
low | Near injections | Observed | 0.21996 | 0.62602 | 3/3 | 5/6 | N/A
low | Paired controls | Smooth mismatch | 0.16846 | 0.73427 | 3/3 | 4/6 | 1/4
low | Paired controls | Injection | 0.00000 | N/A | 0/3 | 4/6 | 0/4
low | Paired controls | Direct noise | 0.13590 | 0.00242 | 3/3 | 4/6 | 0/4
low | Paired controls | Template cost | 0.01924 | 0.95058 | 3/3 | 4/6 | 0/4
low | Paired controls | Observed | 0.27035 | 0.60576 | 3/3 | 4/6 | N/A
high | All controls | Smooth mismatch | 0.77159 | 0.86470 | 8/8 | 15/16 | 9/15
high | All controls | Injection | 0.00000 | N/A | 0/8 | 15/16 | 0/15
high | All controls | Direct noise | 0.24711 | -0.16469 | 8/8 | 15/16 | 0/15
high | All controls | Template cost | 0.01978 | 0.90599 | 8/8 | 15/16 | 0/15
high | All controls | Observed | 0.89002 | 0.81443 | 8/8 | 15/16 | N/A
high | Near injections | Smooth mismatch | 0.56184 | 0.79991 | 3/3 | 5/6 | 5/5
high | Near injections | Injection | 0.04129 | 0.97940 | 3/3 | 5/6 | 0/5
high | Near injections | Direct noise | 0.21535 | 0.62097 | 3/3 | 5/6 | 0/5
high | Near injections | Template cost | 0.01573 | 0.94060 | 3/3 | 5/6 | 1/5
high | Near injections | Observed | 0.40210 | 0.44997 | 3/3 | 5/6 | N/A
high | Paired controls | Smooth mismatch | 0.45325 | 0.69860 | 3/3 | 5/6 | 4/5
high | Paired controls | Injection | 0.00000 | N/A | 0/3 | 5/6 | 0/5
high | Paired controls | Direct noise | 0.21262 | 0.48940 | 3/3 | 5/6 | 0/5
high | Paired controls | Template cost | 0.01639 | 0.92237 | 3/3 | 5/6 | 0/5
high | Paired controls | Observed | 0.41285 | 0.37489 | 3/3 | 5/6 | N/A
