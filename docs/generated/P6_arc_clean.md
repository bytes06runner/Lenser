# Does fitting on a noiseless exposure change the diagnosis?

D-283 · `scripts/s3_arc_clean.py --report` · [Noisy-fit comparison](P6_arc_factor.md).

All columns below use the noiseless injected exposure to estimate the exterior fit, including its shot-variance proxy. The algorithm and detector grid stay fixed. Noise and Both add the same realized draw only after fitting. Errors are in arcseconds. The reconstruction-only column reruns the actual estimator without detector noise.

COSMOS | Signal | Noise | Reconstruction | Both | Bound fits | Fit effect | Fit noise × baseline
---|---:|---:|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_clean_v1_0.json) | 0.1144 | 1.4651 | 1.8454 | 1.8454 | 0 | -5.2721 | -4.9364
[135499](../../results/p6/s3_arc_clean_v1_1.json) | 0.1577 | 1.4807 | 1.6361 | 1.6778 | 0 | -0.4717 | -0.5152
[38709](../../results/p6/s3_arc_clean_v1_2.json) | 0.0565 | 0.1916 | 0.7448 | 0.7448 | 0 | -2.7861 | -2.1138

Fit effect is the noisy-fit minus clean-fit gap with all terms present, at the near and distant candidates selected by the original noisy scores. The final column is the change in the smooth residual contribution when noise enters the fit. It includes any shifts in templates, weights and lens solution. One realization per scene.
