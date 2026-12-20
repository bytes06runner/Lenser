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
