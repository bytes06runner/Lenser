# P2 maths primer: the equations behind the images and the metrics

For Srijeet. Each section gives the idea in plain words first, then the equation, then *why it matters
for Lenser*. The P2 notebook (`notebooks/P2_lenstronomy_tour.ipynb`) shows most of these on screen. No
project results here: only textbook relations. Symbols are listed once, at first use.

---

## 1. Lensing geometry

### 1.1 Light bends near mass

**Idea.** A light ray passing a mass M at closest distance b (the *impact parameter*) is bent towards it by
a small angle. **Equation** (general relativity, weak-field limit):

  α̂ = 4GM / (c² b)

G = gravitational constant, c = speed of light. Twice the Newtonian guess, which is one of the classic tests
of Einstein's theory. **Kid version:** the closer the marble rolls to the bowling ball, the more it curves.

### 1.2 The lens equation: where do we see the source?

**Idea.** Draw straight lines on the sky. The source is truly at angle **β**; we see its light arriving from
angle **θ**; the difference is the (scaled) bending **α**:

  **β = θ − α(θ)**

α(θ) = (D_LS / D_S) · α̂ is the *reduced* deflection (bending rescaled by distances, §1.3). Every image
simulator, including lenstronomy, *ray-traces*: for each pixel at θ it computes β = θ − α(θ) and asks how
bright the source is at β. Several θ can map to the same β: those are **multiple images**.

**Why it matters for Lenser:** substructure enters only through a small extra term in α. Everything we
want to detect is a small change in where light lands.

### 1.3 The Einstein radius, and which distances to use

For a point mass with the source exactly behind it (β = 0), every direction at the same angle works, so we
see a ring of angular radius

  θ_E = sqrt( (4GM / c²) · D_LS / (D_L · D_S) )

D_L = observer→lens, D_S = observer→source, D_LS = lens→source. In an expanding universe these must be
**angular-diameter distances** (distance defined so that *size = angle × distance*). Two traps:

- *Luminosity distance* D_lum (defined from brightness) is a different quantity: D_lum = (1+z)² · D_A. Using
  it for lensing makes θ_E wrong.
- D_LS is **not** D_S − D_L for angular-diameter distances. In a flat universe the comoving distances
  subtract instead: D_LS = (χ_S − χ_L) / (1 + z_S), where χ is the comoving distance.

**Why it matters:** DeepLenseSim uses luminosity distances and D_S − D_L
(`docs/research/P2_findings.md` §2; numbers in `docs/generated/P2_evidence.md` E4). Also note θ_E ∝ √M:
doubling the mass widens the ring by √2, not 2 (notebook image 5).

Caveat: treating the *whole* halo mass as a point mass is a simplification. For an extended lens, what
sets θ_E is the mass *inside* the ring, which is less than the total halo mass.

### 1.4 The singular isothermal sphere (SIS) and its elliptical cousin (SIE)

**Idea.** Galaxy mass falls off with radius roughly like 1/r² in density (*isothermal*). Then the bending
angle has the same size θ_E at every radius, pointing at the centre. The lens equation in 1-D becomes
β = θ − θ_E·sign(θ), so a source at offset β < θ_E makes two images at

  θ₊ = β + θ_E  and  θ₋ = β − θ_E (on the other side, distance θ_E − β from the centre).

θ_E for an SIS is set by the stars' velocity spread σ: θ_E = 4π (σ/c)² · D_LS / D_S. The **SIE** adds
an axis ratio q (ellipticity), giving four images (a *quad*) for sources near the centre.

### 1.5 Convergence, shear and magnification

Two numbers describe how a small patch of the source is distorted:

- **convergence κ** = Σ / Σ_cr: surface mass density in units of the *critical* density
  Σ_cr = c² D_S / (4πG · D_L · D_LS). Where κ ≳ 1 the lens is *strong* (multiple images possible).
  κ makes the patch bigger in all directions.
- **shear γ = (γ₁, γ₂)**: stretches the patch in one direction and squeezes it in the other.

The local mapping is the Jacobian A = ∂β/∂θ = [[1 − κ − γ₁, −γ₂], [−γ₂, 1 − κ + γ₁]], and the
**magnification** is μ = 1 / det A = 1 / ((1 − κ)² − |γ|²). Near det A = 0 (the *critical curve*,
roughly the Einstein ring) μ becomes very large. That is why lensed arcs are bright and why they are the
most sensitive place for small perturbations.

### 1.6 Ellipticity and external shear in lenstronomy

lenstronomy writes an ellipse with axis ratio q and angle φ as e₁ = ((1−q)/(1+q))·cos 2φ, e₂ = ((1−q)/(1+q))·sin 2φ.
*External shear* (γ₁, γ₂) represents mass outside the lens (neighbouring galaxies, large-scale structure)
that stretches the whole image. DeepLenseSim fixes both for Models I-III, so all its lenses have one shape.

---

## 2. From sky to pixels

### 2.1 PSF: the telescope's blur

The observed image is the true image **convolved** with the point spread function (PSF):
I_obs(x) = ∫ PSF(x − x′) · I_true(x′) dx′. For a Gaussian PSF the width is quoted as FWHM (full width at
half maximum); FWHM = 2√(2 ln 2) · σ ≈ 2.355 σ. **Why it matters:** a subhalo's effect on the arc is a
feature a few hundredths of an arcsecond across. A PSF wider than that averages it away (notebook image 8).

### 2.2 Noise

- **Photon (shot) noise:** the number of photons N collected in a pixel is random with a Poisson distribution;
  its variance equals its mean (Var N = E N). Bright pixels are noisier in absolute terms, but cleaner in
  relative terms (relative noise ∝ 1/√N).
- **Background:** sky glow and the camera's read noise, usually modelled as Gaussian with a fixed σ_bkg.
- **SNR** of a feature: signal summed over its pixels divided by the noise standard deviation of that sum.
  **Why it matters:** what limits detection is the *substructure residual* compared with the noise, not the
  brightness of the whole arc (notebook image 9).

### 2.3 Pixels and sampling

Pixels average the light over their area. Details smaller than about two pixels cannot be represented
(the *Nyquist* idea). A PSF narrower than two pixels is *undersampled*. Changing the pixel scale (Model I's
fine pixels vs Euclid-like coarse pixels) is itself a distribution shift (notebook image 10).

---

## 3. Dark-matter substructure

### 3.1 The subhalo mass function and how to sample it

**Idea.** In cold dark matter, a halo contains many small clumps. Their number per unit mass follows a power law:

  dN/dm ∝ m^β, with β ≈ −1.9 for CDM.

**Sampling it (inverse-CDF method).** For m between m_lo and m_hi, the cumulative distribution is
F(m) = (m^(β+1) − m_lo^(β+1)) / (m_hi^(β+1) − m_lo^(β+1)). Set F(m) = u with u uniform on [0, 1] and solve:

  m = ( m_lo^(β+1) + u · (m_hi^(β+1) − m_lo^(β+1)) )^(1/(β+1))

This is exactly DeepLenseSim's sampler (`scripts/p2_source_check.py: sample_power_law` re-implements it
and a test checks its median against this formula).

**Where the mass sits.** Mass per logarithmic interval goes like m · dN/d(ln m) ∝ m^(β+2). For β = −1.9
it rises only slowly with m (∝ m^0.1): small and large clumps carry similar total mass, but small ones vastly
outnumber large ones. For β = −0.9 (DeepLenseSim's code) it rises like m^1.1: the few heaviest clumps
dominate. Heavy clumps make much larger dents. Hence finding H3 in `docs/research/P2_findings.md`.

### 3.2 How big is one subhalo's effect?

A point-mass subhalo of mass m has its own Einstein radius θ_E,sub = θ_E,main · √(m / M). Light passing at
distance r from it is shifted by about θ_E,sub² / r. Because θ_E,sub ∝ √m, a 100× lighter clump has a 10×
smaller Einstein radius and a 100× smaller shift. Real subhalos are extended (NFW or truncated NFW
profiles), which makes them *weaker* lenses than point masses of the same total mass. Point masses (Models I-III)
are therefore an optimistic model of detectability.

### 3.3 Axion-like (wave) dark matter and vortices

If dark matter is an ultra-light particle of mass m_a, quantum effects appear on the scale of its
**de Broglie wavelength** λ_dB = h / (m_a · v), with h = Planck's constant and v = typical speed in the halo.
For ultra-light masses (around 10⁻²² eV) this wavelength is of galactic size, so dark matter behaves like a wave:
it makes interference *granules* and, if it is a superfluid and rotating, **vortices** (in the physical picture,
thin lines where the density drops, like the core of a whirlpool). DeepLenseSim Models I-III do *not* model that
profile: they draw a vortex as a line of extra positive point masses whose length scales as 1/m_a. It is a
convenient stand-in that gives a line-shaped perturbation, not a physical vortex profile. Model IV uses pyHalo's ULDM (ultra-light dark matter) model instead.

### 3.4 Line-of-sight halos (interlopers)

Clumps anywhere between us and the source also bend light. With several deflectors at different distances,
the lens equation becomes **multi-plane**: the ray is bent at each plane in turn. Its position on plane j is
θ_j = θ_1 − Σ_{i<j} (D_{ij} / D_j) · α̂_i(θ_i), where θ_1 is the observed direction, α̂_i is the bending at
plane i (evaluated where the ray actually crosses it), D_j is the distance to plane j and D_{ij} from plane i to j. pyHalo generates such halo populations, and
lenstronomy ray-traces them. Planned for rung R3.

---

## 4. Classifier confidence, calibration and abstention

### 4.1 Softmax confidence

A classifier outputs scores (logits) z = (z₁, z₂, z₃). Softmax turns them into probabilities
p_k = exp(z_k) / Σ_j exp(z_j). The prediction is ŷ = argmax_k p_k and its **confidence** is p̂ = max_k p_k.

### 4.2 Proper scoring rules: NLL and Brier

A *proper* scoring rule is one you cannot beat by lying about your probabilities. The two we use:

- **Negative log-likelihood (NLL)** = −(1/n) Σ_i log p_{i, y_i}: harsh on confident mistakes.
- **Brier score** = (1/n) Σ_i Σ_k (p_ik − 1[y_i = k])²: squared error of the probability vector.

Both need no binning, which makes them robust companions to ECE. The Brier score splits into
reliability (calibration) − resolution (how much predictions differ from the base rate) + uncertainty (of the data).

### 4.3 Calibration and ECE

**Perfect calibration:** among all images where the model says 80%, it is right 80% of the time:
P(Y = ŷ | p̂ = p) = p for all p. **Expected calibration error (binned):** sort predictions into M bins by
confidence; in each bin b compare accuracy acc(b) with average confidence conf(b):

  ECE = Σ_b (|b| / n) · |acc(b) − conf(b)|

**Caveats:** ECE depends on M and on equal-width vs equal-mass bins, and it is biased upwards for small n
(even a perfectly calibrated model shows ECE > 0 from noise). So the pre-registration must fix the estimator,
the number of bins and the sample size before results exist. *Classwise* ECE does the same per class
(important with three classes: overall ECE can hide one badly calibrated class).

### 4.4 Temperature scaling

Replace z by z / T before the softmax, with one number T > 0 fitted to minimise NLL on **in-distribution
validation** data. T > 1 softens overconfident predictions. Because dividing all logits by T keeps their order,
**the predicted class and the accuracy do not change**: only the confidence does. So temperature scaling cannot
repair errors caused by a shift. Under shift, the right T is usually different (the shifted model is typically
more overconfident), which is why we expect T fitted on clean data to under-correct on shifted rungs (P6 question).

### 4.5 Selective prediction (abstention)

Let the model answer only when p̂ ≥ τ. **Coverage** c(τ) = fraction answered; **selective risk**
r(τ) = error rate among answered images. Sweeping τ gives the **risk-coverage curve**. The area under it
(AURC) is the common summary. Traub et al. (2024, to be verified via scripted search) argue for AUGRC, the
average rate of *undetected* failures, i.e. wrong *and* answered. A useful model's risk falls quickly as coverage
drops. A model that is confidently wrong on shifted data keeps high risk even at low coverage. That is the failure
our study looks for.

### 4.6 Kinds of distribution shift, and shortcuts

- **Covariate shift:** the images look different (p(x) changes) but the rule from image to class stays the same.
  Our ladder rungs (blur, noise, real sources, interlopers) are mostly this kind.
- **Label shift:** class frequencies change (p(y)), e.g. a survey with few vortex lenses.
- **Concept shift:** the rule itself changes (p(y | x)).
- **Shortcut learning:** the model uses an easy cue that happens to separate the classes in training but is not the
  real signal. Example candidate: the ring-size cue (finding H2). Shortcuts are exactly where accuracy *and*
  honesty can collapse together when the shift removes the cue.

### 4.7 Ensembles and domain adaptation (the P6 fixes)

- **Deep ensemble:** train K networks from different random starts and average their probability vectors.
  Where they disagree, the average is less confident, which usually improves calibration under shift.
- **Domain adaptation (e.g. DANN):** train a feature extractor so that a second network (the *domain
  discriminator*) cannot tell training images from unlabelled target images. A *gradient-reversal* layer turns
  this into a min-max game. It uses unlabelled shifted images, so the pre-registration must say which ones it may see.

### 4.8 Why accuracy alone is not enough

Two models with the same 90% accuracy can differ completely: one says 90% sure on every image (calibrated);
the other says 99.9% sure on every image (overconfident), and its 10% of mistakes come with near-certainty. For a
survey that selects lenses for expensive follow-up, the second model is worse. Accuracy cannot see the difference.
NLL, ECE and risk-coverage can.

### 4.9 Statistics we will need

- **Binomial standard error** of an accuracy p measured on n images: sqrt(p(1−p)/n). A 95% interval is roughly
  ± 2 SE. Halving the interval needs 4× the images. This sets test-set sizes in P4.
- **Bootstrap:** resample the test images with replacement many times, recompute the metric each time, and
  take the 2.5th and 97.5th percentiles as the interval. *Paired* bootstrap: resample the same images for two
  models and look at the *difference*.
- **McNemar's test** (two models, same images): count b = images A gets right and B wrong, c = the reverse.
  Under "no difference", b and c are equally likely: use the exact binomial test on b out of b + c
  (or χ² = (|b − c| − 1)² / (b + c) for large counts). Images both get right or both get wrong carry no information.
- **Multiple comparisons:** many rungs × models × metrics means some "significant" results by luck. The Holm
  correction (sort p-values; compare the k-th smallest with α / (m − k + 1)) controls this. The pre-registration
  must say which comparisons are primary.
