# What makes a small halo lose to a distant peak?

[Earlier search](P6_arc_context.md) · [Noise comparison](../generated/P6_arc_factor.md) · [Refit](../generated/P6_arc_clean.md) · [Geometry and optics](../generated/P6_arc_isolate.md)

## Why split the errors?

The same source feature can be repeated along several arcs. An incorrect
deflection, an oversmoothed source or a poor approximation to a detector
pixel can all leave coherent residuals. [O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714)
show how angular structure in a main lens can generate false positives.
[Minor](https://arxiv.org/abs/2408.11090) finds pixel integration matters
in an individual lens. [Vernardos and Koopmans](https://arxiv.org/abs/2202.09378)
study how the source and potential priors affect reconstruction.
These studies motivate separate controls. The outcomes below apply
only to the previously examined simulations.

## D-282 and D-283

Use the same D-277 matched conditional prediction with lens feedback
blocked. For every candidate, the conditional contrast is linear in the
observed light at a fixed expansion point, apart from the template
penalty. Keep the injected mean change and the cost in all cases.
Add the measured noise contribution, the residual of the smooth image,
or both. Keep dependent directions together. Neither the halo-free
companion nor a different noise realization is substituted.

The nearby versus distant score gap deteriorated more with the smooth
residual than with noise alone on each galaxy. At fixed locations the
factorial interaction is zero by construction. With fresh winners in
each column it changes sign across galaxies. This is a property of
maximization. It does not demonstrate physical coupling.

Next, fit the same algorithm on the injected mean without the random
draws. The reconstruction alone still pulled every winner outside the
original tolerance. Adding noise before fitting also changed the smooth
residual contribution in the unfavourable direction on the observed
candidate pair in each case. These candidates were selected using the
noisy winners. This fit dependence includes changes in weights, lens,
source and templates. A single draw does not estimate an average effect.

## D-284

Use the same exterior fits, masks, shot model and source translation.
Reproduce the original simulated smooth counts with the supplied
deflections and light on a padded detector grid. The original cut
propagates lens uncertainty. For the geometry comparisons freeze the
rays and solve for source light, pairing inferred and supplied lenses
at each sampling level. Compare the residuals in the original whitening
and along the same observed candidate contrast. This prevents a
change in assumed variance from looking like a change in the signal.

Changing from inferred to supplied deflections reduced smooth mismatch
for every galaxy at each integration setting. Increasing the pixel
sampling with inferred geometry moved the mismatch in both directions.
Padding the simulated blur had little additional effect. These checks
test agreement with our own forward model. They cannot rule out a
different blur or detector response in astronomical observations.

Even with supplied geometry and padded integration, some mismatch
remained. A weaker source penalty reduced this mismatch in every case,
but the smooth term still favoured the distant peak. Conditional energy
changed differently depending on whether covariance was frozen or
re-estimated. The residual mixes light representation, regularization,
coverage and prediction error. The test cannot attribute it to a single
component. Nor does the effect of supplying the true deflection establish
an error in the gravitational equations.

## D-285

The [lens fit experiment](../generated/P6_arc_slope.md) removes one
radial degree of freedom in the smooth fit and its propagated uncertainty.
This tests a prior that matches the simulator's isothermal family. No
individual lens parameters are given. The original shear and angular
terms remain free. The secondary restart releases the restriction and
keeps the result only if it improves the exterior training objective.
Neither procedure sees a known location, companion exposure or target
brightness in selecting the lens.

## Replay using saved outputs

The reports read the existing development records and producing Git
trees. The fixed-detector comparison uses no regenerated pixels. The
later experiments regenerated only existing exposures, verifying both
input digests. The new results have distinct paths. Keep the holdout
sealed.

```sh
.venv/bin/python scripts/s3_arc_factor.py
.venv/bin/python scripts/s3_arc_clean.py --report
.venv/bin/python scripts/s3_arc_isolate.py --report
.venv/bin/python scripts/s3_arc_slope.py --report
```

The restricted fit reduced prediction loss on each injected exposure,
but its top location was unchanged or farther away. The free restart
also failed to locate the injections. A more accurate reconstruction
of the average pixel can coexist with a worse estimate of the halo
position. The lens arms update the count variance proxy, covariance
and templates alongside the lens fit.

## D-286 and D-287

The [adaptive comparison](../generated/P6_arc_adapt.md) changes the
light penalty in the linear prediction step. For each neighbouring
pair of source nodes let f be the brighter estimated value as a
fraction of the context-only peak in the source grid. Interpolate
linearly in allowed difference variance from the original value at
zero to the previously tested relaxed value at the peak. A graph
Laplacian with reciprocal edge variances implements this penalty.
Constant light is still unpenalized. Templates start from the same
exterior fit. Their conditional response changes with the prior.

Adaptive smoothing improved predictive loss on every exposure
relative to the original in this small study. The most favourable
position change still missed the original tolerance. Uniform relaxation
shares the maximum local flexibility but does not match overall prior
strength. The comparison cannot establish a unique brightness effect.

The [crossed comparison](../generated/P6_arc_crossed.md) applies the
same priors after the restricted fit. Both sets of reference maps
must agree with the previous trials. This is a post hoc check for
complementary effects, with no weighting or selection by the answers.

```sh
.venv/bin/python scripts/s3_arc_adapt.py --report
.venv/bin/python scripts/s3_arc_crossed.py --report
```

The combination reduced prediction loss on every exposure relative
to the original free fit. Each nearby-minus-distant gap moved towards
zero but stayed negative. The location moved closer on the middle
galaxy and farther away on the others. Scores depend on the fitted
covariance, so neither a smaller gap nor a lower control peak gives a
calibrated gain. Keep the original search as the reference. Archive
the alternative fits for diagnosis only.

## What to test next

Before changing the estimator again, run the D-267 physical search
grid with supplied source light and smooth deflections on the same
development images. Score the full forward predictions on the actual
exposure and in expectation under its simulated noise model. Keep
all positions in the search. Knowing the source and lens is an
unrealistic diagnostic advantage. Report it separately from blind
performance. If the correct neighbourhood still loses in expectation,
inspect the template profile and grid. If it wins in expectation but
loses in the exposure, measure sensitivity to noise. If it wins in
both, test whether averaging plausible smooth lens solutions using
the other arcs can recover the advantage without simulator information.

Do not expand to new galaxies until a paired recovery gain survives a
controlled false-alarm comparison on separate development data. Keep
the D-265 exclusions. The sealed set remains outside this work.
