> Research note (agent-assisted, 2026-11-16), copied into the repo from the session scratchpad on 2026-11-17 (audit P4-prep). References are NOT yet citable: they must enter through `scripts/lit_search.py` and `make verify-bib-online` first (rule 5). Toy numbers in it come from scratch scripts that are not in the repo and are not results.

# Unknown line of sight (LOS) in the prior-aware limit: literature and a better C_LOS estimator

Nothing in the repo changed. All IDs were resolved today (arXiv API, Crossref). Toy numbers come from the scratch scripts `toy*.py` here; they are not results and must not reach the paper.

## 0. What the committed run shows (`p4_design_los_v1.json`)
- **The rule mixes scatter with bias.** The D-056 metric is median |S(64)-S(32)|/S(64) = 4.5-7.5%. The *signed* median is only 1.7-4.3%, and 26-41% of images go *up*. So about half of the "non-convergence" is per-image Monte Carlo scatter, not bias.
- **The plug-in is biased upwards at every M.** f(C) = s^T(K+C)^-1 s is convex in C and E[C_hat] = C, so E f(C_hat) >= f(C) (Jensen).
- **Small nested steps do not bound that bias.** In a toy with 600 weak modes, the plug-in moves only 2-3% per doubling of M, yet it is still 19% too high at M=128.

## 1. Literature (Q1)
- **The tidal part is standard in macro-models.**
  - McCully+ 2014 (arXiv:1401.0197) approximate weak perturbers this way: "Shear and convergence can be used to approximate".
  - McCully+ 2016 (arXiv:1601.05417): external shear needs kappa_ext corrections and misses nonlinear foreground effects.
  - Birrer+ 2017 (arXiv:1610.01599) separate LOS shear from the main deflector.
  - Fleury, Larena & Uzan 2021 (arXiv:2104.08883) give a minimal model whose LOS shear is not degenerate with lens ellipticity.
  - Hogg+ 2023 (arXiv:2210.07210) and 2025 (arXiv:2501.16292) measure that shear.
  - lenstronomy 1.14.3 ships `LOS`, `LOS_MINIMAL`, `LOS_FLEXION` and `LOS_FLEXION_MINIMAL`.
  - kappa_ext is degenerate with the mass-sheet transformation. To linear order it only widens the theta_E, shear and source-scale directions that J already contains.
  - I could not resolve a separate "Johnson et al." LOS paper; the name appears only as a co-author of the lenstronomy module.
- **Small-mass LOS haloes act like subhaloes, and the field treats them as signal.**
  - Despali+ 2018 (arXiv:1710.05029): they "statistically dominate with respect to substructures".
  - Şengül+ 2020 (arXiv:2006.07383) project them onto the lens plane as effective subhaloes.
  - Şengül+ 2022 (arXiv:2112.00749) re-identify a published subhalo as a LOS halo.
  - Gilman+ 2019 (arXiv:1901.11031) and Amorisco+ 2022 (arXiv:2109.00018) forward-model them.
  - The sensitivity maps (Vegetti & Koopmans 2009, arXiv:0903.4752; Despali+ 2022, arXiv:2111.08718; O'Riordan+ 2023, arXiv:2211.15679) score whether a *perturber can be detected*. None of them marginalise the LOS as an image covariance.
- **Answer:** yes, it is standard to absorb the mean tidal effect with kappa_ext and gamma_ext (and now flexion) and to treat the rest as small-scale perturbers. I found no precedent for our Gaussian-clutter marginalisation, so it needs its own validation. For cdm the residual looks like the signal itself, which explains the drop from 12.6 to 4.3.

## 2. Options (Q2)
| Option | Verdict | Bias | Cost |
|---|---|---|---|
| (a) tidal columns (kappa, gamma, flexion) in J, residual from samples | Physically right, but does not touch the high-rank residual, which is where the M-dependence lives. Best used as a diagnostic: the share of whitened clutter along b that is tidal | up | ~0 |
| (b) Ledoit-Wolf (DOI 10.1016/S0047-259X(03)00096-4), OAS (arXiv:0907.4698) | Not sound here: they optimise the Frobenius error of C, not s^T(K+C)^-1 s. At p/n ≈ 350 they spread clutter onto pixels the LOS never touches. K is already a natural loading | sign unknown | ~0 |
| (c) S(M)=S_inf+a/M | Valid only when M is much larger than the effective clutter rank. In the toy (3+150 modes, M=64) the plug-in falls only from 1.137 to 1.114. On our data S_inf ≈ 0.94-0.97 S(64) | up | 0 |
| (d) cross-fit: filter from fold A, variance from held-out fold B | Gives the S/N a detector built from simulations really achieves, at most the true S/N. Same idea as out-of-sample risk (El Karoui 2010, DOI 10.1214/10-AOS795) and adaptive-array convergence (Reed+ 1974, DOI 10.1109/TAES.1974.307893; with loading Carlson 1988, DOI 10.1109/7.7181). Toy: truth inside [cross-fit, plug-in] in 95-100% of replicas | down | K solves |
| (e) **random-matrix inflation (recommended)** | Sound for roughly Gaussian clutter, and reports when M is too small | ≈0 | <1 s |

Cosmology has the same problem (Hartlap+ arXiv:astro-ph/0608064; Taylor+ arXiv:1212.4359; Friedrich & Eifler arXiv:1703.07786).

## 3. pyHalo / lenstronomy source (Q3)
- **Sheets per plane.** `Rendering/line_of_sight.py::LineOfSight.convergence_sheet_correction` adds one negative `CONVERGENCE` sheet per lens plane, equal to the *expected* mass divided by (Sigma_crit × cone area).
  - `TwoHaloContribution` subclasses `LineOfSightNoSheet`, so the two-halo term gets no sheet. This confirms D-056.
  - The sheets are the same in every realization, so they cancel in centred D. Only the fluctuation (including kappa_ext) remains.
  - `subtract_exact_sheets=True` subtracts each realization's own mass per plane. It is useful only as a diagnostic of the mean-kappa (MST-like) share.
- **Cheap net shear.** Run `LensModel(..., multi_plane=True).hessian` on the LOS-only lists, or `hessian_z1z2` for Fleury's od/os/ds split. This takes a few ray shoots instead of a 150x150 render, so thousands of draws per rung are affordable.
- **Caveats.**
  - `hessian_z1z2` sets `y = theta_x * T_0z1`, which looks like a typo; it is harmless at theta = 0.
  - The default `diff=1e-8` is fragile.
  - A centre-point Hessian is dominated by the nearest halo. Fit an affine (or quadratic) map to alpha over the theta_E annulus instead.

## 4. Recommendation: inflated-sample estimator with a cross-fitted guard
**Formulation.**
1. Whiten with K = N + JΣJ^T. In whitened units K = I + U S² U^T, so K^-1/2 = I + U((1+S²)^-1/2 - I)U^T, with flat directions projected out.
2. Set Y = K^-1/2 W D, n = M-1, and λ_k = eig(Y^T Y / n).
3. Random-matrix theory gives the deterministic equivalent E[(I + tC_hat)^-1] ≈ (I + tC/(1+δ))^-1, with the consistent estimate 1+δ_hat = 1/(1-θ(t)), where θ(t) = (1/n) Σ_k tλ_k/(1+tλ_k).
4. Solve for t* (h is increasing in t):

        h(t*) = t* [1 - θ(t*)] = 1
        S/N² = s^T (N + JΣJ^T + t*·DD^T/(M-1))^-1 s

In code this means `_los_prior` uses variance t*/(M-1) instead of 1/(M-1). If h(∞) < 1, then t* = ∞: flag "too few samples" instead of reporting a value.

**Toy check** (p = 1500, exact truth, 20-30 replicas):

| Clutter | Plug-in / truth | Inflated / truth |
|---|---|---|
| Gaussian, wherever t* is finite (M = 32-128) | 1.03-1.18 | 0.999-1.008 |
| Gaussian, too many weak modes for M | — | t* = ∞ (flagged) |
| Projected excess kurtosis ≈ 1 (our median is 0.5-1.9) | 1.03-1.12 | 1.013-1.046 |
| Kurtosis 2-3 (our q95) | — | 1.16-1.28 (the correction largely fails) |

**Convergence rule.** Report per image S_cf ≤ S_inf ≤ S_plug: the 4-fold cross-fit, the inflated value (headline) and the plug-in. Call it converged when all three hold:
1. t* is finite for at least 95% of images;
2. the signed median of [S_inf(M) - S_inf(M/2)]/S_inf(M) is below 0.02;
3. the ordering S_cf ≤ S_inf ≤ S_plug holds in at least 90% of images.

Otherwise report the bracket.

**Tests with known answers:**
1. Dense formula check at small p, with flat and known parameters.
2. Gaussian toy: S_inf within 2% of the truth, plug-in above it, cross-fit below it.
3. t* tends to 1 as M grows, and t* is finite when the exact clutter rank is below M-1.
4. Heavy-tail toy matched to `los_kurtosis_quantiles`: document the residual bias.
5. About 5 real images at nested M = 64/128/256.

**Cost.** No new renders; under 1 s extra per image (an M×M eigen-decomposition, a root find and 4 least-squares solves). Test 5 needs about 4 min per image at M = 256 (Kaggle or idle CPU).

**Caveats.**
- The estimator assumes approximately Gaussian clutter. LOS clutter has positive kurtosis (rare massive haloes near the arcs), so S_inf can stay a few percent optimistic; hence the bracket.
- The required M grows with the number of whitened clutter eigenvalues of order 1 or more, not with p.
- Replacing the D-056 rule after seeing the results is post hoc. Log a new decision first, and keep reporting the old metric.
