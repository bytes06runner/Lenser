> Research note, round 2 (D-160), written by a research sub-agent on 2026-12-05 and reviewed before use. Sources were checked by the agent through the arXiv API, but NONE may be cited in `docs/related_work.md` or the paper until it passes `scripts/lit_search.py`, `scripts/make_bib.py` and `make verify-bib-online` (rule 5). Timings and error figures in it come from scratch scripts, not committed results; they guide design only and never reach the paper.

# Stage 3, research round 2: physics-informed representations and simulation scale

Scope: options beyond round 1 (`docs/research/P6_stage3_research.md`, `docs/research/P6_stage3_plan.md`) that could
give a step change in generalisation to held-out sources, instruments and dark-matter (DM) populations.
Status: research note for the next decision after D-159. Nothing here is a result. The scratch timings and error
measurements in section 2 come from one-off scripts in the session scratchpad, on one or two lenses. They are not
committed results and must not reach the paper (rule 1). Re-measure them with committed scripts before relying on
them.

Tags: [L] strong-lensing evidence, [A] other astronomy, [G] general ML, [M] mathematical or physical argument (shown).
Every reference was opened through the arXiv API in this session. Each quote is verbatim from the abstract and
under 15 words. Nothing is citable until it passes `make verify-bib-online` (rule 5).

## 0. Facts that correct the brief

1. **Image size.** Images are **150 x 150 pixels at 0.05 arcsec** (a 7.5 arcsec field), not 64 x 64
   (`SimSettings.num_pix = 150`). **ResNet-18 sees the native 150 x 150.** Only `vit_tiny` resizes to 224
   (`src/lenser/models.py`), so the coordinator's note that "the model resizes to 224" applies only to the ViT. The
   Einstein radius of the 1e12 Msun main lens is 1.28 arcsec with the DeepLenseSim convention and 1.66 arcsec with the
   textbook one (computed with the repo's `theta_e`). The ring therefore sits well inside the field.
2. **The ray-map bank already exists.** It was decided in D-159 and is partly built: `lenser.sim.raymap`,
   `lenser.sim.bank` (beta stored float32, with an optional `beta_smooth` counterfactual partner) and
   `lenser.gpu_render` (Sersic, clumpy and COSMOS painting, Gaussian PSF, noise, instrument grids by area binning).
   This round therefore audits that engine and proposes how to use it, rather than proposing it from scratch.
   **The engine is fixed to supersampling 1** (`ray_map` raises for any other value). Section 2.3 shows why that
   matters.

---

## 1. Physics-informed inputs and architectures

### 1.1 The physics, in one page [M]

The observed image is d(θ) = P * S(β(θ)) + n. Here P is the PSF, S is the source, n is the noise, and the lens
equation gives β(θ) = θ − α(θ), with α = ∇ψ the deflection (ψ is the lensing potential). Split ψ = ψ₀ + δψ: ψ₀ is
the smooth macro lens (plus line-of-sight halos), δψ is the substructure. To first order in δψ:

  **δI_sub(θ) = − P * [ ∇S(β₀(θ)) · ∇δψ(θ) ]**

A change δS of the source gives instead:

  **δI_src(θ) = P * δS(β₀(θ))**

Three consequences follow.

- **The substructure signal is a product.** It is the source gradient (seen through the smooth lens) times the
  deflection perturbation. It is local in the image plane: a subhalo near one arc changes that arc only. It scales
  with |∇S|, so it is strongest where the source has sharp edges. This is why the classifier's evidence depends on
  the source, and why compact clumps both help detection and can mimic it (round 1, section b).
- **A source change appears in every multiple image, consistently.** δS(β₀(θ)) is single-valued on the source plane.
  So a source change can imitate δψ only for the part of −∇S·∇δψ that is itself consistent across the multiple
  images. That is the degenerate part. The rest (a perturbation in one image and not its counter-images) cannot be
  absorbed by any source. This multi-image consistency is the physical lever that separates substructure from
  source structure.
- **A per-image fit of the source keeps exactly the identifiable part, so the residual is sufficient.** Whiten by the
  noise and write the source linearly as s in some basis, with response matrix A (ray-traced and PSF-convolved basis
  images). Then d = A s + b + n, where b is the substructure signal. With a flat prior on s, the source-marginalised
  likelihood is ∝ exp(−½‖P⊥(d − b)‖²), where P⊥ = I − A(AᵀA)⁻¹Aᵀ. Every likelihood ratio between "no substructure"
  and "substructure" (with known or random b) therefore depends on the data **only through the residual P⊥d**.
  Under "no substructure", P⊥d = P⊥n ~ N(0, P⊥). **That null distribution is the same for every source, and depends
  on the PSF only through the column space of A.** This is the precise sense in which a residual input is robust to
  sources and instruments. The repo's `lenser.information` computes the same projection: S/N_marginalised =
  ‖b − P_A b‖. So the information a residual classifier can use is, to first order, exactly the repo's marginalised
  S/N.

  **Caveats.**
  - The macro lens is non-linear in its parameters. It must be fitted or predicted, and a misfit leaves extended,
    arc-shaped residuals.
  - A flexible source absorbs part of b. This is the source-potential degeneracy ([L] Vernardos 2022; Galan 2022):
    regularisation choices change how much of b survives.
  - Source structure finer than the source basis leaks into the residual and gives false positives.
  - The axion vortex in DeepLenseSim **adds 3e10 Msun** to the lens. The repo's descriptive join (D-030 era, H2)
    found the vortex class predicted confidently where the refit S/N is lowest, which suggests a ring-size cue. A
    macro fit absorbs that extra mass, so a residual classifier would lose that cue. This is a gain in honesty
    (real substructure does not add mass on top of the halo), but it will lower vortex accuracy on DeepLenseSim-style
    rungs.

### 1.2 Options and evidence

**(a) Classify the residual after fitting a smooth macro model (gravitational imaging, then a classifier).**

- What: fit the smooth lens and the source per image, then classify the whitened residual (optionally stacked with
  the image).
- Evidence [L]:
  - This is the standard real-data method.
    - Koopmans 2005, astro-ph/0501324: "sensitive probes of small perturbations in the lens potential".
    - Vegetti & Koopmans 2009, 0805.0201: "a grid-based potential correction".
  - The linear source step is exact and cheap.
    - Warren & Dye 2003, astro-ph/0302587: "only parameters of the non-linear problem are those required to model
      the mass".
    - Suyu 2006, astro-ph/0601493: "A linear inversion method to reconstruct a pixellated source brightness
      distribution".
    - Birrer 2015, 1504.07629: "bridges the gap between parametric and pixel based reconstruction methods".
  - Macro parameters can be predicted by a CNN in milliseconds: Hezaveh 2017, 1708.08842, "100 systems in
    approximately 1s on a single graphics processing unit".
  - The closest ML evidence for robustness to sources: Vernardos 2020, 2010.07314, trains on real-galaxy sources
    within an arc mask. Its result is "invariant to the inherent degeneracy between mass perturbations in the lens".
    It used no explicit residual, but it is the best [L] support that source-robust perturbation statistics are
    learnable.
  - Neither search (arXiv API, this session) found a paper that trains a substructure classifier on fitted residuals
    and tests it under source or instrument shift. That gap is open.
- Robustness to held-out shifts:
  - Sources: strongest of all options, by the sufficiency argument in 1.1, provided the source model is flexible
    enough and the macro fit is good.
  - Instruments: the null is instrument-invariant once whitened. The substructure signal still depends on the PSF
    and pixel scale.
  - DM models: neutral. The residual carries whatever the potential perturbation is.
- Cost on our setup:
  - Full parametric fitting (lenstronomy PSO/MCMC) takes minutes per image, i.e. thousands of CPU-hours for 90k
    images. Not feasible.
  - The feasible version has three parts:
    1. A CNN regressor predicts macro parameters (SIE, shear and multipoles; about 1 T4-h to train; labels are free
       from the bank).
    2. The macro deflection is computed analytically on the GPU.
    3. A regularised pixel source is solved by conjugate gradients with the `grid_sample` painter as the forward
       operator and its autograd adjoint.
  - Rough cost: 30-50 CG iterations, each about 2 painter passes, i.e. about 5-10 ms per image on a T4. Residuals
    can therefore be computed **once** for a fixed set (about 0.2-0.5 T4-h per 90k images). Recomputing them every
    batch would multiply training cost about 5-10 times and lose the streaming freshness of section 2.
  - Build effort: 2-3 coding sessions plus tests (painter adjoint, CG, regulariser).
- Risks:
  - The macro regressor is itself a learned, shift-sensitive model ([L] Wagner-Carena 2020, 2010.13787: "any
    disconnect between training sets and the distribution of real-world objects can introduce bias").
  - Multipoles and LOS leave extended residuals that the classifier must learn to discount.
  - Too much source flexibility erases weak signals.
- **Cheap pilot (recommended first):** the bank's `beta_smooth` partner gives the **oracle residual**: paint the
  same source through the full and the smooth map and subtract. Training on (image, oracle residual) and testing on
  held-out sources costs about 1-2 T4-h. It gives the *ceiling* of the idea and needs no fitting code.
  A **semi-oracle** step (true macro, linear source inversion) then measures how much signal the source fit absorbs.
  Build the real estimator only if both look good.

**(b) Learned smooth-lens emulator (a network predicts the smooth image; classify d − G(d)).**

The targets are free from `beta_smooth`. But G is trained on the same simulated distribution, so under an unseen
source it mis-predicts the source structure, and that error lands in the residual. The robustness guarantee in 1.1
comes from fitting the source **per image**; a learned emulator gives no such guarantee. Verdict: **will not deliver
the robustness that motivates it.** It amounts to a multi-task network. Skip.

**(c) Source-plane reconstruction, then classify the reconstructed source or its inconsistencies.**

- Evidence [L]:
  - Morningstar 2019, 1901.01359: "iteratively reconstruct the background source given a lens model".
  - Karchev 2022, 2211.04365: "a data-driven prior / regularisation for source galaxies".
  - Mishra-Sharma 2022, 2206.14820: "continuous neural fields to non-parametrically reconstruct the complex
    morphology".
  - Chianese 2020, 1910.06157: "first end-to-end differentiable strong lensing pipeline".
- All are about modelling, not about robust classification.
- A classifier on the reconstructed source still sees the source's own variety, which is the nuisance we want to
  remove. Learned source priors (RIM, diffusion) add another learned, shift-sensitive part.
- The useful object is the image-plane residual from (a), not the source.
- Verdict: **skip** as a classification input.

**(d) Physics-informed networks (LensPINN, Lensformer, differentiable lens-equation layers).**

- LensPINN: **no arXiv record found** (arXiv API searches for "LensPINN", and for physics-informed lensing titles,
  returned nothing relevant). It cannot be cited or relied on.
- Lensformer (round 1, L5): workshop paper without an arXiv ID, tested on "a toy example".
- These architectures back-project pixels through an assumed simple lens inside the network. They help the network
  represent the lens mapping, but they do not marginalise the source. All reported evidence is in-distribution.
- Verdict: **skip.** If the lens equation should be inside the pipeline, the physically sound place is the explicit
  per-image source fit of (a).

**(e) Convergence power-spectrum or scattering features.**

- Evidence [L]:
  - Hezaveh 2014, 1403.2720: the substructure power spectrum is measurable with "no apparent degeneracy with unknown
    clumpiness in the background source structure".
  - Diaz Rivero 2017, 1707.04590: a CDM population's "contribution to the lensing convergence field is approximately
    Gaussian".
  - Díaz Rivero 2018, 1809.00004: the spectrum is "a key observable that can be extracted from strongly lensed
    images".
  - Cyr-Racine 2018, 1806.07897: mode functions expose "couplings between the lens and source".
  - Bayer 2018, 1803.05952: an observational upper limit from the "power spectrum of surface-brightness anomalies".
  - Şengül 2020, 2006.07383: LOS halos can be "projected onto the main-lens plane as effective subhalos".
  - Galan 2022, 2207.05763: a GRF potential "that mimics a nonlocalized population of subhalos".
- Fixed non-learned alternative [A]/[G]:
  - Cheng 2020, 2006.08561 (scattering transform): "requiring no training nor tuning".
  - Mallat 2011, 1101.2286: "Lipschitz continuous to the action of diffeomorphisms".
- Why this could be robust: a spectrum is a fixed statistic, so it cannot latch onto source idiosyncrasies the way a
  CNN can. But it must be computed on a **residual**: on the raw image the spectrum is dominated by the arc itself.
- Limits:
  - Weighting by |∇S|² makes the amplitude source-dependent.
  - An isotropic spectrum throws away the vortex's line shape (its power is anisotropic), so it is weak for the
    axion class.
  - It is a population statistic, weaker per image than a CNN.
- Verdict: only as an **interpretable baseline on the residual** (radial and angular power plus scattering
  coefficients, then logistic regression). It costs minutes on CPU, after (a). Not a main method.

---

## 2. Simulation and compute scale: the ray-map bank, audited

### 2.1 Libraries (licences checked on the repository pages through the GitHub API)

| Library | What it would give | Licence | Evidence | Verdict |
|---|---|---|---|---|
| caustics (PyTorch) | analytic lens profiles (incl. TNFW), multi-plane, batched GPU | MIT (Ciela-Institute/caustics) | Stone 2024, 2406.15542: "designed to handle the extensive computational demands"; the paper's text (not abstract) reports more than 100x over CPU on a V100 at 64-bit | not needed: pyHalo realisations stay on CPU anyway, and the bank already moves all source/PSF/noise work to the GPU |
| GIGA-Lens (TF/JAX) | GPU lens *modelling* | MIT (giga-lens/gigalens) | Gu 2022, 2202.07663: "average time to model a single system on four Nvidia A100 GPUs" is 105 s | modelling only; too slow per image for 1.2a |
| herculens (JAX) | differentiable modelling, wavelet/pixel potentials | MIT (Herculens/herculens) | Galan 2022, 2207.05763 | useful reference for 1.2a's source inversion; a second framework (JAX) next to PyTorch is not worth it |
| PyAutoLens | modelling and simulation | MIT (PyAutoLabs/PyAutoLens) | Nightingale 2021, 2106.01384: "comprehensive tools for simulating samples of strong lenses" | CPU; no gain over lenstronomy here |
| lenstronomy | current simulator | BSD-3-Clause | Birrer 2021, 2106.05976: "an Astropy-affiliated Python package for gravitational lensing simulations and analyses" | keep as the ground truth |
| pyHalo | halo populations | MIT (dangilman/pyHalo; installed metadata says MIT) | (no paper checked this round) | keep on CPU |

**Decision-relevant point.** The expensive part is pyHalo's realisation plus multi-plane ray shooting. No GPU library
removes the pyHalo part. The bank already isolates it and pays it once. Porting halo rendering to caustics would
re-implement the lens physics (risk of mismatch with the sealed lenstronomy ladder) for a speed-up nobody needs.

### 2.2 Is a stored ray map physically exact? [M] plus scratch measurement

The ray map is exact, with three qualifications. For a single source plane, surface brightness is conserved along
rays, so the noise-free pixel value is I_pix = ∫_pixel S(β(θ)) d²θ, followed by the PSF. The map β(θ), including
multi-plane LOS (all planes collapse into one θ → β map for one source redshift), therefore determines the image of
any source completely, apart from the pixel integral. The qualifications:

- **Pixel integration (supersampling).** See 2.3.
- **Anything not lensed** must be added separately (lens light: none in our simulator).
- **A source at a different redshift** needs a different map (not used here).

Scratch measurement, one pyHalo CDM lens (σ_sub = 0.025, LOS normalisation 1, 3000 lens components of which 880 are
LOS planes, halos and sheets). Painting from the stored map against lenstronomy `ImageModel` at the same
supersampling: maximum relative difference **5e-14 (ss = 1) and 1e-14 (ss = 2)**. Bilinear `grid_sample` against
lenstronomy `INTERPOL` for a COSMOS stamp: **9e-7 relative (float32)**. Both agree with D-159's committed tests.

### 2.3 What supersampling is needed? The engine's ss = 1 is the weak point

Error of the painted image against an ss = 8 reference, in units of the per-pixel noise σ (with the R0 exposure and
background), for the same lens. "Signal" is the oracle substructure S/N ‖(full − smooth)/σ‖.

| Source | Signal ‖s/σ‖ | ss=1 error ‖·‖ / max | ss=2 | ss=4 |
|---|---|---|---|---|
| COSMOS galaxy | 15.9 | **1.91 / 0.17σ** | 0.38 / 0.065σ | 0.07 / 0.007σ |
| Sersic + 4 knots of 0.03" | 43.5 | **10.4 / 4.4σ** | 1.79 / 0.83σ | 0.28 / 0.13σ |

At ss = 1 the rendering error is 12% (COSMOS) to 24% (clumpy source) of the whole substructure signal's norm. For
compact clumps it reaches **4.4σ in single pixels**. The painter reproduces the simulator *exactly*, but the
simulator at ss = 1 does not reproduce the physical image. Today every training set and every ladder rung uses
ss = 1, so the error is consistent within the project. But:

- It is an unphysical feature that the networks can learn.
- It differs from real data.
- It changes with source compactness: the lumpy-source rung N1 and any held-out "H-src" with small clumps are the
  worst cases.

**ss = 4 does not require new CPU work.** Store the deflection α = θ − β at the native grid, as now. On the GPU,
upsample it with bicubic interpolation to the ss = 4 sub-pixel positions, paint, then average 4 x 4 sub-pixels.
Measured against ss = 8:

| Stored at | Interpolation | Clumpy source, cdm (‖·‖ / max) | Clumpy source, axion |
|---|---|---|---|
| ss = 1 | bilinear | 0.51 / 0.17σ | 0.39 / 0.09σ |
| ss = 1 | **bicubic** | **0.30 / 0.13σ** | **0.25 / 0.08σ** |
| ss = 2 | bicubic | 0.28 / 0.13σ | 0.24 / 0.08σ |
| (true ss = 4 ray shooting) | — | 0.28 / 0.13σ | — |

Bicubic interpolation from the native-grid map matches true ss = 4 ray shooting. True ss = 4 ray shooting would
cost 21 s per lens instead of 1.5 s (scratch timings: ss = 1: 1.5 s, ss = 2: 5.4 s, ss = 4: 21 s, ss = 8: 93 s,
one core, multi-plane, 3000 components). Even the point-mass vortex is fine, because its deflection is smooth on
pixel scales away from the masses.

Storage precision: β in float16 at ss = 2 changed the painted image by at most 0.003σ (COSMOS) and 0.012σ (clumps).
float16 is acceptable and halves the bank. Storing α − α_macro (the macro part recomputed analytically) would be
even safer, but is not needed.

GPU cost: a 64-image batch painted at ss = 4 took 2.4 ms per image on the Mac CPU with 4 threads (0.5 ms at ss = 2).
These are memory-bound operations (`grid_sample`, pooling, a small convolution), which usually run 20-50 times faster
on a T4. My estimate is ≥ 5,000 images/s on a T4 (to verify with a smoke run). Training consumes about 1,000
images/s (90k x 50 epochs in 1.25 h), so painting adds roughly 10-20% to a seed: **about 1.4-1.5 T4-h per seed
instead of 1.25.**

**Instrument grids.** `gpu_render` currently makes instrument images by area-binning the 0.05" base image. That is
exact for pixels coarser than the base (Euclid VIS, 0.1"). It cannot represent instrument pixels finer than the base
(HST, 0.04"), and it evaluates the source only at 0.05" centres. With interpolated deflections, paint directly at the
instrument's own sub-pixel positions, then blur, add noise, and resample to the common grid as the plan says. That
makes the instrument bank exact and free.

**The v3 ladder must use the same supersampling (ss ≥ 4).** It can be rendered with lenstronomy
`supersampling_factor = 4` directly, which also gives an independent check of the painter. If training is at ss = 4
and the ladder at ss = 1, or the reverse, that is an unregistered shift.

### 2.4 How much reuse per bank entry is safe?

- **Baseline.** The current fixed set already reuses every lens 50 times **identically** (50 epochs, same source,
  same noise). A bank of the same size, painted with a fresh source, PSF, noise, exposure and orientation at every
  use, is strictly more diverse. Reuse of about 50 per entry is therefore no worse than today by construction.
- **What can still be memorised.** The class-relevant latent is the halo configuration (and the macro lens baked into
  the map). A ResNet-18 can memorise tens of thousands of configurations ([G] Zhang 2016, 1611.03530: networks
  "easily fit a random labeling of the training data"). Generalisation over *configurations* is governed by the
  number of entries. Generalisation over *sources and instruments* is governed by fresh painting. Keep at least
  30k entries per class, with each entry's DM hyperparameters (σ_sub, slope, minimum mass, concentration scatter,
  LOS amplitude) drawn from the registered prior.
- **Exact multipliers at no cost:**
  - The 8 dihedral (D4) transforms of the painted image. They are exact on a square grid, because the Gaussian PSF
    is isotropic and the noise is independent per pixel.
  - Sub-pixel translations of the lens centre: shift θ before the bicubic lookup.
  - Random source position and rotation.
- **Diagnostic to register:** validation accuracy and worst-class Brier on (i) bank entries seen in training but
  painted fresh, and (ii) unseen entries (validation split id). A gap > 0.01 in accuracy means memorisation of
  configurations, and the bank must grow.
- **One-seed pilot before the tag:** bank sizes 5k, 15k and 30k per class, short schedule, about 1-1.5 T4-h in total.
  It shows whether the curve has flattened at 30k.

### 2.5 Alternative: analytic macro on the GPU plus a bank of substructure deflections

- **Subhalos (single plane at z_lens):** deflections add exactly, β = θ − α_macro − α_sub. A bank of α_sub maps can
  then be paired with any freshly drawn macro (SIE, shear, multipoles, analytic on the GPU). This gives unlimited
  macro diversity and decouples halo configurations from the macro lens.
- **LOS halos (multi-plane):** composition is *not* exact. Scratch test on the lens above: the composed map (macro
  plus subhalos plus an independently ray-shot LOS-only map) against exact multi-plane. Image error ‖·‖ = 3.06,
  against a LOS effect of 13.0, i.e. **about 24% of the LOS signal**. Maximum 0.19σ per pixel. Maximum ray error
  0.35", median 3.5 mas.
  - [L] McCully 2016, 1601.05417: external shear "cannot reproduce nonlinear effects from foreground galaxies".
  - [L] Coogan 2022, 2209.09918: "the full subhalo and line-of-sight halo population must be included".
- **pyHalo's subhalo population depends on the host** (θ_E sets host mass, truncation and spatial distribution).
  Re-pairing a subhalo map with a very different macro is physically inconsistent unless the bank is binned by θ_E.
- **Verdict:** keep exact full ray maps (as built) for stage 3. Use composition only for an explicit "macro-diversity"
  ablation without LOS, if the memorisation diagnostic (2.4) shows a macro-lens shortcut.

### 2.6 Infinite data versus a fixed 90k: expected effect

- [G] Fang 2022, 2205.01397: "the more diverse training distribution is the main cause for the robustness gains".
- [G] Taori 2020, 2007.00644: "little to no transfer of robustness from current synthetic to natural distribution
  shift". Diversity of the data, not tricks, was the exception.
- [G] Tobin 2017, 1703.06907: "the real world may appear to the model as just another variation".
- [L] Wagner-Carena 2024, 2404.14487: "refine the distribution of simulated training images".
- [M] **Mechanism specific to calibration.** In a fixed set, images whose marginalised S/N is near zero carry
  effectively random labels. The network memorises them with spurious cues (source details, noise), which produces
  confident errors. With fresh noise and fresh sources at every use, an ambiguous lens cannot be memorised, and
  cross-entropy (a proper scoring rule) drives the outputs toward the Bayes posterior. This is a concrete reason to
  expect better calibration on hard images, not just better accuracy.
- **What streaming will NOT fix:**
  - Held-out DM models and held-out source *families* stay out of reach. Painting more galaxies from the same pool
    does not create a new family.
  - Information loss: K1 at PSF 0.6" reached only 0.91.

---

## 3. Self-supervised pretraining and astronomy foundation models

- Evidence:
  - [A] Hayat 2020, 2012.13083: "without the need for labels, self-supervised learning recovers representations".
  - [L] Stein 2021, 2110.00023: "self-supervised representation learning to distill information from 76 million
    galaxy images" (lens *finding*).
  - [L] Prasha 2025, 2512.06642 (DeepLense data): masked-autoencoder pretraining "matches or exceeds a ViT trained
    from scratch". In-distribution only.
  - [G] Hendrycks 2019, 1906.12340: "self-supervision can benefit robustness in a variety of ways".
  - [A] Walmsley 2024, 2404.02973: "scaling alone is not sufficient to address our domain gap".
- Why it does not fit here:
  - In simulation, labels are free and unlimited. SSL on simulated images learns the invariances its augmentations
    encode, which supervised training with the same augmentations plus the grouping loss of section 7 gives more
    directly.
  - Pretraining on *real* survey cutouts would be the only real gain (real instrument statistics). Our real lens
    samples (`data/raw/euclid_q1_sled`, `hst_slacs`) number in the hundreds, too few.
  - Galaxy foundation models are trained on survey galaxies, not on milli-arcsecond arc distortions.
- Verdict: **will not help enough to justify the scope; keep in `docs/later.md`** (consistent with the scope rule).
  No lensing paper shows a robustness gain under source or instrument shift from SSL.

## 4. Equivariant CNNs

- Evidence:
  - [L] Cheeramvelil 2023 (DeepLense; no arXiv ID, round 1): beats CNNs, in-distribution only.
  - [A] Scaife 2021, 2102.08252: "classification performance is modestly improved by the use of both cyclic and
    dihedral models".
  - [A] Pandya 2023, 2311.01500: "consistently more robust than their non-equivariant counterparts" (added noise).
  - [A] Lin 2026, 2603.19046 (D4 CNN, weak lensing): "multiplicative biases consistent with zero across a wide range
    of noise levels".
  - [G] Weiler 2019, 1911.08251: "remarkable gains on CIFAR-10, CIFAR-100 and STL-10 when used as a drop-in
    replacement".
  - [A] Dieleman 2015, 1503.07077: "exploits translational and rotational symmetry" (augmentation plus test-time
    averaging).
- [M] The label is invariant under rotations and reflections. **But the DeepLenseSim preset fixes the lens
  orientation** (e1 = 0.1, e2 = 0, γ1 = 0.05), so the stage-1 training distribution was *not* rotation-invariant.
  The stage-3 world prior randomises it. Equivariance mainly buys data efficiency. With a stream of fresh images plus
  exact D4 augmentation, little is left for it to buy, and no lensing paper measures a gain under source, instrument
  or DM shift.
- Cost and licence: escnn and e2cnn are BSD-style with no patent grant (Qualcomm), fine for research. A D4 ResNet is
  about 2-4x the compute (about 3-5 T4-h per seed).
- Verdict: **do not swap the backbone.** Get the symmetry for free with D4 augmentation and D4 test-time averaging
  (item 5 of the ranking).

## 5. Resolution, multi-band, cutout size

- **Is the signal thrown away?** Not by the image: it is 150 x 150 at 0.05", not 64 x 64.
  - [L] Despali 2021, 2111.08718: better resolution "improves the sensitivity by on average 0.25 dex in halo mass".
    That is a property of the data and instrument, which we can only *simulate*, not change.
  - [M] Inside ResNet-18, the stem (7x7 stride 2, then max-pool stride 2) reduces 150 to 38 by layer1 (0.2"
    features). A 1e9 Msun subhalo has θ_E ≈ 1.28"·√(1e9/1e12) ≈ 0.04". At 0.1" from it, the deflection is about
    0.016" (a third of a pixel), confined to a 2-6 pixel patch. The first convolution runs at full resolution, so
    the information is not lost before it is seen, but it is compressed early.
  - Removing the max-pool costs about 4x the compute. No [L] evidence was found that it helps under shift.
  - Verdict: optional ablation only.
- **Multi-band** [M]. Lensing is achromatic: the same δψ acts on differently structured sources in each band. That
  would break the source-substructure degeneracy further. But our sources (COSMOS F814W) are single band, and
  Euclid's high-resolution channel (VIS) is single band. Out of scope.
- **Larger cutouts.** The ring (diameter ≤ 3.4") sits well inside 7.5", and pyHalo's cone is already 1.2x the
  diagonal. No gain.

## 6. Curriculum, hard examples, mixup/CutMix, test-time augmentation

- **Curriculum.** [G] Soviany 2021, 2101.10382, notes "the necessity of finding a way to rank the samples from easy to
  hard". The repo *has* a physical difficulty score (per-image marginalised S/N). But M5's clean-accuracy loss is
  explained by the clean fraction (round 1), not by ordering, and there is no robustness evidence for curricula.
  Verdict: **skip.**
- **Mixup / CutMix.**
  - [M] A convex mix of two lensed images is not a lensed image of anything, and "half cdm" has no meaning.
  - [G] Evidence on calibration is mixed:
    - Thulasidasan 2019, 1905.11001: "DNNs trained with mixup are significantly better calibrated".
    - Maroñas 2020, 2003.09946: "Mixup does not necessarily improve calibration".
  - The physically valid analogue is mixing in *potential* space (varying the substructure normalisation
    continuously), which is already the broad DM prior.
  - Verdict: **skip.**
- **D4 test-time augmentation.** It is exact for this problem (see section 4) and costs 8x at evaluation only, which
  is negligible. Two caveats:
  - [G] Shanmugam 2020, 2011.11156: "it can change many correct predictions into incorrect predictions". So register
    it as a separate variant, not as a silent change.
  - The disagreement between the 8 views is a free, physics-motivated abstention signal: a correct model of an
    isotropic problem should agree with itself. The repo's U11 code already computes the 8 views.
  - Verdict: **cheap, add as a registered secondary variant.**

## 7. Other physics-side ideas

**(a) Counterfactual triplets plus nuisance groups with a conditional-variance penalty.** This is the strongest new
training idea.

- *Class counterfactuals.* For each lens (macro plus LOS), store three maps: smooth, plus pyHalo subhalos, plus
  vortex. The bank already supports `beta_smooth`, and a vortex partner is one more ray shot (about 1.5 s with LOS).
  Paint all three with the **same** source, PSF, exposure and noise draw. The classes then differ *only* in
  substructure, so the gradient can only use the difference.
- *Nuisance groups.* Paint the same map k = 2-4 times with different sources, instruments and orientations, and
  penalise the variance of the logits within each (lens, class) group.
- Evidence:
  - [G] Heinze-Deml 2017, 1710.11469 (CoRe): "penalize the conditional variance of the prediction or the loss",
    grouped by an ID, which here is the lens.
  - [G] Kaushik 2019, 1909.12434: "models trained on the combined data are less sensitive to this signal".
  - [G] Arjovsky 2019, 1907.02893: "estimate invariant correlations across multiple training distributions".
  - [L/A] Brehmer 2018, 1805.12244, uses simulator latents ("additional information, such as the joint likelihood
    ratio and the joint score") to make training more efficient. Same spirit: exploit what the simulator knows.
- [M] Why it targets our failures:
  - Real and lumpy sources (F4, N1, R4: worst-class Brier 1.6-1.8 for M5) fail because source structure is used as
    evidence. The grouping penalty makes source identity *explicitly* irrelevant.
  - The triplets remove any accidental difference between the classes' nuisance distributions.
  - It generalises plan change 5's "light consistency loss between a clean and a shifted render" from conditions to
    sources and orientations.
- **Vortex-mass option.** Rescale the macro θ_E in the vortex partner so that the enclosed mass is matched. That
  removes the ring-size cue (1.1). Register it as an ablation, because it changes the DeepLenseSim class definition.
- Cost:
  - CPU: about 1.3x the independent-image bank, because one pyHalo LOS draw is shared by three labelled maps. That
    is about 55-70 CPU-h for 30k triplets with D-159's per-entry timings, about 14-18 h on the Mac with 4 workers.
  - GPU: groups replace independent images within the same batch size, so about +0 T4-h. The penalty term is
    negligible.
- Risks:
  - Too strong a penalty can collapse useful source-dependent sensitivity. The signal *does* scale with |∇S|
    (section 1.1), so penalise the variance of the *logit difference* between classes, or tune the weight on the
    validation bank only.
  - Paired batches correlate gradients. Keep about 50% unpaired images.

**(b) The oracle-residual channel** (pilot of 1.2a). Covered above.

---

## 8. Ranked top 5 to add to or swap into the stage-3 plan

**1. Paint at supersampling 4, from bicubic-interpolated deflections, for training and the v3 ladder alike; paint
instruments at their native pixels.**
- *Why:* at ss = 1 the rendering error is 12-24% of the substructure signal's norm, up to 4.4σ per pixel for
  compact clumps. It is an unphysical cue that varies with exactly the source property the held-out rungs change. The
  measured fix costs no CPU.
- *Recipe:*
  1. Keep `beta` at the native grid (float16 is acceptable).
  2. On the GPU: `alpha = theta - beta`, then `F.interpolate(alpha, scale_factor=4, mode="bicubic")`. For instrument
     grids, evaluate the interpolant at the instrument's sub-pixel centres instead.
  3. Paint, then `avg_pool2d(4)`, then PSF, then noise, then resample to the common grid.
  4. Test against lenstronomy `supersampling_factor=4` on 200 lenses (all classes, all source types). Pass rule:
     max error < 0.05σ.
  5. Render the v3 ladder at ss = 4.
- *Cost:* about +0.15-0.25 T4-h per seed (verify by smoke run). Ladder CPU is about the same as now (ray shooting
  dominates; painting through the same interpolation is cheap).
- *Expected effect:* removes a rendering artefact, especially on lumpy, real-source and HST-grid rungs. Required for
  any claim about compact-source rungs. Not a generalisation method by itself, but a precondition.

**2. Counterfactual triplets plus lens-grouped invariance penalty (replaces plan change 5's consistency loss).**
- *Recipe:*
  1. Bank entries are triplets (smooth, +subhalos, +vortex) sharing macro and LOS.
  2. Batch of 256 = 96 triplet members (32 lenses x 3 classes, same source, PSF and noise per lens) + 64 images from
     lens groups (16 lenses x 4 paints with different source, instrument and D4) + 96 independent images.
  3. Loss = cross-entropy + λ · (mean within-group variance of the logit differences), with λ tuned on the
     validation bank only.
  4. Keep the clean fraction (plan change 5).
- *Cost:* CPU about 55-70 CPU-h for the bank, GPU about +0.
- *Expected effect:* the largest a priori gain on held-out *sources* (F4, N1, R4-type), the worst stage-2 failures,
  because it trains "source identity is irrelevant" directly instead of hoping coverage implies it.
- *Ablation:* M7 without the penalty and without pairing, 3 seeds, about 4.5 T4-h. Optional vortex-mass-matched
  variant.

**3. Streaming bank protocol: fresh paint every use, exact D4 and sub-pixel shifts, sized by a memorisation check.**
- *Recipe:*
  1. At least 30k lenses per class, with DM hyperparameters drawn per lens from the registered prior.
  2. Every step: new source (pool buckets 0-6), position, rotation, PSF, exposure, instrument, D4 transform and
     sub-pixel lens shift.
  3. Register the seen-versus-unseen-lens validation gap (accuracy gap ≤ 0.01).
  4. Run a one-seed pilot at 5k, 15k and 30k lenses per class (about 1-1.5 T4-h) before the tag to fix the size.
- *Expected effect:* better calibration on ambiguous images (they cannot be memorised; section 2.6) and broad
  coverage of covered shifts.
- *Will not fix:* held-out source families or DM models by itself.

**4. Physics residual channel, staged (optional run "M7-R", labelled separately; build only if the pilots pass).**
- *Recipe:*
  1. **(i) Oracle-residual ceiling.** Inputs [d/σ, (d − d_smooth)/σ], where d_smooth is painted with the same source
     through `beta_smooth`. Train 1 seed on the bank and test on held-out sources and instruments (development data
     only). About 1.5 T4-h.
  2. **(ii) Semi-oracle.** True macro plus regularised pixel-source inversion by conjugate gradients with the painter
     as operator. This measures signal absorbed by the source fit. About 0.5 T4-h plus 2 coding sessions.
  3. **(iii) Only if (ii) keeps most of the ceiling:** a CNN macro regressor replaces the true macro, residuals are
     computed once for a fixed 90k set, and M7-R is trained on [d, r] with 3 seeds (about 5 T4-h).
- *Why:* it is the only option with a mathematical robustness argument: the residual is sufficient for the
  source-marginalised test, and its null is source- and instrument-invariant (1.1).
- *Risk:* high build effort; macro-regressor shift; loss of the vortex ring-size cue (expect lower vortex accuracy
  on DeepLenseSim-style rungs, by design).
- If it cannot be built and tested before `prereg-v3`, move it to stage 4 rather than squeezing it in.

**5. D4 test-time averaging plus symmetry-disagreement score (evaluation-only, registered secondary variant).**
- *Recipe:* average softmax over the 8 D4 views. The abstention score is the mean KL divergence of the views from
  their average. Register both next to the DDU-style score (plan change 6). Thresholds come from validation-bank
  data only.
- *Cost:* 8x evaluation passes. Minutes of T4 time.
- *Expected effect:* small, reliable improvements in calibration, and an abstention signal that does not depend on
  the feature-density estimate that saturated in stage 2.

**Budget for items 1-5, on top of the approved plan (about 20-25 T4-h):** about +0.2 T4-h per seed for ss = 4
painting (about +3 T4-h over all runs), +1-1.5 T4-h for the bank-size pilot, +4.5 T4-h for the pairing ablation, and
+1.5 to +7 T4-h for the residual pilots (only (i) is cheap). To stay inside one week:

- Fund items 1, 2, 3 and 5.
- Run residual pilot (i) only.
- Drop ablation B (clean fraction) to 2 seeds if needed.

**Will NOT help, or not worth it now:**
- An equivariant or bigger backbone.
- Self-supervised or foundation-model pretraining.
- Mixup or CutMix.
- Curriculum learning.
- LensPINN or Lensformer-style physics layers (LensPINN is not on arXiv).
- A classifier on reconstructed sources.
- A learned smooth-lens emulator.
- Power spectra on raw images.
- Multi-band images or larger cutouts.
- Porting halo rendering to caustics.
- Composing LOS deflections additively (about 24% error on the LOS signal).

---

## 9. Sources checked this round (arXiv API; quotes verbatim from the abstract)

| Tag | First author, year | ID | Quote (<15 words) |
|---|---|---|---|
| L | Koopmans, 2005 | astro-ph/0501324 | "sensitive probes of small perturbations in the lens potential" |
| L | Vegetti, 2008 | 0805.0201 | "a grid-based potential correction" |
| L | Warren, 2003 | astro-ph/0302587 | "only parameters of the non-linear problem are those required to model the mass" |
| L | Suyu, 2006 | astro-ph/0601493 | "A linear inversion method to reconstruct a pixellated source brightness distribution" |
| L | Birrer, 2015 | 1504.07629 | "bridges the gap between parametric and pixel based reconstruction methods" |
| L | Hezaveh, 2017 | 1708.08842 | "100 systems in approximately 1s on a single graphics processing unit" |
| L | Vernardos, 2020 | 2010.07314 | "invariant to the inherent degeneracy between mass perturbations in the lens" |
| L | Vernardos, 2022 | 2202.09378 | "measuring degeneracies between the source and the potential perturbations" |
| L | Galan, 2022 | 2207.05763 | "a Gaussian random field (GRF) that mimics a nonlocalized population of subhalos" |
| L | Morningstar, 2019 | 1901.01359 | "iteratively reconstruct the background source given a lens model" |
| L | Karchev, 2022 | 2211.04365 | "a data-driven prior / regularisation for source galaxies" |
| L | Mishra-Sharma, 2022 | 2206.14820 | "continuous neural fields to non-parametrically reconstruct the complex morphology" |
| L | Chianese, 2019 | 1910.06157 | "first end-to-end differentiable strong lensing pipeline" |
| L | Hezaveh, 2014 | 1403.2720 | "no apparent degeneracy with unknown clumpiness in the background source structure" |
| L | Diaz Rivero, 2017 | 1707.04590 | "contribution to the lensing convergence field is approximately Gaussian" |
| L | Díaz Rivero, 2018 | 1809.00004 | "a key observable that can be extracted from strongly lensed images" |
| L | Cyr-Racine, 2018 | 1806.07897 | "couplings between the lens and source" |
| L | Bayer, 2018 | 1803.05952 | "power spectrum of surface-brightness anomalies" |
| L | Şengül, 2020 | 2006.07383 | "projected onto the main-lens plane as effective subhalos" |
| L | McCully, 2016 | 1601.05417 | "cannot reproduce nonlinear effects from foreground galaxies" |
| L | Coogan, 2022 | 2209.09918 | "the full subhalo and line-of-sight halo population must be included" |
| L | Despali, 2021 | 2111.08718 | "improves the sensitivity by on average 0.25 dex in halo mass" |
| L | Hughes, 2024 | 2403.04349 | "source complexity has little impact on the accuracy beyond 3 clumps" |
| L | Wagner-Carena, 2020 | 2010.13787 | "any disconnect between training sets and the distribution of real-world objects can introduce bias" |
| L | Wagner-Carena, 2024 | 2404.14487 | "refine the distribution of simulated training images" |
| L | Prasha, 2025 | 2512.06642 | "matches or exceeds a ViT trained from scratch" |
| L | Stein, 2021 | 2110.00023 | "self-supervised representation learning to distill information from 76 million galaxy images" |
| L | Stone, 2024 (caustics) | 2406.15542 | "designed to handle the extensive computational demands" |
| L | Gu, 2022 (GIGA-Lens) | 2202.07663 | "average time to model a single system on four Nvidia A100 GPUs" |
| L | Nightingale, 2021 (PyAutoLens) | 2106.01384 | "comprehensive tools for simulating samples of strong lenses" |
| L | Birrer, 2021 (lenstronomy II) | 2106.05976 | "an Astropy-affiliated Python package for gravitational lensing simulations and analyses" |
| A | Lin, 2026 | 2603.19046 | "multiplicative biases consistent with zero across a wide range of noise levels" |
| A | Scaife, 2021 | 2102.08252 | "classification performance is modestly improved by the use of both cyclic and dihedral models" |
| A | Pandya, 2023 | 2311.01500 | "consistently more robust than their non-equivariant counterparts" |
| A | Dieleman, 2015 | 1503.07077 | "exploits translational and rotational symmetry" |
| A | Hayat, 2020 | 2012.13083 | "without the need for labels, self-supervised learning recovers representations" |
| A | Walmsley, 2024 | 2404.02973 | "scaling alone is not sufficient to address our domain gap" |
| A | Cheng, 2020 | 2006.08561 | "requiring no training nor tuning" |
| G | Mallat, 2011 | 1101.2286 | "Lipschitz continuous to the action of diffeomorphisms" |
| G | Weiler, 2019 | 1911.08251 | "remarkable gains on CIFAR-10, CIFAR-100 and STL-10 when used as a drop-in replacement" |
| G | Fang, 2022 | 2205.01397 | "the more diverse training distribution is the main cause for the robustness gains" |
| G | Taori, 2020 | 2007.00644 | "little to no transfer of robustness from current synthetic to natural distribution shift" |
| G | Tobin, 2017 | 1703.06907 | "the real world may appear to the model as just another variation" |
| G | Zhang, 2016 | 1611.03530 | "easily fit a random labeling of the training data" |
| G | Hendrycks, 2019 | 1906.12340 | "self-supervision can benefit robustness in a variety of ways" |
| G | Heinze-Deml, 2017 | 1710.11469 | "penalize the conditional variance of the prediction or the loss" |
| G | Kaushik, 2019 | 1909.12434 | "models trained on the combined data are less sensitive to this signal" |
| G | Arjovsky, 2019 | 1907.02893 | "estimate invariant correlations across multiple training distributions" |
| G | Brehmer, 2018 | 1805.12244 | "additional information, such as the joint likelihood ratio and the joint score" |
| G | Thulasidasan, 2019 | 1905.11001 | "DNNs trained with mixup are significantly better calibrated" |
| G | Maroñas, 2020 | 2003.09946 | "Mixup does not necessarily improve calibration" |
| G | Shanmugam, 2020 | 2011.11156 | "it can change many correct predictions into incorrect predictions" |
| G | Soviany, 2021 | 2101.10382 | "the necessity of finding a way to rank the samples from easy to hard" |

**Dropped (could not verify):**
- LensPINN: no arXiv record.
- Chatterjee & Koopmans 2018: the ID I had resolved to an unrelated paper.
- Lensformer and Cheeramvelil 2023 have no arXiv IDs (round 1). They are cited here only as context and are not
  citable.

**Licences (repository pages through the GitHub API, 2026-12-05):**

| Library | Licence |
|---|---|
| caustics | MIT |
| gigalens | MIT |
| herculens | MIT |
| PyAutoLens | MIT |
| lenstronomy | BSD-3-Clause |
| pyHalo | MIT (also in the installed package metadata) |
| paltas | MIT |
| escnn, e2cnn | BSD-style with no patent grant (Qualcomm), GitHub shows NOASSERTION |

**Scratch scripts** (not repo code): a temporary scratch folder (not kept)
- `raymap.py`: exactness, supersampling, float16 storage, `grid_sample` check.
- `interp.py`, `interp_l.py`: upsampling deflections.
- `compose.py`: LOS composition error.
- `t4.py`: timings.
