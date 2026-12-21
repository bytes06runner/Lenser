# D-391 · Can using both fits for the score weights stabilize the search?

## Before evaluating the candidate

[D-390](P6_arc_source_outer.md) suggests an interaction with the
incremental lens covariance. [Nightingale et al.](https://arxiv.org/abs/2209.10566)
compare mass models in observational subhalo searches and find
model-sensitive candidates. Here the available fits come from
different exposures under one model. We test sensitivity to
those fits on a reused grid. We cannot import a detection threshold
or an observational comparison from their analysis.

Use D-385’s matched mean image, original prediction O and raw
template T from the starting fit a. For each trial, use the mean of
the original score q(Oa,Ca,Ta) and q(Oa,Cb,Ta) with the complete
other fit covariance. This is an equal average of precision matrices
in the quadratic score because the residual, template and penalty
formula remain fixed. Keep the source and lens blocks together.
No refitting, changing the averaged pixels, information about the
true position, tuning, or choosing which fit starts. It is a ranking
rule without likelihood calibration. Score both orders separately.

Use only measured-image scores as candidate input. For evaluation
verify the decomposition term by term, match D-385 endpoints and
D-384 full rankings, and separately report any control peak increase,
the nearest rank, distance and radius success. Require a strict
increase in unique nearest wins, no nearby radius loss and no
increase in any matched control maximum. Also require no decrease
at the nearest trial in either the signed injected term at fixed fit
or the score difference between separately fitted injected and
control images. Use the inherited tie convention. Keep all trials
and report ties. Count repeated views as dependent.

## Conditional limit check

If equal pooling fails, check whether the nearest trial can win
under any convex combination of the two scores. For each rival
the nearest score minus its rival is affine in the weight. Maximize
the minimum of those margins over the closed unit interval, using
the lower envelope of lines and an independent linear program.
Require positive separation beyond numerical tolerance. Report a
shared defeating rival when available. This uses the true position
only to bound the method. Never use the optimizing weight to score.

Nearby views define the signal and localization screen. Use all
matched controls for the peak check. Verify the nearest-trial
margin bound against both a primal and a dual program. A tolerance
of 1e-7 in score units marks a numerically unresolved optimum.
A common defeating rival must beat the nearest trial strictly at
both endpoints. If the bound rules out any gain, stop tuning the
weight. Test whether allowing a broader set of archived patterns
or predictors could change this limit.

## Reading the [screen](../generated/P6_arc_source_pool.md)

Pooling increased the number of nearby views inside the radius.
These gains came from fit B at 135499/114 and fit A at 38709/210.
The former also had a higher control peak and weaker paired
response. The latter had a weaker direct response. The nearest
trial never won. This fails the development screen.

Every nearby start has at least one rival scoring above the
nearest trial with either weighting. Thus no convex blend of
these complete precision scores at fixed prediction and template
can produce a nearest win there. Stop this candidate. Do not
interpret this bound as applying to a refitted model, averaging
covariance matrices before inversion or a different template family.
