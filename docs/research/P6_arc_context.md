# Can the second image help when we have to infer the lens?

[Earlier donor study](P6_arc_donor.md) · [D-277 measurements](../generated/P6_arc_context.md)

The earlier donor test used the simulator's smooth lens and selected
regions on that basis. An observer does not have this information.
We now estimate the lens outside fixed opposing detector windows and
ask how much the held image improves, then check where the search points.
These are previously examined simulations with COSMOS sources.

## Physical and statistical motivation

[Stacey et al.](https://arxiv.org/abs/2508.02776) describe how an
inadequate fit to a smooth lens can imitate a compact perturber.
[Minor](https://arxiv.org/abs/2408.11090) examines how pixel integration
changes consistency across images. [Suyu et al.](https://arxiv.org/abs/astro-ph/0601493)
give the regularized source inversion framework. The local expansion
below builds on the distinction between changes to the source and to
the lens in [Vegetti and Koopmans](https://arxiv.org/abs/0805.0201).
The fixed windows and donor controls are development choices here.

## What each fit can see

Before looking at the exposure, set aside the opposed windows along
one detector axis. Exclude every exterior pixel sharing a pre-blur cell
with either window. Run the earlier masked foreground pipeline, including
initialization, variance estimation and peak scaling, on the remaining
pixels. Repeat for the other axis. Use both prediction directions per axis.
Cross-axis training data overlap. The windows need not depict the same
piece of the source. Report the opposing-orientation weight supported
by the partner, without dropping difficult cases.

The inferred smooth lens includes angular terms and a slope correction.
At the exterior fit freeze the shot-noise proxy and linearize with a
signed source grid and optional smooth-lens increments. Use the existing
crop and fitting quadrature in every arm. The truth-assisted reference
for prediction replaces the rays using the simulated smooth lens but
keeps the fitted noise weights. Comparing it directly with the earlier
experiment would also change the optics and windows.

## Keeping source and lens information separate

For design H on the context, precision R and noise N, solve with
K = Hᵀ N⁻¹ H + R. The prior penalizes neighbouring source differences.
The constant source mode and the smooth-lens increments are anchored
by data. No numerical ridge is added. If P stacks both windows, the
prediction operator is A = P K⁻¹ Hᵀ N⁻¹. The full covariance is
C = N_windows + P K⁻¹ Pᵀ. This includes cross terms. It describes
a local Gaussian approximation at a fitted solution. It does not
integrate over separated minima, account for inequality constraints
or correct a misspecified lens family.

Write T for target and D for donor. The prediction adds the donor
residual multiplied by a gain G. The updated covariance is the
covariance of T − G D under C.

- **Fixed** holds the fitted lens at one value and propagates source
  uncertainty only.
- **Joint** uses G = C_TD C_DD⁻¹. The donor can update the lens.
- **Cut** uses the corresponding gain conditional on a fixed lens
  while retaining the full C when propagating errors. This averages
  the source update over the unchanged context lens distribution.
  In the linear Gaussian approximation, integrating over lens values
  gives the same result as the residual covariance formula.

For the disruption check, whiten the donor residual with its full
Cholesky factor, permute within bands of predicted brightness and
transform back. Use the same permutation on the candidate response.
This keeps the baseline prediction and scoring covariance fixed. A
whitened coordinate can mix many pixels. The check tests the direction
of the correction, not a physical remapping or a permutation p-value.

## Finding a location

Scan the stored D-267 grid at both nominal masses, one exposure at a
time. A candidate's finite brightness change on the windows is reduced
by A times its change on the context. Subtract G times the resulting
donor change from the target change. Compare the Gaussian quadratic
loss with and without this conditional template. The covariance is
held fixed for that comparison. Average the changes over the dependent
folds before maximizing. This composite rank has no significance scale.
The peak is reported even if every candidate worsens the fit.

The archive wrapper reconstructs and verifies both images. Only the
single-exposure scoring function is blind to the location. The supplied
lens is used separately after those maps are built. Position errors are
computed by the report after saving the maps. No threshold can be
estimated responsibly from these few design galaxies.

## Reading the development evidence

On the [fixed windows](../generated/P6_arc_context.md), adding a partner
helped mean predictive loss for each control. On the injected image of
the first galaxy the fit hit a lens bound and the loss increased. The
other injected scenes improved. The matched correction beat the disrupted
correction for each scene on average. The nominal uncertainty is still
too small for several regions. None of the primary injected winners
landed inside the old tolerance. A better picture alone does not tell
us where the perturber is.

The [score decomposition](../generated/P6_arc_trace.md) holds the noisy
fit fixed. The measured image is the sum of the smooth simulated mean,
the true change and the simulated noise. Apply the same linear prediction
subtraction to each term, whiten, and dot with each conditional pattern.
The sum less half the squared pattern norm reproduces the archived score.
The smooth-mean contribution includes the effects of regularization,
the fitted lens and the finite source basis. It cannot identify a unique
cause. Earlier work on [source priors](https://arxiv.org/abs/2202.09378)
motivates testing these assumptions separately.

With only the true change and the cost term, the highest score landed
inside the tolerance in every primary case. Removing the noise term
alone never restored a nearby winner. Removing the smooth term alone
did so on the final galaxy. Omitting the bound fit still left the
first galaxy outside tolerance. All these decompositions require
simulation truth and retain dependence on the noisy expansion point.
They cannot be used to decide that an observed image contains a halo.

## Extending the predicted area

The rectangles leave gaps between the axes. The [sector experiment](../generated/P6_arc_ring.md)
uses opposing sectors and scores each pixel of the search annulus once.
The complete envelope of each paired region remains excluded from the
corresponding fit. Because the context changes too, this is a comparison
of procedures. It cannot isolate pixel count as a causal explanation.

The alternative scale calculation takes the earlier [conjugate test](P6_conjugate.md)
degrees of freedom and lets each window have a common unknown scale.
For squared residual norm Q, Gaussian improvement g, dimension n and
degrees of freedom ν, the multivariate Student improvement is

    −(ν+n)/2 log[1 − 2g/(ν+Q)].

The shape matrix stays fixed. Scores are averaged over windows.
A window that fits poorly relative to its size receives less weight for
a small change. This does not model arbitrary spatially correlated errors.

On the sector layout, adding the donor improved average prediction
loss on each exposure. The primary injected locations grew farther
from their known positions on each galaxy compared with the rectangles.
Downweighting suspect windows still did not bring a primary matched
winner into tolerance. One control and its injection shared exactly the
same matched sector location. A high rank alone cannot identify a halo.

## Audit and reproduction

See the [independent checks](../audits/P6_arc_context_review.md) and
[gap decomposition](../generated/P6_arc_attribution.md). To read the
archives from the repository root with the producing Git history,
run these commands. The reports do not regenerate the exposed pixels.
The original run used the local COSMOS data, with no new downloads.

```sh
.venv/bin/python scripts/s3_arc_context.py --report
.venv/bin/python scripts/s3_arc_trace.py --report
.venv/bin/python scripts/s3_arc_ring.py --report
.venv/bin/python scripts/s3_arc_attribution.py --report
```

## Which term favoured the wrong location?

The [attribution table](../generated/P6_arc_attribution.md) compares
the observed strongest nearby and strongest distant templates. In each
galaxy on both layouts the injection contribution favoured the nearby
candidate and the smooth baseline contribution favoured the distant
one. The noise contribution sometimes favoured either side. The baseline
term was larger in magnitude than the noise contribution in each
comparison. This result is conditional on the selected winners and
the fit. It does not establish a population frequency or identify which
part of the smooth reconstruction is responsible.

The [single-exposure correction](../generated/P6_arc_center.md) adapts
the [D-259 penalty check](P6_arc_null.md) to the exterior prediction.
Write B for the linear map from an image to its target residual after
both context and donor subtraction. Let f be the exterior reconstruction
in counts. We estimate a bias Bf and replace By with B(y − f), holding
the template transfer and covariance fixed. The estimated bias depends
only on exterior intensities. A perfect prediction of the unknown smooth
mean would require more information. An image fit can itself absorb the
halo, so adjusting all scores this way can remove useful signal.

The correction lowered the mean squared whitened control error for
every scene. It also increased the strongest control peak in the last
scene. All injected location errors stayed unchanged at the precision
shown. The improved control average is insufficient to recommend
the correction. The covariance was held fixed, so the updated residuals
do not demonstrate recalibration.

```sh
.venv/bin/python scripts/s3_arc_center.py --report
```

## Next experiment

Distinguish a mismatch in the smooth lens from a mismatch in the
reconstructed light. Hold the D-277 windows and shot model fixed.
On the same development cases only, compare fitted and supplied
smooth rays at the same integration resolution, then repeat at the
simulation resolution with proper optical padding. Check whether the
baseline contribution shrinks at the archived nearby and distant
locations, and report the change in conditional halo energy. Separate
these truth-assisted probes from the single-image detector. Before
expanding to fresh sources, require paired blind improvement at
controlled negative alarms on distinct spent calibration and evaluation
galaxies. Retain D-265 exclusions and all seals.
