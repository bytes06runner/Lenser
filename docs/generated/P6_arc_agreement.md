# Do two noisy views support the same position?

D-294 · [Individual searches](P6_arc_swap.md). Same galaxy and halo, independent simulated noise on each view. Average each template score before ranking. Lower uses the weaker score of the two at each common mass and position.

COSMOS | Method | Error (″) | Gap | Injection peak | Control peak | Control at chosen site and mass | Near
---|---|---:|---:|---:|---:|---:|---:
40818 | A | 0.5390 | -2.3627 | +3.4983 | +3.0075 | +1.5542 | no
40818 | B | 1.8454 | -4.6353 | +5.0290 | +5.2287 | +5.2287 | no
40818 | mean | 1.8454 | -3.2545 | +3.7350 | +4.1181 | +4.1181 | no
40818 | lower | 1.8454 | -2.4004 | +2.4409 | +3.0075 | +3.0075 | no
135499 | A | 0.0507 | +0.8842 | +2.3831 | +1.5650 | +1.4884 | yes
135499 | B | 1.8352 | -1.3679 | +2.7989 | +2.8710 | +2.8710 | no
135499 | mean | 0.1031 | +1.0366 | +1.8622 | +1.1666 | +1.1148 | yes
135499 | lower | 0.2355 | +1.0075 | +1.4310 | +1.1603 | +1.1603 | yes
38709 | A | 2.2079 | -6.8643 | +6.3488 | +9.2015 | +9.2015 | no
38709 | B | 0.1916 | +0.3046 | +3.0107 | +2.6367 | +0.1443 | yes
38709 | mean | 1.3220 | -1.0208 | +2.2154 | +3.7226 | +2.7260 | no
38709 | lower | 1.3845 | -2.4204 | +1.9050 | +2.6367 | +1.9967 | no

Tolerance 0.3 arcsec. Separate no-halo maps enter only the report. They share noise streams with the corresponding injections. This is a repeated-exposure diagnostic on the same development galaxies, without an independent cutoff.
