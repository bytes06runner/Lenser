# D-379 · Do the existing measurements separate adjacent trials?

## Protocol before computation

[D-378](P6_arc_joint_risk.md) showed an important distinction between
neighborhood and exact localization. [Erler et al.](https://arxiv.org/abs/1809.06446)
study matched filters with contaminating signals. [Alsing and
Wandelt](https://arxiv.org/abs/1903.01473) emphasize how compression
and nuisance handling affect retained information. [O’Riordan et
al.](https://arxiv.org/abs/2211.15679) evaluate position-dependent
subhalo sensitivity. None supplies a benchmark on our frozen views.

Remove the center channel before all linear algebra. For archived
grid projections y = B + S + N let G be the template Gram matrix,
V the positive definite direct-noise covariance and g_k column k of
G. Under trial k the modeled perturbation shifts the mean by g_k.
For common V and a zero smooth residual the log density ratio
against zero is

    g_kᵀ V⁻¹ y − g_kᵀ V⁻¹ g_k / 2.

Use Cholesky solves. Report conditioning and numerical rank. Stop on
rank loss. If V = G this reduces to the current score. This model
uses simulator variance even in the fitted bank and ignores B.
SGP additionally uses the simulated source, rays and profile. A
separate noisy fit or trial-dependent covariance changes the problem.

For nearest trial j versus k assume either trial exactly generates
the template response. Compute the ideal binary mean separation
d = ||V^(-1/2) (g_j−g_k)||. Current separation is the difference
of means along e_j−e_k divided by its noise standard deviation.
Check the Cauchy bound and report the hardest ideal rival with both
separations and equal-prior binary accuracy Φ(d/2). This is conditional
on the chosen pair, compression, fixed covariance and zero bias.
Keep actual off-grid injection results separate.

Replay all D-378 controls and injections in both banks. Compare the
original rule with the likelihood score using common D-378 noise
draws. Cross B on and off. Report observed full-error results,
noise-free rankings, analytic expected ranks, unique nearest and
radius chances and paired differences with simulation errors. Track
control maximum scores separately. Include hypothetical averages of
1, 4 and 16 independent direct draws through the *same* fit, holding
B and S fixed. Divide noise by sqrt(n). Omit the common factor n
from log scores for consistent units. These are sensitivity probes,
not real repeated measurements. Verify single-draw baselines against
D-378 and check covariance propagation, paired outcomes and ranks.

Report every nearby view and retain all others. If ideal binary
separation is small and weights recover little of the nearest gap,
prioritize additional independent information. Mixed changes with
B on and off argue against changing the scoring rule alone. Preserve
controls and no deployment claims. Do not tune the grid or access v3.

## Reading the [result](../generated/P6_arc_grid_information.md)

The least distinguishable pairs remain close under likelihood
weighting. Ideal pair accuracy assumes the correct template is one
of the pair. The actual injected center lies off-grid. Reweighting
does not rescue observed nearest wins or change nearby radius counts.
Noisy control maxima often rise, with different scales between rules.

Direct averaging can help in the residual-free setting while a
persistent smooth component can keep favoring a distant location.
Avoid interpreting this conditional exercise as an observing time
recommendation. Trace the lost separation back through projection
and the exterior subtraction before collecting more exposures.
