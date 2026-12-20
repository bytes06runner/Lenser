# Can a reconstruction error learned on other arcs predict a hidden window?

D-327 · [Archive](../../results/p6/s3_arc_sector_error_v1.json) · [Method](../research/P6_arc_sector_error.md). 32 fits on 3 development galaxies. 128 window checks across exposures and masks. 17 lens-bound fits. The fit retains 78.1% to 81.3% of each original exterior.

## Transfer screen — fail

- Observed error lower than both alternatives in 4/6 galaxy–stream groups.
- Conditional mean error lower than both alternatives in 5/6 galaxy–stream groups.
- Smooth reference error lower than both alternatives in 5/6 galaxy–stream groups.

Mean squared error, lower is better. Same whitening for all predictions. The first two metrics must improve in every group. Self uses the D-281 principle on these masks. Each window then each disk receives equal weight. The final column counts conditional mean wins within the group.

Galaxy | Stream | Observed none | Self | Learned | Conditional none | Self | Learned | Smooth none | Self | Learned | Conditional wins
---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | 6.2890970 | 6.2265755 | 6.7602522 | 5.8372454 | 5.7649271 | 6.2688039 | 5.7593728 | 5.6306460 | 6.2146853 | 3/8
40818 | B | 5.9502324 | 5.4960772 | 5.2063474 | 5.6635049 | 5.1890563 | 4.9025907 | 5.5369956 | 5.0228127 | 4.7476244 | 6/8
135499 | A | 1.5101564 | 1.4628731 | 1.4705495 | 0.9450276 | 0.9229952 | 0.9193676 | 0.8913962 | 0.8417835 | 0.7925427 | 2/12
135499 | B | 1.3254134 | 1.3158184 | 1.2912909 | 0.9145529 | 0.9159713 | 0.8769281 | 0.8642089 | 0.8353669 | 0.8011122 | 5/12
38709 | A | 15.7975115 | 12.4766372 | 7.3639134 | 15.5754437 | 12.2950125 | 7.1628756 | 15.4068854 | 12.1400590 | 7.0948230 | 5/12
38709 | B | 15.6316745 | 12.5978777 | 8.5788248 | 15.4310425 | 12.3884969 | 8.3600925 | 15.3068570 | 12.2281012 | 8.3844943 | 6/12

## Signed transfer and halo safety

First columns are mean whitened inner products with the learned correction on controls. The injection columns give the frozen linear response along the original residualized injection and the retained energy ratio. A value of one retains the original. Paired columns are independent-refit changes projected along the same reference in raw counts, normalized by its energy, pooled within group.

Galaxy | Stream | Observed | Conditional | Smooth | Frozen response | Energy ratio | Paired none | Paired self | Paired learned
---|---|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | 0.0310514 | 0.0508498 | 0.0389727 | 1.0104711 | 1.0723264 | -1.2590918 | -0.9411113 | 2.1520879
40818 | B | 0.6971690 | 0.7056836 | 0.7199122 | 0.9839545 | 1.0235779 | 7.9298572 | 10.3975397 | 10.4814530
135499 | A | 0.0835362 | 0.0765627 | 0.1131595 | 0.9748603 | 0.9960514 | -6.9324141 | -6.5925434 | -5.6911492
135499 | B | 0.0779093 | 0.0796604 | 0.0923964 | 0.9527248 | 0.9786928 | 0.8572924 | 0.3212802 | -0.0399845
38709 | A | 9.2693676 | 9.2588526 | 9.2085997 | 0.9396773 | 1.2089268 | 1.4575486 | -0.3668666 | 0.9810490
38709 | B | 8.4505349 | 8.4595850 | 8.3852913 | 0.9596930 | 1.1894937 | -0.0852320 | 0.6774699 | 0.7005571

Error prediction only. Signal diagnostics use simulated changes. No modified detector scores, thresholds, fresh galaxies or blind localization.
