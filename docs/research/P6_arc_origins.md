# Can the reconstruction make a false halo?

[Earlier blind search](P6_arc_prediction.md) · [Numerical review](../audits/P6_arc_origins_review.md)

## Why change the extent of the galaxy?

Light from the same source can appear on several arcs of a lens. The
reconstruction must explain all of them with a common brightness map.
If the map ends too early, a solver can change the inferred deflection
to move more of the light inside the grid. This might make a small
extra deflection look useful even in a scene with no extra mass.
A larger field also gives the model more ways to absorb a real signal.

Several choices could matter here. [O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714)
study angular structure in the deflecting galaxy.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) show how inadequate
source complexity can mimic substructure.
[Ballard et al.](https://arxiv.org/abs/2309.04535) find that the significance
assigned to a candidate in a compound lens changes with the source
regularisation. These results motivate separate tests of the source
and deflection. They do not predict the recovery rate in this experiment.
See the [source](P6_source_light.bib), [joint](P6_joint.bib) and
[regularisation](P6_arc_origins.bib) references.

## D-246. Inspect what the detector rewards

[Components](../generated/P6_arc_origins.md) · [Code](../../scripts/s3_arc_origins.py)

Use the saved maximum from each D-242 joint map and the grid point
nearest the random injection, including the corresponding negative.
At each point let t be the finite halo template, A the local adjustment
matrix, H the prior precision, x the fitted parameters and r the
residual. The template and residual include detector weights. Set

    b = (AᵀA + H)⁻¹ Aᵀt
    q = t − A b
    score × rms² = rᵀq + (Hx)ᵀb − tᵀq/2

Split r into observed noise, injected image difference, sampling
difference, blur boundary correction and remaining clean-image mismatch.
Recompute the same fit with finer integration and then extend the field
before applying the optical blur. These sequential differences telescope.
The grouping depends on the order. The selected template, fitted lens,
weights and direction all depend on the exposure. Selection can favour
large positive noise and mismatch contributions. A small signed median
can also hide large differences in opposite directions.

The remaining mismatch supplies the largest absolute contribution
among the residual terms and penalty gradient at most negative peaks
and at every negative alarm. The template cost is a separate subtraction.
This statement applies to the unconstrained local score only.

## D-247. Cross-check the bounded calculations

[Rectangular QR check](../generated/P6_arc_qr.md) · [Code](../../scripts/s3_arc_qr.py)

Repeat the earlier constrained fits at the original selected coordinates.
Scale the columns of the rectangular augmented design to unit length,
then factor it directly. Apply the inverse transpose of the triangular
factor to the scaled projected gradient. Half the squared norm estimates
the remaining objective gap without explicitly squaring the condition
number. This checks the gap calculation for the reconstructed solutions.
It does not provide an independent optimiser or a nonlinear guarantee.

## D-248. Hold the lens fixed and solve again for light

[Mapping diagnostic](../generated/P6_arc_lens.md) · [Code](../../scripts/s3_arc_lens.py)

The original row evaluates the earlier fitted light with padded,
finely integrated optics. All refits enforce nonnegative brightness
and use the same observed weights, noisy pixels and smoothing penalty
per neighbouring pair. Score the reconstruction against the noiseless
negative and project the weighted mismatch onto the old q at the
original maximum. The latter holds the direction and scale fixed even
when the best halo location would change. Fitting noise can affect
both diagnostics.

- **Fitted** keeps the inferred deflection and source centre.
- **Translated** replaces the deflection with simulator truth while
  retaining the inferred centre. Comparing these rows holds translation fixed.
- **Exact** also uses the simulated centre. The difference includes
  interpolation phase and grid coverage.
- **Projected** approximates the true deflection using an unconstrained
  isothermal angular basis over the search annulus. It keeps the simulated
  centre. This does not optimise image fidelity or allow slope changes.
- **Wide** repeats each refit with a larger field at the same spacing.
  This changes boundary conditions and the effective prior.

Only the original and fitted mapping are available to a blind observer.
The simulator checks use the known brightness to reconstruct counts
separately from fitting. A comparison between original and fitted also
changes how the optics enter the optimisation.

The clearest reduction along the old peak direction comes from replacing
the estimated deflection with the true one while holding the fitted
translation and wide support fixed. Simply expanding a source at the
old fitted deflection produces a much smaller typical change. This
suggests that the joint lens reconstruction deserves attention.

## D-249 and D-250. Give the practical detector a larger source

[Full scan](../generated/P6_arc_wide.md) · [Calibration and positions](../generated/P6_arc_competition.md)

Restart from the analytic estimate. Jointly fit the light and lens with
a larger source grid. The separate weighted reference keeps its old
correction basis. Every method recalibrates its own maximum on the
original negatives. The local response still permits signed adjustments.

The joint search recovered an additional random-area case, with no
change in the total false alarms. The galaxies responsible for those
alarms all changed. The paired hit interval includes no change and the
cutoff is unstable when the negative sample is resampled. Scores outside
the target neighbourhood often fell, even on the negative companions.
We cannot establish a preferential improvement for injected haloes.

## D-251. Check the grid with a known lens and source

[Conditional search](../generated/P6_arc_known.md) · [Code](../../scripts/s3_arc_known.py)

Hold the source and foreground lens at the generating values. Render
the existing finite halo bank on the padded subpixel grid. Given
predicted counts m, the simulation noise variance v is the absolute
predicted count plus the squared sky noise in count units. For each
template, compare the following sum with the corresponding no-halo sum.

    log density up to a common constant = −Σ [log v + (data − m)²/v] / 2

In the separate average-score diagnostic, replace the squared residual
by the true variance plus the squared difference between the true and
predicted means. This gives the expected log ratio for each template,
including the penalty for getting its noise variance wrong. The peak
of this average map need not win on a noisy image. Injected locations
are used for evaluation only. The trial bank already knows the parent
halo mass by design.

The known-host experiment places most area injections correctly. The
calibration cutoff for log ratios is negative. Every negative alarm
therefore needs a separate check of whether the preferred template is
even more likely than the no-halo model. Retain the original cutoff
and show the post-hoc positive floor separately.

## D-252. Reconstruct the source in both branches

[Paired reconstruction](../generated/P6_arc_partial.md) · [Code](../../scripts/s3_arc_partial.py)

Compare known deflection with the inferred deflection at the same
estimated translation. In both branches estimate the source on a wide
grid with nonnegative brightness, using the same exposure and the
no-halo assumption. Freeze this new light map before testing the halo
bank. The source estimate can respond to an injected disturbance before
the halo search begins. These plug-in scores do not marginalise over
reconstruction uncertainty. Changing deflection also changes the
resulting light fit. The comparison tests what is gained by supplying
geometry to that procedure.

The private CPU job renders the earlier scenes from saved identifiers.
Each batch checks all known-host score maps against D-251, including the
extra injection variants before restricting the analysis to random area.
Different floating-point implementations need not give identical pixels
or fitted vectors. The report displays both digest matches and the
numerical discrepancy. Calibration precedes evaluation and is linked
by hash. The estimated branch gets an image and a fixed instrument and
template bank. Truth is used separately for checks and the given branch.

## Rebuild the reports

Run from the repository root in the project environment.

```
.venv/bin/python scripts/s3_arc_origins_report.py
.venv/bin/python scripts/s3_arc_qr.py
.venv/bin/python scripts/s3_arc_lens_report.py
.venv/bin/python scripts/s3_arc_wide_report.py
.venv/bin/python scripts/s3_arc_competition.py
.venv/bin/python scripts/s3_arc_known_report.py
.venv/bin/python scripts/s3_arc_partial_report.py
```

## What survived reconstruction?

The largest loss appears when we stop supplying the true light, even
with the true deflection. This comparison changes the brightness
representation, translation, smoothing and use of the noisy exposure.
The experiment cannot assign the loss to any one of those choices.
The estimated version produced no correctly located area alarms.
The [calibration check](../generated/P6_arc_calibration.md) shows
why the smaller difference between supplying and fitting the lens
needs caution. Few paired outcomes differed. The exact paired test
does not establish a gain. The negative tail is unstable.

To reproduce the additional check, run
`.venv/bin/python scripts/s3_arc_calibration.py`.

## D-254. Test whether a fairer comparison preserves the signal

For each candidate let A map brightness node values x to detector
counts in peak units, with deflection and blur included. Let W contain
the fixed observed noise weights and D the scaled neighbouring
differences. The new reference minimises

    J(A,x) = (||W(Ax − y)||² + ||Dx||²) / 2, subject to x ≥ 0.

Let x₀ be the minimiser for the smooth lens A₀. The frozen score is
J(A₀,x₀) − J(A,x₀). For the refitted score, replace the last loss
with its minimum over the same feasible brightness grid. The old x₀
remains feasible, so refitting can only increase the score in exact
arithmetic. That also holds on no-halo images. Each arm therefore
needs its own calibration. This comparison keeps the main lens fixed
and could still lose signal through the earlier lens fit. See the
[reference](../../src/lenser/arc_profile.py) and
[tests](../../tests/test_arc_profile.py). The reference has been
tested on numerical fixtures only.

## D-255. Separate the reconstruction question from the discovery claim

The same fitted light distribution has to explain every distorted
image of the source. [Vegetti and Koopmans](https://arxiv.org/abs/0805.0201)
already treated source and mass reconstruction together. Our controlled
test varies the light fit with each trial deflection while keeping the
inferred main lens fixed. It cannot isolate information that was already
lost in fitting the foreground lens. [Adam](https://arxiv.org/abs/2608.18224)
studies such losses in a local calculation for an unresolved population.
Transferring that population sensitivity to individual halos would
require a separate argument.

[Amvrosiadis et al.](https://arxiv.org/abs/2605.21212) report two possible
perturber locations connected to the same source region. Check where the
strongest alternative sits even when the true location improves. A peak
on another arc may reflect this ambiguity. The paired margin test cannot
by itself identify its cause. [Stacey et al.](https://arxiv.org/abs/2508.02776)
illustrate the risk of mistaking angular structure in the main lens for
a halo. Retain the negative controls. [Wu et al.](https://arxiv.org/abs/2603.09162)
test radio reconstruction with whole lens discovery as an endpoint.
The transferable idea is to assess the downstream decision. Discovery
of a lens system and localization of a perturbation within it require
different labels and controls. See the [additional bibliography](P6_arc_profile.bib).

### What the pilot measured

[Matched pair](../generated/P6_arc_probe.md) · [Numerical replay](../../scripts/s3_arc_probe_report.py)

The fitted source reduced the disadvantage of the best nearby template,
but the strongest competitor moved farther away. No trial beat the
no-halo loss. The winning location repeated in the companion negative
for both methods. The foreground fit uses the original initial solution,
as in D-252. The additional null solve is a convergence diagnostic.
The standard noise draws are different across the exposures. This pair
cannot isolate the effect of adding a halo, and it is too small to
estimate sensitivity. The conditional gap check accounts for uncertainty
in the alternative losses. It does not check systematic errors in the
shared forward model.

## D-257. Are the competing peaks persistent?

[Paired spatial contrast](../generated/P6_arc_repeat_peak.md)

On the earlier estimated maps many wrong positions win on both
exposures. Subtracting the same galaxy's no-halo score map before
selecting the peak makes the injected location easier to find in this
archive. Subtracting an unrelated galaxy's map does much less. With
known light and deflection, subtraction hurts. This is consistent with
a spatial bias tied to the scene or fit, but does not distinguish lens
mismatch from source mismatch or variation in template sensitivity.
A true companion without the halo is unavailable at inference.

## D-258. Can surrounding positions stand in for the negative?

[Single-image comparison](../generated/P6_arc_local_contrast.md)

The local contrast did not yield any located alarms. The veto on
unsupported winners changes the realized calibration rate. Rounding
at the edges of the annulus changes the false-alarm count. Neither
check rescues the method. This simple spatial background estimate
does not warrant testing on unexamined galaxies.

### Next controlled comparison

Re-render a spent pair using common standard-normal draws for both
shot and sky terms, preserving each scene's own shot-noise scale.
Keep the independent-noise comparison. Use the simulation to check
whether a negative reconstructed from fitted light can predict the
location of a nuisance peak. At inference, such a prediction must
depend only on the observed exposure and instrument information.
Before scaling up, independently verify the fitted alternative losses
on the winning and nearby templates, and compare the initial and
continued foreground fits without changing any earlier archive.
