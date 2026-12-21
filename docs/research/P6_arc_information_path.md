# D-380 · Where does spatial information disappear?

## Frozen design

[D-379](P6_arc_grid_information.md) measures separation after
compression. [Heavens, Jimenez and Lahav](https://arxiv.org/abs/astro-ph/9911102)
and [Alsing and Wandelt](https://arxiv.org/abs/1712.00012) describe
conditions for preserving local information via compression. Here
we test finite template differences directly. [Vernardos and Koopmans](https://arxiv.org/abs/2202.09378)
motivate checking the prediction operator as well as the last score.

Reproduce every D-377 development fit and both moment banks. Keep
D-379's nearest and hardest ideal rival fixed for each injection.
Track all rivals as well. Append the actual simulated signal and
archived direct noise as diagnostic vectors only. No center channel
in the compression. Assume the smooth image is known and removed.
Use the same fixed diagonal noise D of the actual scene, sky plus
absolute mean counts, throughout. The two physical banks and the
control and injection fits can differ. Compare within each map.

For the stacked template and diagnostic vectors U and linear
measurement A, store

    K(A) = Uᵀ Aᵀ (A D Aᵀ)⁻¹ A U.

Use the full detector crop, held and exterior union, held minus
exterior prediction R, then the D-379 grid projections. Also store
held and exterior contributions separately. The whitened rows of
each nested map span a subspace of the previous one. Successive
Gram differences must be positive semidefinite, including the
signal coordinate. Verify additivity for disjoint subsets. For
compression use the archived grid covariance and column responses
after matching regenerated D-377 moments. Check D-379 separation,
observed residual-free score and analytic expected rank.

Report nearby fixed-rival distances, stage losses in squared distance,
and actual signal distances against zero. For each stage re-rank all
trials by unit-strength Gaussian likelihood using the actual injection
and direct noise with smooth light supplied. Include noiseless ranks,
fresh expected ranks, and control maxima. Keep the other views.
A better ideal separation need not yield an improved observed winner.

If most loss precedes score compression, changing the final score
alone has little scope. If the raw crop itself has weak separation,
avoid claims that more flexible reconstruction alone will recover it.
Use only as a simulation diagnostic. No blind search, thresholds,
training, or holdout access.

## Reading the [nested comparison](../generated/P6_arc_information_path.md)

The guard around exterior training pixels and the prediction step
together account for most of the fixed-pair squared distance lost
on these nearby views. Prediction costs more at site 210. The guard
costs more at site 114. The guard protects against overlap of the
optical footprint and cannot simply be dropped. Even the original
crop has weak separation for the close competitors on galaxy 135499.

Knowing the smooth light is a strong privilege. This comparison
cannot say that a detector can use all those pixels safely. Separate
the effect of subtracting a halo response predicted from the exterior
from the variability introduced by the exterior noise.
