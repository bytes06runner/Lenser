# Physical scale, spacing and reconstruction checks

## Scope

P6 development. No new sealed evaluation. The [earlier galaxy
cohorts](../generated/P6_arc_choice.md) were already examined. All
halo injections are simulated. A source stamp from COSMOS supplies
the background light. Source IDs are clustered by galaxy in the
comparisons. Earlier classification work used the same catalogue.

## D-267

An independent review derived the fixed-concentration scaling and
the profiled score. The smaller field changes shape. The guarded
statistic is unchanged by a positive scalar multiplication. The
old grid occurs as an exact prefix. The new code uses the original
fit, checking the continued fit separately. The worker regenerated
the exposures and required the original image and fit hashes and
the original template moments to match before writing each batch.

A separate calculation without project imports read the raw
archives and rebuilt the grid, original scores, winning scores and
locations, calibration order statistics, paired bootstrap and
primary guard. The original scores agreed exactly. The independent
counts and primary interval matched the [main report](../generated/P6_arc_scale.md).
The primary improvement criterion failed. There is no justification
for advancing this search to unseen galaxies.

The saved maps contain the new scores. The new intermediate ray
fields and fitted parameter vectors are not part of that archive.
Checking the producer's underlying pixel and fit comparisons requires
re-rendering. The empirical false alarm guard is a development rule.
It does not bound the true error rate. The sparse hits do not
establish equivalence between detectors.

## D-269

An independent numerical replay checked all archived galaxy identities,
exposure and parent hashes, ordering against D-267, the nested bounds
on retained cost, the component sums, the nearest and winning guarded
scores, and the paired median intervals. All reported values matched.
The rectangular least-squares fixture tests the penalized inner product
separately. The archive contains summaries, so a fully independent
pixel-level audit would need to regenerate the designs and signals.
Neither a cosine nor a retained cost is a detection probability.

## D-271 and D-272

A reviewer reconstructed the location-label probabilities from
D-262 and integrated clipped polar cells by radial quadrature and
exact angular intersections. That integration differs from the main
code, which integrates exact radial intervals over angle. Independent
refinement preserved the winners. The empirical calibration ranks,
all event counts and paired primary interval agreed. The
[decision comparison](../generated/P6_arc_disk.md) failed the
required improvement on small injections. The [post-hoc comparison](../generated/P6_arc_disk_audit.md)
uses the same galaxies and correlated predictions. It does not warrant
selecting an alternate rule because of a low unadjusted tail.
The apparent false alarm reduction includes no change within the
resampled range. Uniform area within a label remains an assumption.

## D-268 and D-270

The Mac pilot stopped at an image mismatch with the Linux archive.
The local test on the Mac render could exercise the solver only.
It supplied none of the [archived numerical table](../generated/P6_arc_dual.md).
The private CPU run matched the original images and starting fits
on the original worker platform. The output's producing script hash
matched the pinned commit. The report reconstructs the index of
the profiled winner and best nearby template from the earlier run,
checks both sets of loss bounds, and verifies direct ray sampling.

The intervals overlap within numerical tolerance for the selected
fits. The alternative giving the largest improvement in the earlier
pilot remains preferred over the best nearby candidate in both
images. This checks the objective on a previously inspected pair.
It does not validate the full grid, physical model or survey reliability.

Independent archive replay also checked the positions, interval
overlap, the signs of the alternative loss changes and the separation
of the winning and nearby candidates on both images. An independent
calculation reproduced each D-272 row, including the geometric
tails and paired false alarm changes. The same small injection
survived the primary decision change.
