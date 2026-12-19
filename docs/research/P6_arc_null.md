# Can a fitted smooth image predict its own false peaks?

[Earlier spatial controls](P6_arc_origins.md) · [Fixed model](../../src/lenser/arc_null.py) · [Learned model](../../src/lenser/arc_background.py)

## Why use controls at the level of a galaxy?

[He et al.](https://arxiv.org/abs/2202.10191) found that changing the
view of a simulated galaxy could create false positives under a
simplified main-lens model. [Ephremidze et al.](https://arxiv.org/abs/2502.18571)
illustrate a source-model failure in a cluster. Either mechanism may
leave a residual shared by the injection and the no-halo case.
[Hezaveh et al.](https://arxiv.org/abs/1601.01388) used matched noise
in simulations. [Stacey et al.](https://arxiv.org/abs/2508.02776)
later questioned the observational interpretation. These studies
motivate testing both statistical noise and the assumed mass model.
They do not calibrate our detector. See [references](../../paper/refs.bib),
[additional sources](P6_joint.bib) and [follow-up](P6_arc_profile.bib).

## The correction

In a fixed image the no-halo fit estimates a foreground deflection
and a shared nonnegative background brightness map. The local
approximation permits signed increments about that fit. The same
source nodes affect multiple arcs. Let r be the noise-weighted
residual and t the finite change for a trial halo. D maps changes
of source brightness and foreground parameters into detector space.
P penalizes differences between adjacent brightness nodes and
leaves the lens coefficients unpenalized. For fitted parameters x,

    a = (DᵀD + P)⁻¹ Dᵀt
    q = t − Da
    g = rᵀq + xᵀPa
    h = tᵀq

The previous joint statistic uses the improvement g − h/2 divided by
the global residual mean square with a unit floor. Even if the fitted
image exactly matched the data, xᵀPa could favor a particular direction.
Subtracting that term from g gives rᵀq. This is conditional on the
current fit. Refitting on simulated data could change D, t and x.

For fixed q and independent unit noise the variance of the new
numerator is qᵀq. In general h differs by the nonnegative penalty
aᵀPa. The centered statistic divides by the projected noise norm
and global residual scale. The guarded version replaces that whole
denominator with

    sqrt( Σᵢ qᵢ² max(1, rᵢ²) ).

An unusually bad pixel fit can then inflate the denominator. This
also happens for a real disturbance. Neither statistic is a Gaussian
significance. We calibrate the maximum after the full search. True
positions, companion images and simulator light are absent from
the scoring function. Only the simulated control uses paired noise.

## Learning which locations look unreliable

Predict the guarded score from negative galaxies only. Each position
has a radius, the local template energy, the projected variance relative
to energy, the size of the residual inflation, the normalized penalty
term and global residual scale. Distant positions add a weighted mean
and dispersion. The local target and all responses within the location
tolerance are excluded from those aggregates. Local energy and residual
scale can themselves depend on an injected halo. An extended physical
response can reach the distant pixels. Either effect can reduce signal.

Expand features through degree two. Standardize inside each training
fold and minimize average squared error plus a penalty on the squared
slopes. Hold out an entire galaxy at a time to choose the penalty,
then fit once on all training negatives. Subtract the predicted map.
Use a disjoint set of negative galaxies to calibrate the maximum for
both the corrected map and its controls. Previously studied evaluation
pairs measure the net effect. An improvement on negatives alone would
not establish that halo positions can be recovered.
