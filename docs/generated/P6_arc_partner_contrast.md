# Does subtracting a low-overlap comparison change the location?

D-311 · [Search](P6_arc_partner_ring.md) · [Archive](../../results/p6/s3_arc_partner_ring_v2.json). Each score uses a single exposure. Contrast subtracts the low-overlap score from the high-overlap score before selecting a template. Near means within 0.3″. Gap is best near minus best far. Sites ignore mass. The final columns show the two components at the winning injected template.

COSMOS | Stream | Ranking | Control site | Injected site | Control peak | Injected peak | Error (″) | Gap | High | Low
---|---|---|---:|---:|---:|---:|---:|---:|---:|---:
40818 | A | high | 161 | 161 | +1.09041 | +0.98429 | +1.87820 | -0.70322 | +0.98429 | +1.17234
40818 | A | contrast | 90 | 115 | +0.38490 | +0.39010 | +0.45427 | -0.01462 | +0.59431 | +0.20422
40818 | B | high | 162 | 162 | +1.79558 | +1.78144 | +1.84544 | -1.59513 | +1.78144 | +1.84727
40818 | B | contrast | 142 | 172 | +0.38819 | +0.41315 | +1.00214 | -0.29541 | -0.70933 | -1.12248
135499 | A | high | 197 | 197 | +1.14074 | +1.16149 | +1.94859 | -0.63229 | +1.16149 | +0.60459
135499 | A | contrast | 158 | 158 | +0.57574 | +0.62751 | +1.80374 | -0.23057 | +1.09847 | +0.47096
135499 | B | high | 58 | 58 | +0.82098 | +0.87967 | +2.13542 | -0.39460 | +0.87967 | +0.38308
135499 | B | contrast | 196 | 196 | +0.52160 | +0.58036 | +1.98780 | -0.23832 | +0.80311 | +0.22275
38709 | A | high | 44 | 205 | +2.55455 | +1.86776 | +1.92575 | -2.21170 | +1.86776 | +0.16258
38709 | A | contrast | 45 | 45 | +3.29835 | +2.29135 | +2.05041 | -2.04320 | +0.75323 | -1.53812
38709 | B | high | 46 | 46 | +1.97938 | +1.94823 | +1.78924 | -1.88071 | +1.94823 | +0.82561
38709 | B | contrast | 45 | 50 | +2.68500 | +1.93379 | +0.38621 | -0.77900 | +0.96503 | -0.96876

Ranking | Nearby guesses | Nearby in both streams | Same site with and without halo
---|---:|---:|---:
high | 0/6 | 0/3 | 5/6
contrast | 0/6 | 0/3 | 3/6

These rankings have different scales. A large difference can arise from a poor low-overlap score. Dependent forced guesses on reused simulations, with no alarm threshold or independent validation.
