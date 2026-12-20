# Does the predicted distortion resemble the injected distortion?

## D-354 — physical response on existing development images

[Despali et al.](https://arxiv.org/abs/2111.08718) motivate comparisons
at fixed positions. [He et al.](https://arxiv.org/abs/2202.10191) and
[O’Riordan and Vegetti](https://arxiv.org/abs/2310.10714) motivate checking
the smooth deflection model. This experiment shares their concern about
ambiguous lens structure. Its selected simulated disks cannot reproduce
a survey sensitivity map or establish a lower detectable mass.

D-269 measured penalized loss on different fits. D-295 moved the light grid.
D-317 changed the residual predictor while holding templates fixed. D-339
removed additive score terms. Here we change the template itself while
holding the map from exterior to hidden pixels fixed within a comparison.
The native template already uses a finite displacement. Write it as
T = B[S(β − α) − S(β)], with blur and integration B, source light S,
smooth rays β and halo deflection α. The reference d is the simulated
difference of noiseless count images. Supply exact inputs for diagnosis
only. When swapping the lens keep the fitted grid origin fixed and use
absolute source coordinates for the continuous source. Hybrid swaps can
misalign the source. A refit on the exterior addresses that coupling.

For each exterior operator A and fixed joint whitening W, compare
W(T_H − A T_E) with W(d_H − A d_E). Before subtraction A is zero.
Hold W fixed to avoid attributing weight changes to subtraction.
The additional joint step depends on fitting source first. Terms need
not be independent or positive. Power here is a weighted squared norm.
It does not measure photons lost, detection probability or significance.
