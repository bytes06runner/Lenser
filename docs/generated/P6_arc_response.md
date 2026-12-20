# Where the predicted halo pattern changes

D-354 · [Archive](../../results/p6/s3_arc_response_v1.json) · [Design and limitations](../research/P6_arc_response.md)

6 reused injection views across 2 galaxies. These are paired diagnostics at known locations. Template rows report medians over views. Error is squared mismatch divided by simulated signal power at that stage. Cosine measures shape alignment. Amplitude is predicted norm divided by true norm. The last row checks rendering closure.

## Target only (primary)

Template | Raw error | Source error | Joint error | Raw cosine | Joint cosine | Raw amplitude | Joint amplitude | Joint error below raw
---|---:|---:|---:|---:|---:|---:|---:|---:
nearest | 0.16797 | 0.16369 | 0.23011 | 0.92378 | 0.88335 | 0.84179 | 0.80494 | 1/6
center | 0.18681 | 0.1867 | 0.23915 | 0.91541 | 0.88806 | 0.83978 | 0.79291 | 1/6
profile | 0.17573 | 0.18442 | 0.23284 | 0.90991 | 0.88077 | 0.89312 | 0.83607 | 1/6
fit_grid | 0.17334 | 0.18099 | 0.23158 | 0.91122 | 0.88184 | 0.89362 | 0.83373 | 1/6
fit_refit | 0.17443 | 0.18134 | 0.23183 | 0.91014 | 0.8808 | 0.89425 | 0.83358 | 1/6
fit_true | 0.014326 | 0.015034 | 0.022475 | 0.99326 | 0.98913 | 1.0049 | 1.0054 | 0/6
true_grid | 0.16981 | 0.17917 | 0.21956 | 0.91314 | 0.88587 | 0.89388 | 0.85882 | 0/6
true_refit | 0.16323 | 0.16189 | 0.20103 | 0.91483 | 0.89478 | 0.91528 | 0.88834 | 0/6
true_true | 1.2869e-24 | 1.2219e-24 | 1.3461e-24 | 1 | 1 | 1 | 1 | —

Change | Lower raw error | Lower joint error | Raw exceptions | Joint exceptions
---|---:|---:|---|---
nearest → center | 2/6 | 2/6 | 135499/A/113, 135499/B/113, 38709/A/210, 38709/B/210 | 135499/A/113, 135499/B/113, 38709/A/210, 38709/B/210
center → profile | 3/6 | 3/6 | 135499/A/113, 135499/A/114, 38709/A/210 | 135499/A/113, 135499/A/114, 38709/A/210
profile → fit_grid | 2/6 | 2/6 | 135499/A/113, 135499/B/114, 38709/A/210, 38709/B/210 | 135499/A/113, 135499/B/114, 38709/A/210, 38709/B/210
fit_grid → fit_refit | 2/6 | 3/6 | 135499/B/113, 135499/B/114, 38709/A/210, 38709/B/210 | 135499/B/113, 38709/A/210, 38709/B/210
fit_grid → true_grid | 5/6 | 4/6 | 135499/B/113 | 135499/A/113, 135499/B/113
fit_grid → fit_true | 6/6 | 6/6 | — | —
fit_refit → true_refit | 4/6 | 5/6 | 135499/A/113, 135499/B/113 | 135499/A/113
true_grid → true_refit | 4/6 | 5/6 | 135499/A/113, 135499/B/113 | 135499/A/113
fit_refit → fit_true | 6/6 | 6/6 | — | —

Galaxy | Stream | Site | Source power / raw | Joint power / raw | Nearest raw error | Nearest joint error | Exact profile raw error | Exact profile joint error
---|---|---:|---:|---:|---:|---:|---:|---:
135499 | A | 113 | 1.1139 | 0.73688 | 0.18164 | 0.26622 | 0.21066 | 0.30234
135499 | A | 114 | 1.0686 | 0.94916 | 0.26612 | 0.31203 | 0.23317 | 0.27035
135499 | B | 113 | 1.1097 | 0.76241 | 0.12168 | 0.194 | 0.15229 | 0.23318
135499 | B | 114 | 1.0674 | 0.99077 | 0.25278 | 0.29269 | 0.19917 | 0.23251
38709 | A | 210 | 0.99003 | 0.95695 | 0.038477 | 0.044251 | 0.064483 | 0.074576
38709 | B | 210 | 1.0268 | 0.98926 | 0.1543 | 0.14046 | 0.12999 | 0.11896

## Target with high-overlap partners

Template | Raw error | Source error | Joint error | Raw cosine | Joint cosine | Raw amplitude | Joint amplitude | Joint error below raw
---|---:|---:|---:|---:|---:|---:|---:|---:
nearest | 0.17978 | 0.17909 | 0.19677 | 0.91441 | 0.90036 | 0.78878 | 0.81348 | 4/6
center | 0.1937 | 0.19766 | 0.21495 | 0.91358 | 0.89839 | 0.76935 | 0.81216 | 4/6
profile | 0.18245 | 0.18323 | 0.20128 | 0.91018 | 0.89792 | 0.82496 | 0.88607 | 4/6
fit_grid | 0.18154 | 0.18159 | 0.20311 | 0.91084 | 0.89774 | 0.8246 | 0.88295 | 3/6
fit_refit | 0.18446 | 0.18406 | 0.20567 | 0.90795 | 0.89537 | 0.82839 | 0.88342 | 3/6
fit_true | 0.0097679 | 0.010063 | 0.01526 | 0.99534 | 0.99357 | 0.99815 | 0.99225 | 2/6
true_grid | 0.17043 | 0.17172 | 0.18356 | 0.91728 | 0.90683 | 0.83698 | 0.89309 | 3/6
true_refit | 0.16655 | 0.16409 | 0.18067 | 0.91394 | 0.90622 | 0.88031 | 0.92367 | 3/6
true_true | 1.0975e-24 | 1.0771e-24 | 1.0398e-24 | 1 | 1 | 1 | 1 | —

Change | Lower raw error | Lower joint error | Raw exceptions | Joint exceptions
---|---:|---:|---|---
nearest → center | 2/6 | 2/6 | 135499/A/113, 135499/B/113, 38709/A/210, 38709/B/210 | 135499/A/113, 135499/B/113, 38709/A/210, 38709/B/210
center → profile | 4/6 | 4/6 | 135499/A/114, 38709/A/210 | 135499/A/114, 38709/A/210
profile → fit_grid | 2/6 | 2/6 | 135499/A/113, 135499/B/114, 38709/A/210, 38709/B/210 | 135499/A/113, 135499/B/114, 38709/A/210, 38709/B/210
fit_grid → fit_refit | 2/6 | 2/6 | 135499/B/113, 135499/B/114, 38709/A/210, 38709/B/210 | 135499/B/113, 135499/B/114, 38709/A/210, 38709/B/210
fit_grid → true_grid | 6/6 | 5/6 | — | 135499/A/113
fit_grid → fit_true | 6/6 | 6/6 | — | —
fit_refit → true_refit | 5/6 | 4/6 | 135499/B/113 | 135499/A/113, 135499/B/113
true_grid → true_refit | 5/6 | 4/6 | 135499/B/113 | 135499/B/113, 38709/B/210
fit_refit → fit_true | 6/6 | 6/6 | — | —

Galaxy | Stream | Site | Source power / raw | Joint power / raw | Nearest raw error | Nearest joint error | Exact profile raw error | Exact profile joint error
---|---|---:|---:|---:|---:|---:|---:|---:
135499 | A | 113 | 1.0614 | 0.99761 | 0.20368 | 0.19354 | 0.24095 | 0.22622
135499 | A | 114 | 1.0106 | 1.0189 | 0.26766 | 0.28671 | 0.22617 | 0.24561
135499 | B | 113 | 1.0482 | 0.82962 | 0.15588 | 0.2 | 0.15677 | 0.20205
135499 | B | 114 | 1.057 | 1.1315 | 0.26243 | 0.25066 | 0.20814 | 0.20051
38709 | A | 210 | 1.0345 | 1.0116 | 0.063372 | 0.060813 | 0.09925 | 0.094691
38709 | B | 210 | 1.023 | 1.0208 | 0.12385 | 0.11337 | 0.097799 | 0.089556
