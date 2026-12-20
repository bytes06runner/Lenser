# Can reducing reconstruction error alone rescue the nearest peak?

D-356 · [Archived terms](../../results/p6/s3_arc_spline_v1.json) · [Derivation](../research/P6_arc_response.md)

Counts require a unique win by the nearest trial. First columns name the errors left in place. The last columns allow any retained fraction from zero through one, separately in each view. Reducing just one term keeps the other at full strength. Simulated components only.

Method | Neither | Noise only | Smooth only | Both | Reduce smooth | Reduce noise | Reduce equally | Reduce independently
---|---:|---:|---:|---:|---:|---:|---:|---:
original | 4/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 4/6 | 4/6
linear | 4/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 4/6 | 4/6
cubic | 4/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 4/6 | 4/6

## Can shared fractions work in every view?

Method | Reduce smooth | Reduce noise | Reduce equally | Reduce independently
---|---|---|---|---
original | no | no | no | no
linear | no | no | no | no
cubic | no | no | no | no

## Equal scaling from zero

Largest retained fraction before the first tie, rounded. No margin means the nearest trial already fails to win uniquely with both errors removed. These are score terms, not exposure times.

Galaxy | Stream | Site | Method | Supremum retained
---|---|---:|---|---:
135499 | A | 113 | original | 0.0606676
135499 | A | 114 | original | no margin
135499 | B | 113 | original | 0.0196109
135499 | B | 114 | original | no margin
38709 | A | 210 | original | 0.11223
38709 | B | 210 | original | 0.0429293
135499 | A | 113 | linear | 0.0597151
135499 | A | 114 | linear | no margin
135499 | B | 113 | linear | 0.0195335
135499 | B | 114 | linear | no margin
38709 | A | 210 | linear | 0.109992
38709 | B | 210 | linear | 0.0470381
135499 | A | 113 | cubic | 0.0609333
135499 | A | 114 | cubic | no margin
135499 | B | 113 | cubic | 0.0201061
135499 | B | 114 | cubic | no margin
38709 | A | 210 | cubic | 0.0921229
38709 | B | 210 | cubic | 0.218359
