# Review of the fixed-location development comparisons

## Provenance and scope

The numerical jobs regenerated the original simulated development
exposures from the recorded inputs and checked their hashes. The
D-307 selection comes from earlier searches on these data. A second
noise stream does not make a new galaxy. These are screens at fixed
locations, without a blind scan, a measured false alarm rate or a
test of generalization. No new galaxies or sealed evaluation.

## D-317

A mathematical review found that the adjoint calculation was given
a prediction tuple instead of the source covariance in cases with
a partner. The [first record](../../results/p6/s3_arc_fixed_v1.failed_1797741860826402000.json)
is incomplete and excluded. A regression test exercises the production
wrapper with a partner. An independent archive recount confirmed
that the earlier successful entries reproduce exactly, the repeated
score matches the original D-307 high-overlap branch, the signed terms
close, direct and propagated noise sum correctly, and the fixed-source
and refitted contrasts give the reported interaction. Template ordering
was separately checked against the two blocks of `arc_scale.fields`
and the D-307 selection by site plus grid offset.

The D-317 noise scale conditions on the realized operators. It excludes
uncertainty from fitting the lens or selecting the test locations.
Supplying rays and light is valid here only because the diagnostic uses
simulations. Residuals with the supplied lens still include finite
sampling and source representation effects.

## D-318

An independent static review checked the first-order ellipticity,
trace normalization and updates to covariance and template transfer.
Tiny fixtures check the finite-difference blurred response, angular
projection, null space, dense joint scores, predictive loss and
variance, and exclusion of hidden pixels from fitting. The replay
checks the fit, donor selection and original prediction on every disk.
A separate recount from the JSON agreed on the recurring peaks, paired
responses and per-galaxy loss changes. The candidate failed. The gate
rejects a lost paired response, an increased mean loss or an unchanged
recurrent maximum. Bounds alone do not establish optimization quality.

## D-319

The independent algebra review checked dimensions, scalar elimination,
both update signs, exterior conditioning and the unchanged source-only
partner gain. A fixture checks the variance and weights against a
dense inverse, including an extra column redundant with an unpenalized
mode. Another fixture checks single-component changes and reversed
order. The [report](../generated/P6_arc_lens_update.md) checks each
score and template energy against D-318. It checks both decompositions,
both masses and the paired differences, with donor intersections taken
from the original D-307 selections. This validates the measured
projections. It does not certify every covariance entry. The mixed
states used for attribution are accounting devices. There is no
unique causal allocation of interactions to components.

A separate standard-library recount from the D-318 and D-319 archives
matched the endpoint scores and energies and confirmed the signed
signal reversal near the last galaxy's injection under each prior and
stream. Smooth contributions partially offset that loss.
