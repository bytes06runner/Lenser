# D-387 · What changes the uncertainty of reconstructed light?

## Design before looking at the results

[D-386](P6_arc_anchor_covariance.md) identified conditional source
uncertainty S as the leading contribution to score changes across
nearby grids. It cannot identify which input to S changed.
[Suyu et al.](https://arxiv.org/abs/astro-ph/0601493) studied
regularization for a fixed lens potential. [Tagore and Keeton](https://arxiv.org/abs/1408.6297)
tested how gridding and interpolation affect the inversion.
[Vernardos and Koopmans](https://arxiv.org/abs/2202.09378) show why
source and potential structure can be degenerate. [Ephremidze et al.](https://arxiv.org/abs/2502.18571)
found a candidate that depended on the source model in a cluster
lens. We compare numerical contributions within one fitted model
using previously studied simulations. None of those external
studies supplies a matched benchmark or detection threshold here.

## D-387 · Complete source design versus exterior weights

Replay the original anchors and matched mean images. Hold the exterior
predictor O, trial template T, measurement M and incremental lens term L
at each of the D-386 combinations. Switch the complete design D = (X,H)
and the diagonal exterior precision W separately inside

    S(D,W) = H (P + Xᵀ W X)⁻¹ Hᵀ.

X and H are the exterior and held rows of one blurred source mapping.
W uses sky variance plus absolute fitted counts on exterior pixels.
It is distinct from the weights used by the nonlinear optimizer.
Require identical pixel order, masks, trial grid, source lattice,
optics, coefficient convention and gradient precision P. Verify
native endpoint covariances and D-386 terms, scores and rankings.
Never use the supplied center to choose a score or a fit.

Average the signed marginal effect of each switch over both orders.
At each O,T average over M,L predecessor sets with the same weights
as D-386 uses for O,T. Apply the O,T weights last. Recover the D-386
S contribution before computing root mean square (RMS) over every
unordered trial pair. Require closure by signed term, location and
pair, and for recomputed maxima. Check fixed contexts and reversal.
Report the larger RMS per nearby injection, and paired controls
separately. Require consistent leadership across nearby injections
to call a lead consistent. Report both orders, keep all sites,
distinguish fixed winner contrasts from full rankings and report
the inside-minus-outside gap at the inherited radius. For controls
use maximum score. Empty regions yield no comparison.

## Conditional follow-up · D-388

The [fit](../../src/lenser/patch_prediction.py) uses peak exterior
counts p as its brightness unit. The [source design](../../src/lenser/arc_prediction.py)
includes p. Identical numerical P in fractional units implies P/p²
in counts. Thus the complete design is not a pure geometry intervention.
Cache the full crossing of fitted ray geometry G, positive exterior peak
p and W in the same replay to avoid repeated fitting. Verify the source
matrix against the lens rays and blur, and solve again in count units.
If D leads consistently, split D by averaging G and p over both
orders inside each W context. Both designs keep X,H together.
Recover D-387's signed design effect and apply the same reporting rules.

All swaps are diagnostic. They hold correlated downstream quantities
fixed and cannot by themselves establish which fit is correct.
These repeated views do not provide independent validation.
Keep the detector unchanged and the final holdout sealed.

## Reading the [D-387 report](../generated/P6_arc_source_design.md)

Changing the complete source design had a much larger effect than
changing the exterior precision in every nearby injection and control.
The lead survived reversing the order. Changing only exterior precision
left the nearby injected winners unchanged from either original fit.
The design switch favored B’s winner over A’s in the signed attribution
at each nearby injected site, yet its regional contribution favored
outside. A preferred trial in one fit need not be a better location.

D-388 qualifies under the stated rule. Separate the scale from the
rays before drawing conclusions about the mapping.
