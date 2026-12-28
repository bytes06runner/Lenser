# D-461 · Change the fitting loss without changing the lens

After [D-460](../generated/P6_counterimage.md) the most flexible arm
improved mean set error while missing close matches. Every fit touched
a limit. Test one change on the **same** public catalogue as an exploratory
follow-up. No independent confirmation, no new galaxy qualification and
no holdout. No parameter sweep.

[Oguri, appendix A](https://arxiv.org/pdf/1005.3103#page=7) approximates
image-plane error with the magnification tensor. We use the equivalent
local constrained least-squares formulation with equal errors per
coordinate. For back-projected positions βᵢ and local Jacobians Aᵢ find
the smallest total squared image displacement subject to
`βᵢ + Aᵢ δᵢ = β₀ + A₀ δ₀`. Eliminate the unknown common source by
differencing. Compute the minimum-norm joint solution with a least-squares
solve and reject rank loss. This keeps the shared anchor covariance and
avoids dividing by a single nearly singular Jacobian. Large displacements
can invalidate linearization. Evaluate by solving the full lens equation
on held positions as before.

Change only the fit objective. Preserve initialization, parameter limits,
control arms, stopping budget, masks, grouping, catalogue cuts and scoring
of [D-460](P6_counterimage.md). Compare oval plus shear with the archived
oval plus shear model. Keep all original gates including the reduction
threshold and close-match requirement. Report matched fraction and extra
predictions relative to the round baseline too. No selection among arms
or transfer of parameters to the halo detector. If this fails, stop this
catalogue branch before adding flexibility or changing limits.
