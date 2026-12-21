# D-386 · Why the fitted weights move on common pixels

## Protocol before computation

[Tagore and Keeton](https://arxiv.org/abs/1408.6297) describe how
gridding and regularization affect reconstructed light. [Vernardos
and Koopmans](https://arxiv.org/abs/2202.09378) examine source and
lens degeneracy. [Hezaveh et al.](https://arxiv.org/abs/1601.01388)
study source priors and instrumental effects in an interferometric
substructure search. Their data and thresholds differ from ours.
These motivate separating conditional fit uncertainty from detector
noise while holding the measured image fixed.

[D-370](P6_arc_covariance.md) already exchanged covariance blocks on
controls. D-386 explains the weight contribution to [D-385](P6_arc_anchor_effects.md)
on complete common-image score maps for injections and controls.

## Reproduction

Keep all prior sites, matched mean counts, visible and held masks,
grid order, blur, signed source regularizer and exterior fits. Check
both exposure hashes, D-385 mean, grid and mask hashes, and matched
control identities. Exclude the supplied position. Refitting is only
to reproduce the two archived anchors. No fit to the mean image.

For each anchor recover the joint score covariance C = M + S + L.

* M is the model's held measurement diagonal. The fitted absolute
  brightness can change even though the sky and observed counts
  are fixed. This is not a change in telescope noise.
* S is conditional source uncertainty with geometry fixed. Subtract
  M from the source-only predictive covariance. For exterior design X,
  held design H, prior precision P and fitted exterior precision W,
  S = H (P + Xᵀ W X)⁻¹ Hᵀ.
* L is the extra covariance of allowing local lens changes after
  the source solve. This includes coupling to fitted light. It does
  not represent an independent physical component of the lens.

Keep the exterior predictor O and raw native templates T at each
combination of anchor choices. Switch M, S and L independently.
Check the D-370 semidefinite and symmetry conditions, reconstruction
of both original totals and positive definiteness of every sum. No
clipping or added diagonal. Check the signed smooth, injected,
mean-noise and negative half-energy terms and all original D-385
scores and winners. On controls the injected term must vanish.

For fixed O,T let r and u be the residualized mean and trial.
Check triangular whitening against direct solves. For every
single-block switch from V to V' check the score change via

    −uᵀ V'⁻¹ (V' − V) V⁻¹ (r − u/2).

## Allocation and interpretation

Average each block's marginal contribution over switch orders within
each fixed O,T context. To recover D-385's C allocation, combine
the **signed** results for AA, AB, BA, BB with weights
(1/3, 1/6, 1/6, 1/3). These are the probabilities of each set of
predecessors of C in the outer permutation. This is a nested
allocation. Check reversal and closure against D-385 for each signed
term and every score contrast. Inspect the fixed AA and BB contexts
separately. Report conditioning and keep the full crossed maps.

Primary comparison is the largest root mean square contribution
across all unordered trial contrasts within each nearby injected
site, with controls shown separately. Call a lead consistent only
if the same block leads every nearby injection. Report signed
changes to the advantage of B's winner over A's where both are
unique and distinct. Recompute inside versus outside maxima for
every switch at the inherited radius. Keep undefined comparisons
explicit. Include all controls and off-region views. Preserve
disagreements across criteria and sites. Never choose an anchor.
These numerical interventions diagnose sensitivity. They cannot
establish miscalibration, improved detection or physical causality.
No detector changes, fresh training or holdout access.

## Reading the [results](../generated/P6_arc_anchor_covariance.md)

For a fixed prediction and trial the score is uᵀ C⁻¹ (r − u/2).
Even when the measured counts are identical, each exterior fit
can assign different uncertainty to a spatial pattern. This changes
both the weight on the residual and the penalty on the trial.

Conditional source uncertainty S led the nested all-pairs comparison
at every nearby injection and its control. The fitted measurement
diagonal never led that comparison. Lens uncertainty L led for
38709/210 injected with the prediction and template fixed at A.
At 135499/114 injected, S pushed the regional advantage down and L
partly offset it. L led the change in the corresponding control
maximum. The question being measured matters.

A descriptive check after the primary analysis exchanged only S
starting from A. Each nearby injection then favored B's winner over
A's in a direct comparison. Only 135499/114 selected B's winner
across the grid. Elsewhere another trial won. Neither fit supplies
ground truth. These reused scenes do not show better localization.

## Proposed follow-up · D-387

Separate changes inside S. A different fitted lens can move the
rays used to predict source light. A different fitted brightness
can also change the precision of the exterior pixels. Keep the
exterior and held designs (X,H) together for each geometry and
exchange W between fits. First verify common pixel order, masks,
units, source coordinates, prior precision P and dimensions. Stop
on incompatibility. Reproduce both S endpoints before interpreting
any hybrid.

At each fixed O,T,M,L in D-386, average the marginal changes of
the design and precision over both orders within the S switch.
Preserve the outer weights. Require agreement with the signed
D-386 S contribution across trials and moving regional maxima.
Report direct winner contrasts alongside full rankings, control
maxima, and the injected term. Keep both fits and the existing
detector. Do not use the supplied location for prediction.
