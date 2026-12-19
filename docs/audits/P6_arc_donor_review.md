# Counterimage checks in development

## D-273 and D-274

Read-only review checked the first archive mapping, optical separation
and conditional Gaussian calculation. An initial geometry rule compared
each region to the entire opposing side before masking. The implemented
rule also prunes pixels that lose mutual support after selection. Review
also prompted a sensitivity check with smooth shot variances and a
warning about the symmetry of the energy change.

The local replay regenerated the previously examined simulations.
Independent archive checks linked D-262 exposures to D-269 records,
expanded each mask by the finite blur radius directly on the detector
grid and checked disjoint footprints. Both directional changes agreed
under fixed noise. All matched-arm measurements were reproduced in
D-275. No independent simulator implementation was used.

## D-275 and D-276

The scramble changes donor rays only. The alternative prior leaves the
target variance proxy and context scale fixed. A separate dense marginal
Gaussian fixture checks the conditional predictions, log determinant and
perturbation energy. A second formulation checks each energy through the
change in minimized penalized cost. Tests also replace withheld pixels
with missing values, check mask pruning, perturb the historical fingerprint
and verify strict hash-list comparisons.

Initial replay verification treated image hashes as floats. Exact list
comparison fixed the reader. Later review found an implicit assumption
that every mask existed and a circular check of stored code fingerprints.
Readers now refuse unavailable masks for the control experiment and
independently rebuild the producer index and entry hash. Report output
was compared with the local tables. No stored measurements were replaced.

Only the focused tests were run. No blind decision was attempted. These
are correlated development diagnostics with supplied smooth geometry,
an approximate source prior and residual uncertainty mismatch.
See [the method and results](../research/P6_arc_donor.md).
