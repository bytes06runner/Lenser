# Does the extra region distinguish positions?

D-362 · [D-361 archive](../../results/p6/s3_arc_eligible_v1.json) · [Method](../research/P6_arc_response.md)

All changes compare enlarged and target-only maps with the same basis. The mean is over positions in one disk. Centering subtracts that constant. It cannot move a peak. No detection threshold is applied.

Basis | Higher control maximum | Higher after centering | Positive nearest signal increment | Above disk mean | Increment helps nearest versus wide winner | Nearest wins on incremental signal and cost
---|---:|---:|---:|---:|---:|---:
original | 11/16 | 14/16 | 6/6 | 6/6 | 0/6 | 3/6
cubic | 11/16 | 14/16 | 6/6 | 6/6 | 0/6 | 3/6

## Nearby injections

First three scores split the incremental signal at the nearest trial. The remaining columns compare nearest minus the observed enlarged winner. Add the target gap and the total increment to obtain the enlarged gap. The selected winner is biased toward positive fluctuations.

Galaxy | Stream | Site | Basis | Nearest signal | Mean signal | Deviation | Target gap | Smooth | Signal | Noise | Cost | Total increment
---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:
135499 | A | 113 | original | 0.238803 | 0.130042 | 0.10876 | -0.128119 | 0.0328567 | 0.186383 | -0.550138 | 0.00725409 | -0.323644
135499 | A | 114 | original | 0.162092 | 0.075084 | 0.0870076 | -0.781177 | -0.532449 | 0.133718 | -0.315409 | 0.0406317 | -0.673508
135499 | B | 113 | original | 0.211771 | 0.113039 | 0.0987316 | -0.223953 | -0.834206 | 0.134792 | 0.191971 | -0.050854 | -0.558297
135499 | B | 114 | original | 0.162908 | 0.0771195 | 0.0857887 | -0.488285 | -1.22057 | 0.0460251 | 0.0195226 | 0.0372408 | -1.11778
38709 | A | 210 | original | 1.91485 | 0.883259 | 1.03159 | -0.377661 | -2.92931 | 1.17319 | -0.494216 | -0.468043 | -2.71838
38709 | B | 210 | original | 2.28977 | 0.484437 | 1.80533 | 1.11074 | -10.1302 | 2.80241 | -1.1513 | -0.770184 | -9.24927
135499 | A | 113 | cubic | 0.250959 | 0.139035 | 0.111924 | -0.134037 | 0.0407723 | 0.195496 | -0.530539 | 0.00493028 | -0.289341
135499 | A | 114 | cubic | 0.172315 | 0.084227 | 0.0880882 | -0.789327 | -0.629573 | 0.133039 | -0.310337 | 0.045639 | -0.761233
135499 | B | 113 | cubic | 0.214406 | 0.115922 | 0.0984837 | -0.150674 | -0.935499 | 0.135128 | 0.183852 | -0.0426673 | -0.659185
135499 | B | 114 | cubic | 0.174447 | 0.085757 | 0.0886903 | -0.497554 | -1.32561 | 0.0514533 | 0.0273063 | 0.0349917 | -1.21186
38709 | A | 210 | cubic | 1.92942 | 0.840385 | 1.08904 | -0.377495 | -3.17708 | 1.24663 | -0.557741 | -0.468933 | -2.95713
38709 | B | 210 | cubic | 2.18945 | 0.395998 | 1.79345 | 1.39681 | -9.38229 | 2.62265 | -0.649665 | -0.626031 | -8.03533
