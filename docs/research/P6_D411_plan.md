# D-411 build sheet · Does the halo template match the fitted galaxy's response?

Planning only. No new measurements. [D-407](P6_arc_exterior_repeat.md)
found an unstable fitted filter. [D-408](P6_arc_refit_blend.md) ruled out
matched map averages. [D-409](P6_arc_refit_radius.md) and
[D-410](P6_arc_refit_angles.md) found weak positional specificity.
Return to the [physical response branch](P6_D404_plan.md).

## A mismatch we can actually measure

[Warren and Dye](https://arxiv.org/abs/astro-ph/0302587) motivate
separating the linear light problem at fixed lens from the lens search.
[Regularization studies](https://arxiv.org/abs/2202.09378) explain why
source and lens structure are hard to distinguish. A positivity
constraint can change which source coefficients respond to light.
The [active-set conditions](https://neos-guide.org/guide/algorithms/qp/)
give a finite check, even when the set of dark source pixels changes.

In [reconstruct](../../scripts/s3_arc_exterior_warning.py), the hidden
mean uses a [positive cubic fit](../../src/lenser/arc_spline.py).
The transferred template uses a [signed operator with lens
increments](../../src/lenser/arc_block.py). This difference alone
does not establish a flaw. The signed Gaussian operator may be useful
for uncertainty. Test the template separately and leave the covariance
fixed for the primary comparison.

## Finite response identity

Start from the existing cubic endpoint. Freeze geometry, forward
blur and sampling, masks, exterior peak, variance, grid, gradient
penalty and unperturbed finite bank. Write E and H for the exterior
and hidden rows of the blurred cubic design **multiplied by the
frozen exterior peak**. The normalized source s is the returned
coefficient vector divided by that same peak. W is diagonal inverse
variance on the exterior, y is exterior counts and G is the gradient
matrix. Retain the original native fitted variance before slicing.
The returned variance field contains hidden pixels only. The native
hat design already includes peak scaling. Verify GᵀG against the signed prior and Hs against the archived
mean before interpreting differences.

    minimize  (‖W^(1/2)(Es − y)‖² + ‖Gs‖²) / 2   subject to s ≥ 0
    K = EᵀWE + GᵀG                 b = EᵀWy
    λ = Ks − b ≥ 0                λᵢ sᵢ = 0

Check positive definiteness. The constant null direction of the
connected gradient graph must be constrained by the visible light.
Solve linear systems and check residuals. Never form an explicit inverse.
For an exterior count perturbation δ the exact finite difference obeys

    Δµ = H Δs = H K⁻¹ Eᵀ W δ + H K⁻¹ Δλ.

The first term is the signed source-only transfer from
[arc_context.predict](../../src/lenser/arc_context.py). The second
measures the effect of positivity at fixed geometry, including both
persistent active faces and changes of active set. The coefficient
response obeys ΔsᵀKΔs ≤ ΔsᵀEᵀWδ by complementarity. This does not
guarantee attenuation or even the same sign in each hidden pixel.

For a feasible approximate solution use the projected residual g
after removing only valid active multipliers, as in
[bounded_profile.solve](../../src/lenser/bounded_profile.py).
In detail, subtract max((Ks − b)ᵢ, 0) only at exactly zero
coefficients to form g. For two computed solutions use these removed
multipliers in place of λ and include H K⁻¹ Δg in the finite identity.
That identity alone is algebraic. Independently check the optimizing
conditions, the signed solve, and the remaining error. With
gap = gᵀK⁻¹g / 2, the coefficient error in the K norm is at most
√(2 gap) from the variational inequality. For a fixed hidden
linear contrast ℓ, bound its error in a difference by

    √((Hᵀℓ)ᵀ K⁻¹(Hᵀℓ)) · (√(2 gap_before) + √(2 gap_after)).

Use the final residual after refinement. Divide by the actual step
interval for a slope. A relative objective tolerance alone may be
inadequate for tiny differences. This bound does not certify a
renormalized score or a winning trial without propagating that
normalization separately. Treat any directional difference no larger
than its summed optimization error as unresolved. Cross-check marginal
gaps with qr_gap on computationally feasible matrices. These checks
exclude step truncation and do not certify floating point roundoff.
An independent static review checked the sign, units, fixed design
and gap argument. No numerical validation of this step has run.

## Run order before any larger calculation

- Freeze a cost pilot using parent order only. Reproduce a D-407
  development fit, its masked counts, positive source, filters and
  unmodified scores. Poison hidden counts. Verify the signed transfer
  by differencing unconstrained solutions. Record time, memory,
  conditioning, gaps, active-set counts and changes. No optimization
  of parameters on the successful regional case.
- Before a full run lock perturbations, numerical tolerances, failure
  rules and compute estimate. Use opposite perturbations and step
  halving along every frozen trial direction. Compare secants with
  the full forward step. Active-set changes can produce unequal
  one-sided slopes. Do not discard hard cases. Verify that the
  perturbation enters only the exterior counts.
- At unit forward step subtract Δµ from the raw hidden bank.
  Isolate the source effect by comparing signed and constrained
  source-only templates. Compare signed source-only with the original
  joint template separately. Do not silently add a signed lens
  correction to a nonlinear source response. A later joint refit
  must be checked separately.
- Keep the search blind to injection labels. Report every site, both
  exposure orders, control maxima, signal transfer, nearest margins,
  angular error, and the clean-target decomposition. An unresolved
  numerical difference is inconclusive. Stop if the apparent gain
  disappears under a solver check, depends on one galaxy or amplifies
  controls. If the response passes, check held noise next. Require
  separate calibration and independent development galaxies before
  considering promotion. Leave the holdout sealed.
