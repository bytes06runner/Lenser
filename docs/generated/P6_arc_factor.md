# Which errors move the peak?

D-282 · `scripts/s3_arc_factor.py` · [Saved components](../../results/p6/s3_arc_trace_v1.json) · [Original scores](P6_arc_context.md) · [Fixed candidates](P6_arc_attribution.md).

Previously examined simulations. The halo signal and template cost are always present. Distance to the winning location in arcseconds. Within 0.3 counts as nearby. The same D-277 matched cut, rectangles, covariance, two masses and grid are used throughout.

COSMOS | Signal alone | + noise only | + reconstruction only | + both
---|---:|---:|---:|---:
40818 | 0.1144 | 1.3850 | 1.6462 | 1.5138
135499 | 0.1577 | 0.6312 | 1.7241 | 1.8352
38709 | 0.0565 | 0.2817 | 0.3862 | 0.3862
Nearby | 3/3 | 1/3 | 0/3 | 0/3

The smooth-image residual includes errors in the inferred lens, optics, source and regularization. Noise is the realized shot plus sky term of the injected exposure. The operator was estimated on that noisy image, so removing a term does not undo its effect on the fit.

## Score gap, best nearby minus best distant

Positive favours nearby. Fixed compares D-280’s observed winners. Reranked reselects the best of each set independently. Interaction equals both minus each single-error gap plus the reference.

COSMOS | Comparison | Signal alone | Noise | Reconstruction | Both | Interaction
---|---|---:|---:|---:|---:|---:
40818 | Fixed | +0.4909 | +0.0516 | -3.4747 | -3.9140 | -0.0000
40818 | Reranked | +0.0276 | -0.0631 | -3.5435 | -3.9140 | -0.2799
135499 | Fixed | +0.2874 | -0.0975 | -0.3111 | -0.6960 | +0.0000
135499 | Reranked | +0.0025 | -0.3215 | -0.7463 | -0.6960 | +0.3743
38709 | Fixed | +1.8242 | +2.8294 | -3.8709 | -2.8658 | +0.0000
38709 | Reranked | +0.3773 | +0.2973 | -3.7186 | -2.8658 | +0.9328

Fixed scores add by construction. Reranking can produce a nonzero contrast without physical coupling. Only the both column is an actual blind score map. These are forced locations, not alarms.
