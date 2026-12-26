# D-420 · Independent checks

A static reviewer traced the masked refits, prediction and template
ownership, covariance recovery and the [analysis](../generated/P6_arc_lens_blocks.md).
The reviewer checked the interpretation of the indirect measurement
variance, the all-order sums, omission rules and shared feasibility.
The final tables include individual disk intervals and identify
the primary context.

A separate reviewer recomputed the analysis from the D-420 raw
projections and the [trial geometry](../generated/P6_arc_refit_radius.md)
using the standard library without project imports. The signed and
absolute primary effects, order and omission reversals, contrast RMS,
interaction terms and nearest counts agreed. The reviewer confirmed
the common intervals against a separate optimization. The apparent
source lead on the nearby grid survives the omissions. The near tie
with the lens term on the nearest margin does not resolve to a
consistent lead.

During replay, each block passed the inherited semidefinite and
symmetry checks. Each total passed Cholesky and spectral tests.
Direct solves and whitened projections agreed within tolerance.
No jitter was applied. The report lists the range of condition
numbers and maximum endpoint discrepancy. Reversing exposure order
preserved each normalized map. All homogeneous endpoints reproduced
the prior constraints exactly. Regeneration gave identical report
bytes. Unit tests include a constructed interaction, an indefinite
source block, block ownership and invariance of trial contrasts to
a common offset.

The independent projection analysis cannot verify the original
physical fit in isolation. An interval can be numerically resolved
yet fragile to the fitted model. In particular, changing the
measurement term alone between ICICC and ICCCC removes a narrow
shared interval. Do not interpret a small average effect as proof
that this term is irrelevant. No holdout or blind search was used.
