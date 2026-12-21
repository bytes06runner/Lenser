# D-395 · Are the new nearest wins stable under exposure exchange?

[D-394](P6_arc_source_alignment.md) found new observed wins in part
of the crossing. This is an exploratory follow-up on those same
images. The question and comparisons were chosen after seeing them.
An independent check was requested in parallel.

[Zackay and Ofek](https://arxiv.org/abs/1512.06872) consider
filtering and combining individual images. Each Lenser map here
already uses the same mean image, with parameters from different
fits. Adding the maps as if they gave independent evidence would
count the data twice. Use equal weights for invariance under
relabeling. No claim of optimal noise weighting follows.

## Design

Pair each map with its exact A/B complement across all fields.
Group each pair once by placing the A predictor first. Require
complete coverage, exact trial identity, D-394 reproduction and
unchanged symmetric scores after relabeling. Use the measured unit
score and template cost as inputs. Supply the known location and
paired control only at evaluation.

For each trial let f(q,E) be the nonnegative profiled score.
Use the fixed unit average as reference and compare

- Separate strengths, the average of f across fits.
- Common strength, f at the averaged q and E.

The common maximum cannot exceed the average of the separate
maxima. Both dominate the unit average and the null. Neither
operation changes the data, templates or reconstruction. A fixed
positive multiplier per trial shared between the fits changes
neither profiled score when applied to the underlying templates.

For each site count unique nearest wins before exchange, wins in
both orders, and wins after each symmetric operation. Require a
strictly positive score above the maximum of the matched no-halo
grid for a separated win. Report the nearby winning configurations
and any one-factor flips that preserve their ordering. Inspect
control separation for each rule on its own scale. A matched
control is a diagnostic, never a threshold for deployment. Show
the original matched fits separately from the hybrid combinations.

If success requires an arbitrary ordering or fails against controls,
stop promoting the fitted-strength branch. Investigate changing the
reconstructed light that produces the template. Keep the holdout sealed.

## Reading the [paired results](../generated/P6_arc_source_exchange.md)

At 38709/210 the individual wins use predictor and source geometry
from A with incremental lens covariance from B. Exchanging every
label removes each win. Averaging fitted scores gives no nearest
wins. With one shared strength a subset of hybrid pairs wins and
a smaller subset clears the matched control. The internally
consistent fits never win. Neither symmetric operation gives
nearest wins at the other nearby sites.

The identity of the favorable fit was learned on one mean image.
Do not select it for inference. The conditional swaps are mathematical
diagnostics. Before attributing the remaining common-strength wins
to the halo, remove only the direct injection term with the fits and
weights frozen and check whether any of those wins persist.
