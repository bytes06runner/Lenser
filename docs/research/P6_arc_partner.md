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

## Prepared extension to the half-ring

D-312 masks the entire opposite half of the annulus and rebuilds
the optical guard before any fitting. The narrow and wide selections
use the same exterior estimate. When both can supply partners,
reduce the pixel count to the smaller available budget and repeat
the matching. Log the context change from D-307 separately.
When only the wider region can supply a partner, its comparison
with context is informative but it cannot enter the paired comparison.

The implementation and synthetic checks are complete. The numerical
development replay is pending. With external power and the usual
single-threaded math settings, use the following commands in order.

```sh
caffeinate -i .venv/bin/python scripts/s3_arc_partner_wide.py
.venv/bin/python scripts/s3_arc_partner_wide.py --report
```

Check each matched control loss change and each fallback. Inspect
fits at parameter limits before interpreting any apparent gain.
These locations were selected on the images and remain diagnostic.
