# Why did another location win?

D-280 · `scripts/s3_arc_attribution.py --report` · [Rectangle scan](P6_arc_context.md) · [Sector scan](P6_arc_ring.md).

Matched cut score of the best nearby candidate minus that of the strongest distant one. The candidates are fixed at the observed winners. Negative terms favour the distant candidate. Cost includes its minus sign. The final columns instead re-rank the grid after dropping terms and give the error in arcseconds. These changes require simulation truth.

Galaxy | Layout | Margin | Injection | Cost | Baseline | Noise | Observed | Signal only | Drop noise | Drop baseline | Omit bounds
---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:
[40818](../../results/p6/s3_arc_attribution_v1_0.json) | rectangles | -3.914 | +0.315 | +0.176 | -3.966 | -0.439 | 1.514 | 0.114 | 1.646 | 1.385 | 1.845
[40818](../../results/p6/s3_arc_attribution_v1_0.json) | sectors | -1.972 | +0.219 | +0.085 | -1.755 | -0.520 | 1.845 | 0.114 | 1.845 | 1.739 | 1.845
[135499](../../results/p6/s3_arc_attribution_v1_1.json) | rectangles | -0.696 | +0.041 | +0.246 | -0.598 | -0.385 | 1.835 | 0.158 | 1.724 | 0.631 | —
[135499](../../results/p6/s3_arc_attribution_v1_1.json) | sectors | -0.494 | +0.101 | +0.062 | -0.804 | +0.148 | 1.949 | 0.051 | 1.804 | 1.604 | —
[38709](../../results/p6/s3_arc_attribution_v1_2.json) | rectangles | -2.866 | +0.972 | +0.853 | -5.695 | +1.005 | 0.386 | 0.057 | 0.386 | 0.282 | —
[38709](../../results/p6/s3_arc_attribution_v1_2.json) | sectors | -1.818 | +0.426 | +0.455 | -3.388 | +0.689 | 1.789 | 0.057 | 1.900 | 0.282 | —

The replay checks all context, matched and disrupted Gaussian cut maps on injected exposures. Noise and smooth-source terms still depend on the fitted expansion point. No alarm threshold.
