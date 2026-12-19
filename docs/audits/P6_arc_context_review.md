# Review of the inferred-lens counterimage tests

## Design before execution

Independent reviews highlighted lens feedback, conditioning on covered
pixels and the limitations of a brightness scramble. Fixed masks use
only the detector. The primary cut gain updates the source conditional
on the lens. A distinct joint gain can update both. A disruption
operates on the whitened donor correction and candidate response.
It preserves the predicted brightness and the assigned covariance.
It is a stress test of signal direction. Matching brightness bands of
whitened coordinates does not give a physical source permutation.

## Mathematical checks

The [tests](../../tests/test_arc_context.py) compare a dense refit
with the context prediction followed by conditioning. Symmetric
cubature checks the first and second moments of the cut model.
When the shared source covariance vanishes, the donor cannot update
the cut prediction even if the lens still links both sides. Other
fixtures check zero fields, the identity permutation, withheld data,
optical footprints and the Student score against an independent
multivariate density. The Student calculation uses the Gaussian
covariance as a shape matrix. Its marginal covariance is different.

Review of D-277 identified incomplete parent checks and missing
numerical failure records. The reader now checks the historical
imported script, cohort order and parent hashes. The runner records
failed folds. D-279 reports identify incomplete exposures separately.
Neither experiment substituted another scene or relaxed any mask.

D-278 initially checked only the context and matched Gaussian scores.
D-280 extends the check to the disrupted score and the sector layout.
Each replay uses the original exposure hashes and foreground fit digests.
An independent quadratic fixture checks the signal decomposition. Gap
contributions are calculated at fixed winning positions. Distances
after removing terms require a fresh maximization. Keeping those
operations separate avoids assigning the wrong cause to a change of
winner.

## Limits

The conditional distribution is local and linearized. Lens increments
are unrestricted even at a nonlinear fit boundary. Grid interpolation,
active light constraints, exposure-dependent weights, uncertainty in
the expansion point and distinct local minima can affect the result.
Exclusion sensitivity is descriptive. The paired images have different
noise draws. A control cannot be subtracted in deployment. No new
galaxies, independent alarm calibration or sealed evaluation were used.

The archived deployment-style exposure maps and their replays are
separate from the truth-assisted analysis. A direct grid expansion of
the saved masks verified disjoint pre-blur footprints in each fold,
and the union of scored sector pixels equals the configured annulus.
The score trace replays the injections, not the companion control
maps. D-281 separately checks original matched scores and foreground
fit digests for both exposures and recomputes the correction by
applying the predictor directly to data minus fitted light.
