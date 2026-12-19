# Which location guesses survive a noise swap?

D-306 · [Original noise swap](P6_arc_swap.md) · [Restart pairs](P6_arc_starts_pairs.md) · [Complementary fits](../../results/p6/s3_arc_starts_swap_v1.json). A and B reuse the old standardized noise draws. Shot amplitude varies with mean light. Each row compares separate fits to a control and an injection at the same stream. Site indices ignore mass. Gap is best nearby minus best distant on the injection.

COSMOS | Method | Stream | Control site | Injected site | Control peak | Injected peak | Error (″) | Gap | Same site
---|---|---|---:|---:|---:|---:|---:|---:|---
40818 | original | A | 162 | 147 | 3.00749 | 3.49833 | 0.53896 | -2.36271 | False
40818 | original | B | 162 | 162 | 5.22871 | 5.02899 | 1.84544 | -4.63535 | True
40818 | restart | A | 162 | 147 | 3.00749 | 3.49833 | 0.53896 | -2.36271 | False
40818 | restart | B | 162 | 162 | 6.05024 | 5.62572 | 1.84544 | -5.41476 | True
135499 | original | A | 114 | 113 | 1.56496 | 2.38306 | 0.05070 | 0.88417 | False
135499 | original | B | 199 | 199 | 2.87097 | 2.79889 | 1.83520 | -1.36793 | True
135499 | restart | A | 114 | 114 | 1.51518 | 2.28211 | 0.10315 | 1.14304 | True
135499 | restart | B | 199 | 199 | 2.83817 | 2.71950 | 1.83520 | -1.22832 | True
38709 | original | A | 167 | 167 | 9.20152 | 6.34881 | 2.20794 | -6.86425 | True
38709 | original | B | 86 | 210 | 2.63673 | 3.01070 | 0.19161 | 0.30460 | False
38709 | restart | A | 167 | 167 | 9.20152 | 6.34881 | 2.20794 | -6.86425 | True
38709 | restart | B | 86 | 210 | 2.63673 | 3.01070 | 0.19161 | 0.30460 | False

Nearby means within 0.3 arcseconds. Repeats share noise and galaxy structure. These are forced guesses on the same development galaxies. No threshold was applied.
