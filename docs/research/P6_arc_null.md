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

## Controlled change in parent mass

The angular deflection for a truncated Navarro–Frenk–White halo depends
on its internal length scales. The test holds the concentration and
the truncation-to-scale-radius ratio fixed. At one lens redshift the
characteristic density then stays fixed, the scale radius varies as
the cube root of mass, and the deflection at that radius varies as
the square of the radius. Recompute both angular parameters and verify
the inverse conversion. This controls the physical change in the
simulator. The search grid and mass template stay fixed. The study
does not model scatter in the mass–concentration relation as a
function of changing mass.

## Joint location and no-halo decision

The alternative classifier sees the same features at each grid point.
It learns from a noisy no-halo exposure and an independently noisy
injection in the same field. The labels are the no-halo option and
the nearest candidate, respectively. Only training uses these labels.
Compress long-tailed signed responses with the inverse hyperbolic
sine. Add logarithms of positive energy and variance diagnostics.
Center and scale the columns using training scenes only.

For standardized features f at position j and K templates, use

    zⱼ = b + wᵀ fⱼ − log K
    z₀ = 0  for the no-halo option
    loss = Σ images [log(1 + Σⱼ exp zⱼ) − z(label)] + ‖w‖² / 2

Every image has equal weight. The intercept b is free. The score
for presence is log Σⱼ exp zⱼ. A location is the largest individual
logit. The offset gives equal prior weights to templates, which are
not equal areas on this polar grid. A probability interpretation
outside this development population would require further calibration.
We use a separate no-halo sample to decide when to raise an alarm.

## What survived the checks?

The [smooth correction](../generated/P6_arc_null.md) can downweight
pixels with residuals too large for the noise model. The
[background predictor](../generated/P6_arc_background.md) reduced
average error on negative images but lost useful locations. Fitting
the entire field rewards many easy positions while the worst
remaining peak can still win. The [mass transfer check](../generated/P6_arc_mass.md)
kept the original template and failed to recover the smaller injections
at the calibrated cut.

The [joint decision trial](../generated/P6_arc_choice.md) froze the
model before drawing calibration and evaluation galaxies. All methods
fit the noisy exposure in isolation. The learned method failed the
required improvement check. Guarding produced fewer false alarms in
this sample at the same count of located small injections. That
descriptive result does not justify selecting a method on these data.
The [failure breakdown](../generated/P6_arc_choice_diagnosis.md)
points to the competition between locations. The injection often
improved the relative score nearby, but a distant peak usually won.
Independent noise in the negative exposure can also change the margin.

The [random-position calculation](../generated/P6_arc_chance.md)
shows why matching the same small injection across methods is weak
evidence. The inference is conditional on alarm positions and uses the
simulated area distribution. The stronger mass has more spatial
agreement than this reference would typically produce. No discovery
test was planned for that comparison.

## Next development comparison

On already examined controls, compare the original search with
physically rescaled halo templates on the same grid. Change the grid
spacing separately to isolate sampling effects. Each blind search
must calibrate its maximum over **all** masses and positions on
negative images. Also score known positions separately after fitting
to diagnose whether the signal survives source reconstruction.
Keep the nuisance correction fixed. Reusing controls for this
diagnosis leaves the next galaxies untouched. Record a new comparison
before drawing from the [remaining pool](../generated/P6_arc_pool_after_choice.md).
