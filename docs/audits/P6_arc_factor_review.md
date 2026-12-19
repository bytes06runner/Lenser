# Review of the same-detector error comparisons

## D-282 and D-283

A separate reviewer recomputed the factorial comparison from the
archived fold arrays. The nearby counts, signed margins and reranked
interaction agreed. The producer reproduces the original per-candidate
maps, both observed winners and the earlier four position errors.
The numerical fixture makes the fixed-candidate interaction vanish
while the separate maxima switch. The noiseless replay verifies its
scores by direct prediction before any term is removed.

The same fit is used within D-282. In D-283 the input mean changes the
fit, shot proxy and candidate templates. The comparison at the noisy
observed candidates is conditional on that selection. Adding measured
noise to a frozen noiseless fit is a hybrid diagnostic. Only the original
both-errors search used the observed noisy image throughout.

## D-284

An independent code review checked ray conventions, fitted translation,
penalty scaling and whitening. The direct projection fixture compares
the sparse integration matrix against subpixel averaging and Gaussian
filtering. The covariance fixture conditions a small Gaussian model
independently by a dense solve. The original cut must agree with the
archived D-280 signed terms and energy. Padded simulator light must
agree with the stored scene's regenerated mean. These are checks within
the simulation family and shared rendering library.

## D-285 and D-286

The lens review verified that both fit and propagated derivatives drop
the same slope freedom. The choice between starts uses the exterior
objective. These are comparisons of complete procedures, since weights
and templates also change with lens parameters. The test fixture replaces
covered intensities and checks that the restricted and restarted fits
do not change. The source comparison keeps the original fit fixed.
Tests check the two endpoints of the prior, its constant mode and
positive-semidefinite ordering. All reference scores and fit digests
must reproduce before alternative scores are saved.

## Scope

These are post hoc, repeatedly examined development simulations.
Directions share data. No significance test, independent alarm rate,
external validation or detection claim follows. The holdout remains
closed. No earlier measurements or configurations were replaced.

## D-287

The original restricted maps and lens fits match D-285. A separate
calculation reshaped raw scores by mass, averaged over the prediction
directions and then maximized over masses at each grid point. The
distances and signed gaps agree with every row of the crossed report.
The fixed-detector and adaptive reports reproduced byte for byte.

The initial attempt stopped on an asymmetric projected covariance
for COSMOS 38709. No record was saved for that pair. Commit
`5127a00` uses a diagonal change of units on symmetry failure. For
precision K, design right-hand side b and diagonal scaling D, solve
(D K D) w = D b and return D w. This leaves the equations unchanged.
Residuals and symmetry are checked in the original units before
averaging the covariance with its transpose. The positive definiteness
check remains. A test deliberately perturbs the initial solve and
checks the corrected transfer, mean and covariance against analytic
values. The other completed records remain at producer `f929c5c`.

The archive does not log which solver branch ran. A local diagnostic
replay of the affected scene observed the unit-diagonal solve and
reproduced the full stored record to the existing comparison tolerance.
An independent reviewer checked the algebra and recomputed the margin
and position from the stored scores, including the retried case.
This is an independent arithmetic check within the same simulation.
