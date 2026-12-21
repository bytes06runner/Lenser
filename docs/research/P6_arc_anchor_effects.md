# D-385 · Different reconstructions of the same mean image

## Design before calculation

[The D-384 comparison](P6_arc_paired_regions.md) retained a different
fit for each order of the exposures. [Suyu et al.](https://arxiv.org/abs/astro-ph/0601493)
discuss the dependence of regularised inversion on the lens model.
[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) analyze
degeneracy between source light and potential perturbations.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) show how a
substructure indication can depend on the source model in a cluster.
[O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714) study
lens-model complexity. These motivate separate checks of prediction,
weighting and template shape on identical measurements. The external
studies do not validate our simulator.

## Matched replay

Use every development site and both the no-halo and injected scenes
in D-384. For each scene verify the two exposure hashes, opposite
mate identities, masks, grid order, noiseless columns and arithmetic
mean under both orders. Require the same grid and optical exclusions
across controls and injections. Their mean images need not match.
Reproduce the original exterior fits. No new fit on the mean. Keep
all existing trial locations and exclude the supplied center.

Cross A and B versions of the exterior prediction O, the fitted
score covariance C and the raw native finite template bank T.
Use the same O for data and templates. For each combination define

    R x = x_held − O x_exterior
    U = R T
    W = Rᵀ C⁻¹ U
    score = Wᵀ mean − diag(Uᵀ C⁻¹ U)/2

Check by whitening and direct solves. Decompose every score into
smooth residual, simulated perturbation, mean direct noise and
negative half-energy. Verify zero perturbation on controls, frozen
signal response, and both endpoint maps and rankings against
D-377 and D-384 as applicable. Project the same mean noise through
both operators. For D the simulated single-image detector variance,
use (W_B−W_A)ᵀ D (W_B−W_A)/2 for the conditional change covariance.
Check the shared-noise cross term. This excludes refitting uncertainty.

## Attribution and reading rule

For each trial allocate B minus A by averaging the marginal change
of each switch over all switch orders. Check by inclusion-exclusion
and reversing the anchors. Preserve the crossed maps to expose
interactions. Verify closure for every pairwise contrast. Compare
root mean square contributions over all unordered pairs in each map.
This ignores common offsets. Report raw control maxima separately.

For distinct unique endpoint winners freeze the A winner versus B
winner and report signed contributions to the B winner's advantage.
Show all single switches from each end and retain ties. Separately
report the score gap between the best trial inside the inherited
radius and the best outside where defined. Show both anchors, all
sites, control peaks and ranks. A control has no true location.

Treat a factor as consistent only if it leads on each nearby injection
in pairwise magnitude. Preserve disagreement with individual winner
changes and controls. Mixed combinations are interventions on score
components, not fitted physical alternatives. No anchor selection,
detection threshold, independent performance inference or holdout use.

## Reading the [attribution](../generated/P6_arc_anchor_effects.md)

**Why the same mean changes rank.** Each exposure supplied a different
exterior fit before the common pixels were scored. The fits weight
correlated patterns of residual light differently. Across the whole
grid C leads the change in pairwise score differences at every nearby
injection and matched control. In the separate decomposition by
input light, the contribution of smooth mismatch leads those same
maps. These are complementary decompositions of the same score
change. Their magnitudes cannot be added across decompositions.

For the competing endpoint winners the C switch favors the B winner
under every tested combination at the nearby injections. Even so, at
site 114 changing C alone from AAA leaves the A winner in place.
Changing C with the template or prediction can reverse it. The
descriptive regional comparison identifies C as the largest contributor
to the inside-to-outside reversal there. The regional margin is more
sensitive to O at sites 113 and 210. The strongest competitor changes
with the question. The signed control reversal at site 114 is led by
the direct noise term despite the whole-grid smooth result.

These results do not establish that the estimated covariance is wrong.
The two anchors use the same mean measurement and different estimates
from their original exposures. Changes could reflect genuine uncertainty,
fit instability or both. Holding the remaining components fixed can
produce combinations that would never arise from a coherent fit.

### Follow-up design

Distinguish D-370's uncertainty-component removal from changes
*between anchors*. Reconstruct each fitted covariance from the held
measurement diagonal, incremental source uncertainty and the extra
lens term returned by the joint predictor. Check exact closure and
positive definiteness before computing scores. Replace each component
by its counterpart from the other exposure, keeping O and T fixed at
each original endpoint in turn. Compare the same C switches against
this archive. Report both directions, all rivals, regional margins,
signed smooth and injection transfer, and every control. Avoid choosing
a winning anchor or treating the supplied components as available in
an unseen image. Keep detector changes separate from the diagnosis.
