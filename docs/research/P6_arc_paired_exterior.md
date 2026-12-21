# D-383 · Can a second exterior measurement help?

## Design fixed before analysis

[D-382](P6_arc_noise_paths.md) points to noise propagated by the
light fit. [Zackay and Ofek](https://arxiv.org/abs/1512.06872)
describe combining astronomical images under explicit assumptions.
Here the development streams have the same expected image, grid,
pixel scale, point spread function and per-pixel variance. Check
both hashes, their different stream keys, and noiseless equality.
Use the arithmetic mean only in that matched setting. These repeats
do not supply additional independent galaxies.

Keep the original D-377 native map, exterior mask, source fit,
geometry, prediction operator O, scoring covariance C, and templates
T frozen on anchor A. Repeat with B as anchor. The second image
contributes exterior pixels only. Use both orders without selecting
the better one. For the source-only predictor S and incremental
lens correction L = O − S, set A to zero, S, L or O. Change
the predicted held light by

    A (other_exterior − anchor_exterior) / 2.

Subtract this from the observed residual. Rank the same grid using
the same T and C with no added center trial. No simulated clean
counts or labels enter the new score. This is a fixed-anchor score,
not a recalibrated likelihood. It consumes an additional exposure.
The nonlinear geometry and the template bank still use the anchor.

At fixed fit an identical perturbation added to both images cancels
from the update. Check signed response and equality of the smooth
and signal terms, verify the full score from data, and confirm that
blinding the other held pixels changes nothing. For trial differences
with exterior weights w from O and u from A, the old direct exterior
variance is wᵀDw. The new variance is

    (w−u/2)ᵀD(w−u/2) + uᵀDu/4.

Full averaging halves this term. Partial averaging can increase
it through shared noise. Use simulated variance only to audit the
D-379 fixed-rival contrast. Reproduce prior observed rankings and
check linear additivity of source and lens score changes.

Primary candidate is source averaging. Lens and full averaging are
diagnostic comparisons. Record paired ranks, unique nearest and
radius wins, control peaks and peak distance on every development
view. Require a strict nearby nearest gain, no lost nearby radius
wins, no increase in any control maximum and no lost signed direct
response to advance. Report all disagreements. Keep the guard and
v3 sealed. Independent galaxies and nonlinear refits remain required.

## Reading the [comparison](../generated/P6_arc_paired_exterior.md)

The source update lowered exterior variance in each nearby fixed
contrast, preserved signed transfer and kept the same nearby radius
wins. It missed the required nearest improvement and raised some
control peaks. Reject this update. The lens and joint comparisons
also give no nearest gain. Do not select a favorable anchor.

A post hoc check restores held-pixel noise to the variance budget.
The exterior term changes much more in percentage terms than the
total. D-381 compares ideal separation after changing the covariance
and removing smooth error. This experiment changes an observed
prediction with fixed weights and the original smooth errors.
The two effects have different denominators and different questions.

For a possible follow-up use disjoint exterior and held averages
on both streams. Compare equal exposure budgets, preserve the guard
and validate the estimated variance for the whole fixed score.
Specify how a common fit, an anchor fit and the held measurement
differ before rerunning. Require independent development scenes
before any promotion.
