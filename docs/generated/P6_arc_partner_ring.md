# D-308 · Can opposite-orientation partners improve search locations?

[Archive](../../results/p6/s3_arc_partner_ring_v2.json) · [Protocol](../research/P6_arc_partner.md) · [Review](../audits/P6_arc_partner_review.md)

Previously studied development simulations. 3 galaxies, 12 views including controls and both streams. 2/48 masked fits reached a lens bound. 96/96 directions have partner matches. Other directions keep the context prediction. Streams share a galaxy. Paired scenes within a stream share standardized noise.

Paired pixels 2440 across directions. Median overlap 0.08990 versus 0.00627. Median absolute radius difference 0.0929″. Median absolute log(1 + predicted counts) difference 0.2706.

Context hides the entire opposite sector. High and low add equal numbers of pixels. All adds the entire sector. Lower loss is better.

COSMOS | Scene | Context loss | Low loss | High loss | All loss | High minus low
---|---|---:|---:|---:|---:|---:
40818 | control | 5.569006 | 5.565873 | 5.525148 | 5.522237 | -0.040725
40818 | small | 5.568748 | 5.563557 | 5.524793 | 5.518277 | -0.038764
135499 | control | 5.582517 | 5.476654 | 5.159075 | 5.137475 | -0.317579
135499 | small | 5.584530 | 5.480523 | 5.164911 | 5.142359 | -0.315612
38709 | control | 7.243353 | 6.815343 | 6.193732 | 6.122606 | -0.621611
38709 | small | 7.260996 | 6.811110 | 6.166971 | 6.110742 | -0.644139

Averages give equal weight to the directions and streams within a galaxy.

Search 280 positions at both masses. Near means within 0.3″. Gap is the best nearby score minus the best distant one. Sites ignore mass. No threshold is applied.

COSMOS | Stream | Partner | Control site | Injected site | Control peak | Injected peak | Error (″) | Gap
---|---|---|---:|---:|---:|---:|---:|---:
40818 | A | context | 161 | 162 | 1.07961 | 0.99694 | 1.84544 | -0.89314
40818 | A | low | 161 | 162 | 1.28350 | 1.17263 | 1.84544 | -1.14221
40818 | A | high | 161 | 161 | 1.09041 | 0.98429 | 1.87820 | -0.70322
40818 | A | all | 161 | 161 | 1.36566 | 1.25138 | 1.87820 | -1.16156
40818 | B | context | 162 | 162 | 1.63335 | 1.64662 | 1.84544 | -1.36335
40818 | B | low | 162 | 162 | 1.89542 | 1.84727 | 1.84544 | -1.62979
40818 | B | high | 162 | 162 | 1.79558 | 1.78144 | 1.84544 | -1.59513
40818 | B | all | 162 | 162 | 2.10941 | 2.05677 | 1.84544 | -1.97164
135499 | A | context | 197 | 197 | 0.57641 | 0.55193 | 1.94859 | -0.33304
135499 | A | low | 197 | 197 | 0.65978 | 0.60459 | 1.94859 | -0.47234
135499 | A | high | 197 | 197 | 1.14074 | 1.16149 | 1.94859 | -0.63229
135499 | A | all | 197 | 197 | 1.07542 | 1.07998 | 1.94859 | -0.54393
135499 | B | context | 255 | 255 | 0.46328 | 0.45721 | 2.31320 | -0.02029
135499 | B | low | 109 | 109 | 0.43038 | 0.44982 | 0.57279 | -0.12651
135499 | B | high | 58 | 58 | 0.82098 | 0.87967 | 2.13542 | -0.39460
135499 | B | all | 197 | 197 | 1.01164 | 1.02756 | 1.94859 | -0.49355
38709 | A | context | 209 | 209 | 2.47665 | 2.28034 | 0.58117 | -1.62483
38709 | A | low | 239 | 239 | 1.42866 | 1.18540 | 0.64433 | -1.35476
38709 | A | high | 44 | 205 | 2.55455 | 1.86776 | 1.92575 | -2.21170
38709 | A | all | 44 | 205 | 2.91519 | 2.09519 | 1.92575 | -2.60760
38709 | B | context | 239 | 239 | 1.98120 | 1.80030 | 0.64433 | -0.46992
38709 | B | low | 203 | 239 | 1.55115 | 1.09024 | 0.64433 | -0.79105
38709 | B | high | 46 | 46 | 1.97938 | 1.94823 | 1.78924 | -1.88071
38709 | B | all | 232 | 46 | 1.86639 | 2.05153 | 1.78924 | -1.81838

Partner | Nearby guesses | Galaxies nearby in both streams | Same site on control and injection
---|---:|---:|---:
context | 0/6 | 0/3 | 5/6
low | 0/6 | 0/3 | 4/6
high | 0/6 | 0/3 | 5/6
all | 0/6 | 0/3 | 4/6

These are dependent forced guesses. No new alarm decisions, discovery claims or independent validation.
