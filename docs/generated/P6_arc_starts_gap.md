# Which terms decide the location after a restart?

D-305 · [Paired search](P6_arc_starts_pairs.md) · [Term archive](../../results/p6/s3_arc_starts_gap_v1.json). Each row compares a nearby and a distant template. Positive terms favour nearby. The grid indices select both position and mass. Each candidate pair stays fixed across the two fits.

COSMOS | Near index | Distant index | Fit | Smooth error | Injection | Noise | Cost | Gap
---|---:|---:|---|---:|---:|---:|---:|---:
40818 | 309 | 162 | original | -4.95238 | +1.85107 | -3.08443 | +1.55040 | -4.63535
40818 | 309 | 162 | restart | -5.62039 | +1.74390 | -3.09380 | +1.31543 | -5.65486
40818 | 288 | 162 | original | -4.87023 | +1.75031 | -3.62741 | +1.54367 | -5.20366
40818 | 288 | 162 | restart | -4.95632 | +1.65636 | -3.44650 | +1.33170 | -5.41476
135499 | 115 | 199 | original | -0.76766 | +0.36146 | -1.27258 | +0.31085 | -1.36793
135499 | 115 | 199 | restart | -0.64939 | +0.35100 | -1.21176 | +0.28183 | -1.22832
38709 | 490 | 435 | original | -1.88234 | +2.87017 | +0.06668 | -0.74991 | +0.30460
38709 | 490 | 435 | restart | -1.88234 | +2.87017 | +0.06668 | -0.74991 | +0.30460

Show the original pair first and the restart pair if different. Smooth error includes the effect of fitting the galaxy to the injection. Noise is only the direct term. These terms condition on the noisy fit and winner selection. No terms were removed for detection.
