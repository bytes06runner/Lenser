# Do fixed small-halo scores gain on persistent rivals?

D-310 · [Search](P6_arc_partner_ring.md) · [Archive](../../results/p6/s3_arc_partner_ring_v2.json). Previously examined simulations. Near is the closest grid site to the injection at 5e+08 solar masses. Rival is the highest high-overlap control score beyond 0.3″ in the opposite noise stream over both masses. Indices include mass. The listed stream is used for measurement only within that comparison.

Gap is near minus rival. Δ subtracts the matched control from the injection after refitting. Δ gap equals Δ near minus Δ rival, or Δ alignment plus Δ signed cost.

COSMOS | Stream | Near | Rival | Arm | Control gap | Injected gap | Δ near | Δ rival | Δ gap | Δ alignment | Δ signed cost
---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:
40818 | A | 369 | 162 | context | -1.37786 | -1.20385 | +0.11255 | -0.06146 | +0.17401 | +0.17399 | +0.00002
40818 | A | 369 | 162 | low | -1.75878 | -1.54476 | +0.12253 | -0.09149 | +0.21401 | +0.21461 | -0.00059
40818 | A | 369 | 162 | high | -1.36675 | -1.16370 | +0.14145 | -0.06160 | +0.20305 | +0.20076 | +0.00229
40818 | A | 369 | 162 | all | -1.86120 | -1.60314 | +0.17009 | -0.08797 | +0.25806 | +0.25701 | +0.00106
40818 | B | 369 | 161 | context | -1.43261 | -1.32447 | +0.08553 | -0.02261 | +0.10814 | +0.11110 | -0.00296
40818 | B | 369 | 161 | low | -1.94298 | -1.73262 | +0.13018 | -0.08018 | +0.21036 | +0.21548 | -0.00512
40818 | B | 369 | 161 | high | -1.56046 | -1.35557 | +0.13553 | -0.06937 | +0.20489 | +0.20757 | -0.00267
40818 | B | 369 | 161 | all | -2.19788 | -1.91734 | +0.17807 | -0.10247 | +0.28054 | +0.28601 | -0.00547
135499 | A | 393 | 58 | context | -0.32482 | -0.26936 | +0.05295 | -0.00251 | +0.05546 | +0.05901 | -0.00355
135499 | A | 393 | 58 | low | -0.31932 | -0.25600 | +0.07094 | +0.00762 | +0.06332 | +0.06510 | -0.00178
135499 | A | 393 | 58 | high | -0.45346 | -0.36249 | +0.09881 | +0.00784 | +0.09097 | +0.09459 | -0.00362
135499 | A | 393 | 58 | all | -0.34381 | -0.24886 | +0.12024 | +0.02529 | +0.09495 | +0.09980 | -0.00485
135499 | B | 393 | 197 | context | -0.07254 | -0.04082 | +0.05781 | +0.02609 | +0.03172 | +0.03293 | -0.00121
135499 | B | 393 | 197 | low | -0.33475 | -0.29534 | +0.05327 | +0.01385 | +0.03941 | +0.04126 | -0.00185
135499 | B | 393 | 197 | high | -0.52342 | -0.49537 | +0.09339 | +0.06535 | +0.02805 | +0.03159 | -0.00354
135499 | B | 393 | 197 | all | -0.74451 | -0.66516 | +0.09526 | +0.01592 | +0.07934 | +0.08462 | -0.00527
38709 | A | 331 | 46 | context | -1.44265 | -0.88193 | +0.54908 | -0.01165 | +0.56073 | +0.57217 | -0.01145
38709 | A | 331 | 46 | low | -1.40803 | -0.77779 | +0.60854 | -0.02170 | +0.63024 | +0.64090 | -0.01066
38709 | A | 331 | 46 | high | -3.98185 | -2.35991 | +1.29917 | -0.32277 | +1.62194 | +1.62799 | -0.00605
38709 | A | 331 | 46 | all | -4.59385 | -2.90505 | +1.41471 | -0.27409 | +1.68880 | +1.69121 | -0.00242
38709 | B | 331 | 44 | context | -1.67808 | -0.45446 | +0.98691 | -0.23671 | +1.22362 | +1.19741 | +0.02621
38709 | B | 331 | 44 | low | -2.02171 | -0.37468 | +0.95336 | -0.69367 | +1.64703 | +1.61549 | +0.03154
38709 | B | 331 | 44 | high | -2.87141 | +0.72390 | +1.51073 | -2.08458 | +3.59531 | +3.54740 | +0.04790
38709 | B | 331 | 44 | all | -2.68405 | +1.13785 | +1.53696 | -2.28493 | +3.82189 | +3.75460 | +0.06729

Arm | Paired comparisons | Near score rose | Gap improved | Positive injected gap | Negative to positive gap
---|---:|---:|---:|---:|---:
context | 6 | 6 | 6 | 0 | 0
low | 6 | 6 | 6 | 0 | 0
high | 6 | 6 | 6 | 1 | 1
all | 6 | 6 | 6 | 1 | 1

The candidate uses the true position. The exposures share a galaxy and paired standardized noise. Shot amplitude, fits and selected donors can change. A positive gap only beats this fixed rival. Neither it nor its change measures detection probability.
