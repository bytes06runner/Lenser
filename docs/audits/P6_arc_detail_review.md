# D-433 · Review of reciprocal prediction

## What was checked

Independent design reviews recommended compact fit inputs, exact
blur guards, reciprocal prediction from a single fit, and matching
the marginal detail covariance across views. Implementation review
checked the masked fit, original draw and geometry identities,
noise accounting, conditional Gaussian algebra and score aggregation.
The positive cubic point prediction and the signed joint covariance
are an approximation. They are not a calibrated posterior.

The producer checks the disjoint optical supports and the
compact F vector after poisoning. It checks a feature-space
conditional update against direct conditioning for both detail
arms. Tests cover identical and swapped rays, grid edges,
asymmetric support, nontrivial blur, validation changes, zero
amplitude, correlated Native predictions, hierarchy and cutoffs.
Landmark ties use detector order even when the donor is reversed.

The [independent fit check](../../scripts/s3_arc_detail_check.py)
recomputed the first archived exterior fit with all non-fit
measurements blanked. Fit outputs were identical. Prediction
errors were checked with the precision matrix. Joint minus donor
log densities reproduced the saved conditional scores in both
directions. This end-to-end check covers a single example. The
producer checks compact-input invariance throughout the roster.

The initial verification script emitted numerical warnings in
the determinant routine despite matching the archive. The revised
check verified log determinants by eigenvalues and QR, required
finite results and passed with runtime warnings treated as errors.
The warning was in the cross-check, outside the scoring code.
The measurement files were unchanged.

A separate standard-library calculation used the locked settings
and original D-433 files without project imports or the generated
report. It confirmed the exposure counts, paired coverage,
equal-galaxy means, omission results and both failed gates.
The [report](../generated/P6_arc_detail.md) repeated byte for byte.

## Limits

The two views are separated in detector space. Source overlap is
estimated and parity can be mixed. A shared discrepancy may arise
from lens geometry, source structure or optics. Unshared detail
can still change the donor correction through the Native covariance.
Failure here rejects this prescription on the examined development
scenes. It cannot rule out multiple-image reconstruction in general.
No halo-response or localization claim follows.
