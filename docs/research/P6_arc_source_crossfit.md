# D-397 · Can a fixed assignment of fitted components preserve the gain?

## Scope

[D-396](P6_arc_source_transfer.md) identified a favorable subset.
We have already seen these images and some of these outcomes.
This is a post hoc safety screen to reject unsuitable proposals.
Passing could justify independent development testing only.

[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) study
how assumptions about source and potential regularity affect the
joint reconstruction. [Ephremidze et al.](https://arxiv.org/abs/2502.18571)
report model dependence for a cluster lens. Our engineering question
is narrower. Can we keep the entire source uncertainty block coupled
to the prediction while using the other view for the template and
incremental lens uncertainty? Swapping additive blocks preserves a
positive covariance but may break dependencies within a fitted model.
Treat the output as a ranking score only.

## Fixed comparison

Use the D-395 common strength rule for both choices. The reference
keeps all components from the same fit within each order. The
candidate takes O, M, G, p and W from the first fit and T and L from
the second. Average both orders at each trial before optimizing
strength. Both use the same mean image, masks and grid. The inputs
to scoring are observed unit scores and template penalties only.
No per-site switching or orientation choice. This comparison isolates
the component assignment. Neither arm replaces the existing detector.

Require a strict increase in unique nearest wins clearing zero and
the corresponding control maximum on nearby sites. Veto any loss of
a nearby radius win, any increased control maximum on any site or
any weaker nearby signed response at the nearest trial. Test both
the D-396 direct effect after reoptimizing strength and the score
difference against the separately fitted matched control at the same
position. Use inherited comparisons. Require exchange invariance
and agreement with both preceding reports. List every site, distance,
ties, nearest margins and changes in responses and control maxima.

Failure stops tuning component assignments here. The next branch
should test the reconstructed light itself under a physically
consistent forward model. Keep the holdout sealed.

## Reading the [screen](../generated/P6_arc_source_crossfit.md)

Reject the candidate. At 38709/210 the nearest trial now wins over
both the other trials and the control. Both methods already place
every nearby peak inside the radius. At 135499/114 both signed
responses weaken. The controls at 135499/113 and 135499/199 have
higher maxima. Stop searching assignments on these examples.

The [original cubic test](../generated/P6_arc_spline.md) changed
the finite halo pattern alone. The prediction and its uncertainty
use a piecewise linear brightness basis. Next check a common cubic
basis in the predictor, propagated uncertainty and template at
the existing geometry. Separate changes in the local source and
lens derivatives from fitting a different geometry.
