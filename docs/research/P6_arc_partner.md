# Can a second distorted view of the same source distinguish a halo from a bad reconstruction?

[Fixed locations](../generated/P6_arc_partner_patch.md) · [Search](../generated/P6_arc_partner_ring.md) · [Review](../audits/P6_arc_partner_review.md)

## What changed

Different images of a lensed galaxy can have opposite orientation
and show the same source features. The [earlier study](P6_arc_context.md)
added an entire opposing region to the prediction. It improved some
predictions while leaving the search pointed far from the injected
mass. Here we ask whether the pixels that trace back to the same source
feature carry extra information. Both views are regions of the same
exposure. The paired no-halo simulation never enters the detector.

[Minor](https://arxiv.org/abs/2408.11090) examined consistency across
multiple images under pixel integration. [Ephremidze et al.](https://arxiv.org/abs/2502.18571)
describe how source modeling can mimic substructure in a cluster lens.
The regularized inversion follows the principles in
[Suyu et al.](https://arxiv.org/abs/astro-ph/0601493) and the joint
light and mass treatment is motivated by
[Vegetti and Koopmans](https://arxiv.org/abs/0805.0201).
Our pairing and control choices are exploratory.

## Which pixels can inform the fit?

D-307 fixes the union of earlier D-306 winning positions. Each
location has a disk of the D-240 radius and an opposing D-279
sector. The earlier winners saw these images. Their selection bias
remains even after masking. D-308 separately uses the D-279 sectors
in both directions and receives no candidate shortlist. The whole
search grid enters each direction. Neither experiment estimates
a detection rate on independent galaxies.

In both tests withhold the target and entire potential partner
region before any fit. Remove all exterior pixels sharing a pre-blur
cell with either. Estimate the lens, light scale and shot variance
from the remaining context. Use the same exterior fit across all
comparisons within a fold.

## Pairing rule

Integrate the fitted source-grid interpolation weights over each
pixel and its blur footprint, separating positive and negative
orientations of the lens mapping. Normalize a donor pixel over all
its nodes and orientations. Sum the target weights across the patch,
normalize and reverse the orientation labels. The overlap is the sum
of the elementwise minima of these distributions. A faint geometric
tail can contribute very little even when the sets intersect.

Apply the [fixed support and separation settings](../../configs/p6_s3_arc_partner_v1.yaml).
Select the most overlapping eligible pixels that clear the specified
gap above the lower half. Match each to a lower-half pixel without
replacement by minimizing total squared distance in standardized
log predicted brightness and radius. Report achieved differences.
Equal counts do not guarantee equal information or spatial clustering.
Where pairing is impossible retain the context in both arms.

## Prediction and scoring

Use the D-277 Gaussian linearization. K contains the exterior
precision for the reconstructed light and local smooth lens changes.
Use the exterior data to anchor unpenalized directions. Compute the
predicted mean and covariance jointly for target and candidate
donors, including the cross terms. The donor gain G uses the
source-only covariance at fixed lens. Propagate the full covariance
C, including lens uncertainty, through the resulting residual map.
This prevents the donor from refitting the exterior lens estimate.

For target and selected donor residuals r and a fixed candidate
image response d, let A be the propagation of exterior changes into
the withheld prediction. With E for exterior and H for the withheld
region, calculate

    δ = d_H − A d_E
    t = δ_target − G δ_donor
    u = r_target − G r_donor
    V = [I, −G] C_selected [I, −G]ᵀ
    score = tᵀ V⁻¹ u − tᵀ V⁻¹ t / 2.

The detector therefore accounts for a candidate's effect in the
other view as well as outside the patch. The template energy is
tᵀ V⁻¹ t. A small value can indicate weak response or high
uncertainty. Predictive loss uses the quadratic residual and log
determinant of V per target pixel, omitting the common Gaussian
constant. Gaussian assumptions and the local linearization are
approximations. The model does not integrate over distinct lens
solutions.

The location search averages the dependent directional scores
before choosing the best mass and site. The same site in the
control and injection can reflect both shared structure and the
shared standardized noise draws. Scores have no significance
interpretation. Only the reported search receives no candidate
list from earlier results. Detection would require new calibration,
paired recovery gains and independent development validation.

## Reproduction

Run the following in the repository with its Git history to read
the immutable archives. No image regeneration is needed for reports.

```sh
.venv/bin/python scripts/s3_arc_partner_report.py patch
.venv/bin/python scripts/s3_arc_partner_report.py ring
.venv/bin/python scripts/s3_arc_partner_order.py
.venv/bin/python scripts/s3_arc_partner_extent.py --report
```

The numerical replays used the existing licensed COSMOS stamps and
previously examined simulations. Use each result's producing commit
in a clean checkout with an empty output destination. Keep the same
thread limits as the [lens fit experiments](P6_arc_tail.md).

```sh
caffeinate -i .venv/bin/python scripts/s3_arc_partner.py patch
caffeinate -i .venv/bin/python scripts/s3_arc_partner.py ring
caffeinate -i .venv/bin/python scripts/s3_arc_partner_extent.py
```

## Findings and limitations

The [patch predictions](../generated/P6_arc_partner_patch.md) improved
with higher overlap on every available matched control comparison.
This also held for injections. The [sector search](../generated/P6_arc_partner_ring.md)
showed lower mean predictive loss on each galaxy, yet high overlap
missed the localization tolerance in every stream. The full opposite
sector predicted the annular targets better on average in each galaxy.
It also missed every location. Several peaks recurred in the controls.
Keep the earlier reference and its calibration unchanged.

The [geometry check](../generated/P6_arc_partner_extent.md) found a
specific reason for a missing match. Even the supplied smooth lens
placed the strongest available geometric matches outside the original
sector. The fitted lens showed the same pattern. Expanding the area
after the fit would reuse observed pixels as if they were unseen.
A future comparison must withhold the larger area from the start,
then rebuild the optical guard, fit and uncertainty. Support alone
does not guarantee a bright or informative second view.

### Does the injection move the score in the right direction?

The [fixed comparison](../generated/P6_arc_partner_transfer.md) uses
the nearest small template to the known position. Its rival comes
from the other noise stream's high-overlap control. Hold both indices
fixed for all methods in the measurement stream. For each template
take the difference between injected and control scores. Subtract
the rival change from the nearby change. This removes a fixed
advantage that the rival already had in the control from the *change*.
The final injection gap still includes that advantage.

Every high-overlap comparison shifted toward the injection. The same
direction of change appeared for the other methods. Usually the
distant rival still won. Even where the fixed rival lost, another
distant site won the search. The changes include any shift in the
fitted lens, source, donor membership and shot amplitude. They cannot
be used at inference time. The result motivates testing how much
of the search score recurs across selections of donor pixels.

### Can subtraction remove recurring peaks?

The [differential search](../generated/P6_arc_partner_contrast.md)
uses the same image twice. It subtracts the low-overlap score at
each mass and site from the high-overlap score before choosing
a winner. A bias shared equally by both scores would cancel, as
would any genuine signal shared equally by both. The difference
has no calibrated probability interpretation.

Exact control repeats became less frequent. The new locations
were still outside tolerance, and a contrast could win even when
both component scores were negative. Do not use this subtraction
as an alarm or change the tolerance. A useful follow-up is to test
a broader, optically isolated donor region with the same target and
donor budget, checking whether the exterior fit loses precision
when more pixels are reserved. Start with the existing fixed patches
before attempting another search.

Reproduce the follow-ups from the same committed archive with

```sh
.venv/bin/python scripts/s3_arc_partner_transfer.py
.venv/bin/python scripts/s3_arc_partner_contrast.py
```

## Extension to the half-ring

D-312 masks the entire opposite half of the annulus and rebuilds
the optical guard before any fitting. The narrow and wide selections
use the same exterior estimate. When both can supply partners,
reduce the pixel count to the smaller available budget and repeat
the matching. Log the context change from D-307 separately.
When only the wider region can supply a partner, its comparison
with context is informative but it cannot enter the paired comparison.

## What did the wider window cost?

The [wide replay](../generated/P6_arc_partner_wide.md) found partners
for the previously unmatched site. Those pixels helped relative to
the wide fit's own context. But reserving the opposite half-ring
hurt the [exterior prediction and overall prediction](../generated/P6_arc_partner_wide_check.md)
across the development galaxies. The wide and narrow match counts
were equal within comparable wide-fit patches. The end-to-end
comparison with the old fit also changes the budget and the fitted
lens. No lens fit in the wide experiment avoided parameter limits.

### Numerical checks

The first attempt failed the covariance symmetry check. D-312
retains this failed record. The retry uses block elimination to
factor the same local Gaussian system. Let E and J be the exterior
source and lens designs, P and H the corresponding held designs,
W the exterior inverse noise variance matrix, and D the scaled
source difference operator. With K = EᵀWE + DᵀD, form

    Z = K⁻¹ Eᵀ W J
    R = J − E Z
    T = H − P Z
    S = Rᵀ W R + (DZ)ᵀ DZ.

A QR factorization of the stacked, column-scaled W½R and DZ gives
a triangular factor for the residual lens precision. The mean
transfer gains T S⁻¹ Rᵀ W and the covariance gains T S⁻¹ Tᵀ over
the source-only terms. This avoids the subtraction of large, nearly
equal contributions to the precision. No physical constraint or
regularization strength changed. The [replay comparison](../generated/P6_arc_partner_wide_check.md)
checks every completed original patch.

### Sensitivity to binding lens coordinates

[D-313](../generated/P6_arc_partner_bound.md) fixes the active
coordinates during the local covariance and response calculation.
The nonlinear reconstruction, blur, selection and other fitted
quantities stay unchanged. The labels m3 and m4 indicate angular
patterns in the deflection model, with a and b for the alternate
phases. Most binding terms were angular. Holding them fixed changed
loss in both directions. The wide fits still predicted worse than
the old patch approach. Neither unrestricted nor fixed coordinates
implement a one-sided posterior at a physical limit. The reported
projected gradients caution against interpreting optimizer termination
as evidence of a stationary fit.

## Separate narrow windows

D-314 keeps the same target disk while moving the opposing window
one sector clockwise or counterclockwise. Rebuild the guard and fit
independently in each configuration. The centre uses the original
D-307 archive. A pixel may inform the exterior in one configuration
and serve as a donor in another. The target never enters the fit.
Unavailable matches retain their own exterior prediction.

Each configuration gives a predictive loss L per target pixel and
a log score s for a candidate. For a patch of n pixels, the equal
mixture score is

    logsumexp(−n L + s) − logsumexp(−n L).

The normalizing constant cancels because every term predicts the
same patch. This combines densities over the whole patch and allows
a poor prediction to have little influence. These overlapping fits
are dependent. The resulting score cannot be used as independent
evidence across windows or compared across different target disks.

The [separate-window mixture](../generated/P6_arc_partner_side.md)
improved mean control and injected loss on every design galaxy.
No new fit reached a lens limit. But at the [recurring control site](../generated/P6_arc_partner_side_scores.md)
the maximum over mass grew in each noise stream. None of these
windows found a qualifying partner there. All used their own exterior
fallback. The gain in prediction elsewhere does not meet the rule
for extending this method to a location search.

### Remaining coverage

D-315 tests only the disks without any match across the centre and
adjacent windows. Split the remaining opposite half of the annulus
into its angular edges. Each prediction gets its own exterior fit,
guard and donor selection. Combine the edge densities with equal
weights. The wide archive is used only to check coverage. Pixels
are never imported from the wide selection. The edge comparison
was designed after seeing these results. Even a lower score at
this known false peak would need a separate test of response near
real injections.

The [edge replay](../generated/P6_arc_partner_edge.md) found partners
on both sides without hitting a lens bound. The recurring control
score changed in opposite directions across noise streams relative
to the original centre prediction. Relative to the same edge fits
without the partner update, both control peaks rose slightly and
prediction loss increased. This test addresses a missing piece of
geometric coverage. It does not justify using the edge rule as a veto.

### Which part helped?

The [component check](../generated/P6_arc_partner_split.md) starts
with the change from the centre prediction to the mixture when
neither receives a partner update. The remaining term is how much
the update changes the mixture relative to how much it changes the
centre. Together they account for the full difference.

On each galaxy and stream the alternative exterior fits lowered
average control loss before partner updates. The difference between
the updates usually offset some of that gain. At the recurring site
the increased control score came entirely from the exterior fits.
The matched views were unavailable there. At previously selected
sites near an injection, the change in response to adding the halo
varied by galaxy, site and noise. This decomposition cannot establish
whether one view is intrinsically more informative than another.

Keep the original reference. The next development question is whether
the large score without a halo follows the fitted smooth mapping or
the fitted source light. At identical target disks and exterior masks,
compare inferred and supplied smooth rays with the same light prior.
Recompute the light at each mapping and isolate direct noise, smooth
prediction error and the injected contribution at fixed masses. Verify
the sum before interpretation. Use the supplied lens for diagnosis only.
Examine the recurring control and the previously selected nearby disks.
A reduction that also erases the injection response would be insufficient.

### Reproduction

Run these reports from a checkout with the recorded Git history.
They read committed records. The first, third, fourth and sixth
commands also have numerical producers invoked by omitting
`--report`. Use empty destinations, the recorded producing commit
and local COSMOS data for numerical reproduction. The original
incomplete D-312 archive predates the block solver. Keep it for
the comparison.

```sh
.venv/bin/python scripts/s3_arc_partner_wide.py --report
.venv/bin/python scripts/s3_arc_partner_wide_check.py
.venv/bin/python scripts/s3_arc_partner_bound.py --report
.venv/bin/python scripts/s3_arc_partner_side.py --report
.venv/bin/python scripts/s3_arc_partner_side_scores.py
.venv/bin/python scripts/s3_arc_partner_edge.py --report
.venv/bin/python scripts/s3_arc_partner_split.py
```
