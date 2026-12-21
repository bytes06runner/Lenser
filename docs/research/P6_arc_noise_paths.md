# D-382 · Which part of the predictor imports noise?

## Protocol before computation

[Warren and Dye](https://arxiv.org/abs/astro-ph/0302587) separate
linear source inversion at fixed lens from lens fitting. [Suyu et
al.](https://arxiv.org/abs/astro-ph/0601493) discuss regularisation
of that inversion. Here the source-first decomposition is the one
actually used by [the joint predictor](../../src/lenser/arc_block.py).
It is a conditional numerical decomposition. No claim of a unique
physical split follows.

Use the complete [D-381](P6_arc_exterior_split.md) sample. Keep the
optical guard, fits and full joint subtraction of the halo response
fixed. Recompute the signed source predictor S on exterior pixels
with the original regularizer and fixed lens. Let L = O − S be the
increment from allowing linear lens corrections, including their
effect on fitted light. Verify the fixed-lens covariance and joint
transfer. Freeze these maps across noise interventions.

Use A = 0, S, L, O on the same realization of exterior noise. The
measurement noise becomes n_h − A n_e. Its covariance is

    D_h + A D_e Aᵀ.

For O include S D_e Lᵀ and its transpose. Test the identity against
the joint operator. Require neither individual path to be monotone
with respect to O as shared errors can cancel. Each noise arm must
have no more ideal information than the zero-import arm.

Match the endpoints to D-381 response and residual. For each D-379
fixed rival and each actual signal against zero, let q be squared
noise-normalized distance. Report the source cost averaged across
both switch orders, ((q0−qS)+(qL−qO))/2, and the analogous lens
cost. The signed interaction qO−qS−qL+q0 includes inversion effects.
Also measure q under a deliberately independent S and L covariance
as an algebra check. Never treat this as an observed draw.

Retain all views and controls. Show individual signed costs, expected
ranks, direct winners and control peaks. Compare nearby sites within
each bank. If one path consistently costs more, prioritize that
path for a variance-controlled image-only experiment. Preserve any
conflicts across sites or endpoints. No threshold or detector change.

## Reading the [attribution](../generated/P6_arc_noise_paths.md)

The source path usually costs more when the question is which
neighboring point caused the distortion. The native comparison
at site 114 in stream B reverses this ordering. For the injected
change relative to zero, the incremental lens correction costs
more at sites 113 and 114. Retain that distinction. The shared
draw can raise or lower separation relative to independent draws.

Prioritize source variance control for localization. A useful
proposal must preserve smooth reconstruction, lens response and
the full observed score. A benefit seen with supplied smooth
light alone is insufficient.
