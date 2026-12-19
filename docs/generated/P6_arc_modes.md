# Does extra angular freedom improve the blind search?

D-298 · [Protocol](../../configs/p6_s3_arc_modes_v1.yaml) · [Design](../../results/p6/s3_arc_modes_v1_design.json) · [Calibration](../../results/p6/s3_arc_modes_v1_cal.json) · [Evaluation](../../results/p6/s3_arc_modes_v1_eval.json).

Previously examined development simulations. 3 design galaxies excluded. 80 separate no-halo images set the thresholds. 24 other galaxies each give a no-halo and a small-halo image. The groups have disjoint galaxy IDs, draws, source-stamp hashes and exposure hashes. No new galaxies.

Search mass 5e+08 and 1e+09 solar masses over 280 sites per mass. Injected mass 5e+08 solar masses. Added angular orders [5, 6]. Near means within 0.3 arcsec. A hit requires a nearby maximum strictly above cutoff. Quiet also requires no control alarm. False counts control alarms. Repeats are identical mass and location winners away from the injection.

Method | Cut | Cal flags | Near | Alarms | Hits | Quiet | False | Wrong repeats
---|---:|---:|---:|---:|---:|---:|---:|---:
original | 19.933844 | 4 | 3 | 0 | 0 | 0 | 0 | 0
expanded | 9.854544 | 4 | 1 | 3 | 1 | 1 | 1 | 0

Expanded minus original. Exploratory 95% percentile ranges from 5000 paired whole-galaxy resamples. Calibration and evaluation are resampled separately. Both cutoffs are recomputed. Exact paired tests use observed thresholds.

Quantity | Rate difference | Added | Lost | Two-sided paired p
---|---:|---:|---:|---:
hits | +0.0417 [+0.0000, +0.0833] | 1 | 0 | 1.00000
false | +0.0417 [-0.0833, +0.0833] | 1 | 0 | 1.00000
quiet | +0.0417 [+0.0000, +0.0833] | 1 | 0 | 1.00000
near | -0.0833 [-0.2083, +0.0000] | 0 | 2 | 0.50000

Conditional exact binomial 95% intervals at the observed cutoffs. These do not account for development reuse. A zero-width difference interval with no discordances does not show equivalence.

- original hits 0/24 [0.000, 0.142], false alarms 0/24 [0.000, 0.142]
- expanded hits 1/24 [0.001, 0.211], false alarms 1/24 [0.001, 0.211]

Median retained squared template norm over injected-image candidate maps 0.82194. This is a change in modeled patterns, not a recovery rate. Positive lower hit gain, no extra control alarms and false fraction at most 0.1 all met — no.

COSMOS | Original error (″) | Expanded error (″) | Original hit | Expanded hit | Original false | Expanded false
---|---:|---:|---:|---:|---:|---:
15014 | 1.2482 | 1.7098 | 0 | 0 | 0 | 0
15666 | 1.3533 | 1.7549 | 0 | 0 | 0 | 0
62150 | 1.9798 | 0.3292 | 0 | 0 | 0 | 0
92062 | 2.4223 | 2.0348 | 0 | 0 | 0 | 0
42116 | 1.4371 | 1.4792 | 0 | 0 | 0 | 0
196752 | 1.4601 | 0.7508 | 0 | 0 | 0 | 0
133420 | 0.3626 | 0.3626 | 0 | 0 | 0 | 0
194317 | 0.8517 | 0.8517 | 0 | 0 | 0 | 0
13305 | 0.4497 | 1.0872 | 0 | 0 | 0 | 0
50881 | 0.9611 | 0.9611 | 0 | 0 | 0 | 0
92800 | 0.8117 | 0.8117 | 0 | 0 | 0 | 0
105926 | 1.9941 | 1.9941 | 0 | 0 | 0 | 0
17988 | 0.3294 | 0.4629 | 0 | 0 | 0 | 0
196641 | 0.6978 | 0.6329 | 0 | 0 | 0 | 0
113754 | 0.3207 | 0.3207 | 0 | 0 | 0 | 0
158971 | 0.9605 | 1.4646 | 0 | 0 | 0 | 0
3387 | 0.3441 | 0.3441 | 0 | 0 | 0 | 0
101047 | 0.7998 | 0.3176 | 0 | 0 | 0 | 0
103187 | 1.9595 | 2.1443 | 0 | 0 | 0 | 0
142502 | 1.2502 | 1.2502 | 0 | 0 | 0 | 0
12909 | 1.2656 | 2.0464 | 0 | 0 | 0 | 1
48351 | 0.1882 | 0.1882 | 0 | 1 | 0 | 0
154671 | 0.2256 | 0.5552 | 0 | 0 | 0 | 0
27120 | 0.0306 | 0.7784 | 0 | 0 | 0 | 0
