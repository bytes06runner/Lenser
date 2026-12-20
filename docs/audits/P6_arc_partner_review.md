# Development review of the partner experiments

[Design and reproduction](../research/P6_arc_partner.md) ·
[Archive comparison](../generated/P6_arc_partner_order.md)

## Before interpreting the scores

The design review separated the previously selected patch locations
from the search across all sites. Continuous overlap captures how
much of the fitted light mapping is shared, including orientation
and pixel integration. A tiny shared interpolation tail alone should
carry little weight. Potential partners and the target are both hidden
during the exterior fit. The optical guard excludes pixels that use
any of the same pre-blur cells.

The code review identified a tie ordering issue. Reversing an ascending
sort reversed equal overlaps. Stable sorting on the negated overlap now
keeps the original order. The original and repeated results were retained.
The [replay](../generated/P6_arc_partner_order.md) found unchanged donor
membership and scores. Use the corrected archives.

The focused tests in `tests/test_arc_partner.py` check ray overlap
and support, tie selection, missing partners, optical separation,
nested geometry masks and averaging before choosing a peak. A dense
Gaussian calculation checks the light update, propagation of smooth
lens uncertainty, residual cost and changed candidate response in
both images. A separate masked-input fixture replaces hidden counts
with missing values before fitting. The archive report checks image
identities and the earlier context and whole-sector references on the
original streams.

## Independent recount

An independent read of the raw files reproduced the direction of all
available fixed-patch comparisons, fallback cases, ring site repeats,
annular coverage and fitted versus supplied geometry maxima. It used
previously reported site distances for the first localization check.
The [extent test](../generated/P6_arc_partner_extent.md) compares
geometric support only. It neither updates the prediction with exposed
pixels nor establishes the amount of usable light.

## Limits

The matches balance pixel counts. Radius and predicted brightness
can still differ because the assignment has no maximum discrepancy.
Spatial correlations can differ too. The annular archive includes fits
at a lens parameter boundary. All are retained. Changing the noise
draw does not create another galaxy. Some standardized noise is shared
within each pair, while shot amplitude depends on the mean. A changed
winning site alone says nothing about the false alarm rate. These
experiments leave the independent validation gate closed.

## Additional independent checks

A separate coordinate-based recount read the original donor archives
and the corrected search record. It checked the galaxy identities and
original image digests. It reproduced every localization count, the
fixed candidate changes and the differential search rows at the printed
precision. This was an archive check and did not repeat the image fits.

[Fixed candidate analysis](../generated/P6_arc_partner_transfer.md) ·
[Differential ranking](../generated/P6_arc_partner_contrast.md)

D-312 received a source-only review. It identified a validation gap
when no partners were available. The report now checks the empty
selection and refuses any invented scores for that case. Synthetic
tests cover rebuilding the guard, using a common fit, matching budgets,
mapping the selected pixels into the held covariance and rejecting
malformed empty records. No development outcome is assumed.

## Half-ring replay and numerical repair

The [original attempt and retry](../generated/P6_arc_partner_wide_check.md)
are retained. The failed run stopped the comparison on a covariance
symmetry error. The new source projection and augmented QR were
reviewed against the joint linear Gaussian equations. Dense fixture
tests use the pseudoinverse of a stacked design, including severe
column rescaling. Duplicate lens columns are rejected. No precision
floor or relaxation of the symmetry check was used.

An independent read of the raw archives confirmed the fit and mask
replay, matching budgets, losses and boundary flags. All completed
original patches retained their exact fit records and selections.
The [binding-coordinate replay](../generated/P6_arc_partner_bound.md)
reproduced the unrestricted predictions. Fixing active lens terms
never brought loss below the earlier D-307 comparison in these
patches. The gradients and bounds rule out treating this numerical
repair as evidence for a well constrained physical fit. Near-singular
systems can be unreliable even if the factorization succeeds.

## Separate windows and fixed-site responses

A separate calculation from the archive reproduced the D-313 losses,
D-314 fitted bounds, partner counts, whole-patch mixture losses,
candidate scores and mixture weights. The [recurring control](../generated/P6_arc_partner_side_scores.md)
increased in each noise stream and at both tested masses. The
advance criterion failed. Neither D-315 nor D-316 changes this decision.

The [score breakdown](../generated/P6_arc_partner_split.md) was
checked by an independent calculation using the stored centre and
mixture values, deriving the update difference as total minus
exterior. The printed loss and score changes agree. The fixed-site
diagnostics use prior selections. Exposure pairs and noise streams
must never be counted as independent galaxies.

The D-315 review verified exact coverage and common target pixels.
The reviewer also examined a different pooling of the edges and
centre. That pooling is excluded here. The protocol uses only the
edge fits in each edge mixture. A separate direct calculation with
shifted exponentials reproduced the reported edge-only losses,
peak scores and matched changes in both masses.
