# D-379 · Information and ranking checks

[Tables](../generated/P6_arc_grid_information.md) · [Tests](../../tests/test_arc_grid_information.py)

An independent direct-solve calculation agreed on the nearby hardest
rivals, binary accuracies, observed nearest and radius counts, and
control peak increases. It also checked full covariance rank, the
Cauchy bound and the trend in expected ranks with direct averaging.
These checks use the same archived simulator moments.

Review verified the likelihood, penalty, averaging law and paired
noise. The prior archive validator still checks complete parent
records. The new search strips the packed center row before unpacking
either scoring matrix. Guards reject invalid contrasts and rank loss.
Unit tests include the identity case, a Gaussian density calculation,
the center exclusion and an ill-conditioned fixture.

An initial producer stopped before writing. Directly multiplying
the dense covariance on both sides by the solved weights lost
precision. Checking via the Cholesky factor at the same tolerance
avoids that cancellation. The independent direct solution and the
identity checks provide additional guards. All baseline comparisons
replay D-378. The complete report recomputes the saved record.
No injection position enters scoring. Truth-dependent noise and
supplied inputs preclude deployment claims.
