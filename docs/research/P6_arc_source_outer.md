# D-390 · Which surrounding fit changes the effect of moving the rays?

## Protocol

[D-389](P6_arc_source_interactions.md) suggests looking outside the
source-only solve. [O’Riordan and Vegetti](https://arxiv.org/abs/2310.10714)
investigate lens model complexity as a source of false positives.
Here we can test numerical interactions only. The fitted lens
covariance includes source coupling. Swapping it does not correspond
to changing the physical mass of the main galaxy.

Use the existing [fully crossed design](https://www.itl.nist.gov/div898/handbook/pri/section3/pri3331.htm).
For each setting of the predictor O, raw template T, held
measurement covariance M and incremental lens covariance L,
switch geometry from A to B inside S. Compute extrema before
differencing. Average those differences equally over peak and
exterior precision as in D-388.

Count edges along each outer factor that reverse the sign of the
geometry effect with every other factor held fixed. Keep ties
separate. Test the regional gap for injections and maximum for
controls. Report original winner contrasts separately. If flipping
a factor suffices to reverse a sign in some contexts, that does
not imply it is necessary in every context.

For each outer factor report the RMS size of its edge differences
over all other settings. Also apply this to all unordered trial
contrasts. Use equal weights for edge diagnostics. Verify with
a complete orthogonal binary expansion, reconstruct all cells
and separately recover the inherited nested weighted average.
Report the largest factor for every site and disagreements between
outcomes. No inference treating edges as independent observations.

Consider a local stabilization test only if an input accounts for
reversals on multiple nearby sites. Use both fits symmetrically,
keep inputs image-only and test controls, signal preservation and
localization together. No picking the better fit for a site.

## Reading the [results](../generated/P6_arc_source_outer.md)

The incremental lens covariance L had the largest interaction with
geometry over all location contrasts for each nearby injection and
control. It could reverse the effect on the correct neighborhood at
135499/113 and 38709/210. The measurement term never did so on the
nearby injections. But the largest regional interaction was L at
135499/113, the template at 135499/114 and the exterior predictor
at 38709/210. Sign counts, size and choice of outcome differ.

Test a symmetric weight rule that keeps the covariance components
together. Do not carry a preferred exposure from this analysis
into any score.
