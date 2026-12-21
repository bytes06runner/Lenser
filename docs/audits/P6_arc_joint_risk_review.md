# D-378 · Conditional noise checks

[Full replay](../generated/P6_arc_joint_risk.md) · [Tests](../../tests/test_arc_joint_risk.py)

Independent recomputation from D-373 and D-377 agreed on nearby
archived winner counts, analytic ranks and the direction of changes
under fresh noise. It used a different seed and Cholesky sampling.
The production calculation uses a symmetric eigendecomposition.
The independent check found positive definite search covariances
and mixed changes in control peaks. It used the same development
archives and did not repeat the underlying fits.

Code review checked exposure pairing, factor choices, center
exclusion, Gaussian contrast probabilities and paired uncertainty.
Review flagged roundoff at singular ties and rare-event uncertainty.
Identical covariance rows now use identical draws. Tests cover
permanent ties, small nonzero contrasts, shared noise, control-only
peaks and exclusion of a winning center. Simulated ranks are checked
against their analytic expectation with a finite-sample allowance
for rare events. Empirical zero uncertainty cannot exclude rare wins.

Input digests are pinned to the validated parent commits. The report
recalculates and checks the complete saved record. Bitwise draw
reproduction may depend on eigensolver and platform. These conditional
draws reuse the original fit. They cannot measure refit uncertainty,
sensitivity on unseen galaxies or the rate of blind false alarms.
