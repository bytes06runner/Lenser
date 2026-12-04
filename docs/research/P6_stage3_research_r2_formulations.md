> Research note, round 2 (D-160), written by a research sub-agent on 2026-12-05 and reviewed before use. Sources were checked by the agent through the arXiv API, but NONE may be cited in `docs/related_work.md` or the paper until it passes `scripts/lit_search.py`, `scripts/make_bib.py` and `make verify-bib-online` (rule 5). Timings and error figures in it come from scratch scripts, not committed results; they guide design only and never reach the paper.

# Stage 3, research round 2: mathematical and statistical formulations

Research note, 2026-12-05. Input to the stage-3 proposal (`docs/research/P6_stage3_plan.md`, D-158). Literature and
reasoning only; nothing here is built or run. Round 1 (`docs/research/P6_stage3_research.md`) is not repeated; where
a round-1 item comes up again, this note adds only the new formal argument.

Rules followed:
- Every paper below was opened through the arXiv API (`export.arxiv.org/api/query?id_list=...`) on 2026-12-05. Each
  quote is copied word for word from the abstract and is under 15 words. Two IDs I tried resolved to unrelated
  papers and were dropped. One journal paper (Gneiting and Raftery on proper scoring rules) resolved on Crossref
  but has no abstract there, so it is not used.
- None of these may be cited in `docs/related_work.md` or the paper until they enter through
  `scripts/lit_search.py`, `scripts/make_bib.py` and `make verify-bib-online` (rule 5).
- Tags: [L] strong-lensing evidence, [A] other astronomy, [P] particle physics, [G] general ML only,
  [M] mathematical argument (given in full here).
- GPU costs are relative to the measured 1.25 T4-hours per ResNet-18 seed (90k images x 50 epochs). They are
  projections, not results.

---

## 0. The one equation the rest depends on [M]

### Notation

- Class y in {no_sub, cdm, axion}.
- Nuisance nu, split in two:
  - **nu_o (observed)**: things the survey knows for each image. PSF width and shape, noise level, pixel scale,
    instrument.
  - **nu_l (latent)**: things nobody measures. Source morphology, main-lens mass, multipoles and shear,
    line-of-sight (LOS) halos, and the subhalo-population settings inside a class (normalisation Sigma_sub, slope,
    minimum mass, vortex settings).
- Simulator: x ~ p(x | y, nu). Training prior pi_tr(nu), test prior pi_te(nu), with pi(nu) independent of y (the
  plan already enforces this for sources and LOS).
- Importance weight w(nu) = pi_te(nu) / pi_tr(nu).

### What the Bayes-optimal classifier is, and why it changes with the nuisance prior

Under a nuisance prior pi, the best possible classifier is the Bayes posterior:

    p_pi(y | x) ∝ pi(y) · L_pi(x | y),    L_pi(x | y) = ∫ p(x | y, nu) pi(nu) dnu.

Substitute pi_te = w · pi_tr:

    L_te(x | y) = L_tr(x | y) · E_{pi_tr(nu | x, y)}[ w(nu) ]

so the log-odds between two classes move by

    Δ_{y,y'}(x) = log E_{nu | x, y}[w] − log E_{nu | x, y'}[w].        (★)

The expectations are over the training-prior posterior of the nuisance given the image AND a hypothesised class.
Equation (★) separates three cases. These three cases are the whole diagnosis of stage 2 in formal terms.

**Case A: the nuisance can be read from the image the same way under every class.** Example: the PSF width can be
read from the arc's sharpness whatever the class. Then nu | x, y does not depend on y, the two expectations in (★)
are equal, and Δ = 0. **A prior shift in this kind of nuisance does not change the Bayes posterior at all**, as long
as the test value lies inside the training support. Any failure on such a rung is a learning failure (an
*amortisation gap*: the network is not Bayes-optimal there), not a prior effect.

- Stage-2 evidence (`docs/generated/P6_diagnosis.md`, post hoc): on F1_psf_0.6, which M5's training covered, M5
  reaches accuracy 0.385, while K1, trained on that condition only, reaches 0.910. The information is there and the
  prior covered it, so the gap is amortisation. That points at **sample allocation and objective** (sections 3
  and 5), not at more randomisation.

**Case B: the nuisance is confounded with the class.** Example: clumps in the source mimic subhalos. Under a
training prior with only smooth Sersic sources, clumpy features in an image can be explained only by y = cdm.
pi_tr(nu | x, no_sub) then puts its mass on strange lens configurations, and E[w] differs hugely between classes.

- The Bayes posterior under the *test* prior is ambiguous, while the network trained under pi_tr is confidently
  "cdm". That is not miscalibration relative to the training world. It is a **wrong prior (concept shift in
  p(y|x))**.
- No post-hoc map that sees only the network output can undo it, because (★) depends on x through the nuisance
  posterior, not through the logits. Temperature scaling cannot flip the sign of a log-odds.
- This is the formal reason stage-2 temperature scaling, Laplace and pooling could not fix F4, N1 and R4. M5 made
  0.548 of its F4 errors confidently.

**Case C: the test nuisance lies outside the training support.** Then w is unbounded, L_tr(x | y) is about 0 for
the test images, and the network is extrapolating. Nothing in (★) constrains it. This is the held-out regime of the
v3 verdict (H-src, H-dm, H-lens, H-vortex). **No theorem gives guarantees there** (section 4). The only levers are:
1. make the training support larger, so the case turns into A or B;
2. make the network know it is off-support (section 6).

### Conditioning on what is observed

    p(y | x, nu_o) ∝ pi(y) ∫ p(x | y, nu_o, nu_l) pi(nu_l | nu_o) dnu_l

does not contain pi(nu_o) at all. So a classifier that takes nu_o as input (FiLM, round 1) turns every shift in
observed conditions into **pure covariate shift in (x, nu_o) with an exactly known density ratio** w(nu_o). We
control the simulator and we read nu_o, so w is known in closed form. Section 4 uses this.

What remains prior-dependent is pi(nu_l), the latent physics. The robustness problem therefore has two parts:
- **observed nuisance**: an approximation and support problem;
- **latent nuisance**: a prior-choice problem, solved best by a least-favourable or robust-Bayes prior
  (section 5).

### What the registered metric allows

Per-image 3-class Brier. A uniform prediction scores 2/3 on every image. A confident wrong answer scores 2.

The "fixes" bar is worst-class Brier < 0.60 (preregistration_v2, a skill of 0.10 over uniform). So **a model that
honestly says "I don't know" (uniform) on a rung can never "fix" it**. It moves from about 2.0 to 0.667, which
counts as "helps". Fixing needs real discrimination.

Consequence for planning:
- **Honesty methods** (hedging, abstention, conformal sets) serve the paper's title question. They cannot move the
  "fixes" count.
- Only **coverage and allocation methods** move the count.
- Every recommendation below says which of the two it serves.

---

## 1. Simulation-based inference (SBI) instead of, or on top of, 3-class classification

### What it is

SBI trains a network on simulator draws to approximate a posterior p(theta | x):
- NPE: neural posterior estimation, a density estimator;
- NRE: neural ratio estimation, a classifier that estimates p(x | theta) / p(x);
- TMNRE: truncated marginal NRE, which re-simulates in a region around one observation;
- hierarchical inference: combines many lenses to constrain population parameters.

### Math

When theta is a discrete model index (our three classes), the cross-entropy classifier trained on
(y ~ pi(y), nu ~ pi(nu), x ~ simulator) **is** amortised NPE for theta = y. The classifier's minimiser is
p_pi(y | x), the posterior model probability. Its logit differences are log Bayes factors plus log prior odds.

- Jeffrey and Wandelt, and Radev et al., build Bayesian model comparison on exactly this identity.
- Cranmer et al. show calibrated classifiers estimate likelihood ratios.

**Switching the 3-class head to "SBI" changes the vocabulary, not the estimator.** It inherits the same
robustness problems. Filipp et al. show NRE and NPE in lensing break under small nuisance shifts. Hermans et al. find
every SBI algorithm can be overconfident.

What SBI actually adds:

1. **Coverage checks.** For a discrete posterior, expected coverage of highest-posterior sets is a coarse
   reliability diagram, so SBC and TARP add nothing to classwise calibration for the 3-class head. They are
   informative for **continuous** targets. Local versions (LCT; L-C2ST) test calibration *at a given x or nu_o*,
   which is the right granularity for "does the model know when it is wrong".
2. **Nested hypotheses.** no_sub is cdm with Sigma_sub = 0, the boundary of the cdm family. A spike-and-slab prior
   (point mass at 0 plus a slab over Sigma_sub > 0) gives p(no_sub | x) = P(Sigma_sub = 0 | x). This formulation
   shows something the labels hide: **the cdm-vs-no_sub boundary depends on the within-class prior p(Sigma_sub |
   cdm)** (the usual sensitivity of Bayes factors to within-model priors).
   - If training draws Sigma_sub down to near zero, the two classes overlap and some error cannot be removed.
   - If the test CDM populations are weaker than the training ones, the "right" Bayes answer is no_sub. That is a
     label-semantics shift, not a classifier failure.
   - This matters for H-dm. The plan tests normalisation *above* the training range (the easy direction); a
     below-range test would be partly mislabelled by construction.
3. **Population-level inference** (Brehmer; Wagner-Carena 2022 and 2024; Anau Montel; Coogan). This is what
   astronomers ultimately want, and it combines many lenses. Wagner-Carena (2020) shows a hierarchical
   step **removes the training-prior bias** for parameters inside the support. That is exactly the correction in
   (★), estimated from the population. It is a different paper (population constraints, not per-image honesty),
   so it belongs in `docs/later.md`.
4. **Using the simulator's latent truth as extra supervision** ("gold mining", Brehmer et al. 2018). The joint
   score or ratio is available because the simulator knows the subhalos. For us the cheap form is an
   **auxiliary regression head** predicting Sigma_sub (log), LOS amplitude, source clump count and PSF FWHM from
   the shared features. Section 7a gives a stronger form of the same idea.

### Evidence

- [L] Brehmer 2019; Wagner-Carena 2020, 2022, 2024; Anau Montel 2022; Coogan 2020, 2022; Filipp 2024; Varma 2020.
- [G] Hermans 2021; Delaunoy 2022; Talts 2018; Lemos 2023; Zhao 2021; Linhart 2023; Falkiewicz 2023; Jeffrey 2023
  (with a weak-lensing application, so [A]); Radev 2020; Cranmer 2015; Papamakarios 2016; Miller 2021.

### Applied to our setup

- **Do not replace** the 3-class head.
- **Optionally add** a Gaussian (or 8-component mixture) NPE head on log Sigma_sub (cdm images only, masked
  elsewhere), loss weight 0.2.
- Pre-register **expected coverage of that head** (68% and 95% intervals) per v3 rung as a *secondary honesty
  metric*. Under-coverage on a rung is a quantitative "the model is wrong and does not know it" signal that does
  not depend on the 0.60 bar.
- TMNRE and sequential NPE need one target observation to focus on. They do not fit a sealed per-image ladder.
  Not recommended here.

### Expected effect on the held-out verdict

About none on the "fixes" count. The 3-class posterior is the same object. It gives a sharper honesty measurement.
The auxiliary head may help feature learning slightly (weak, untested here).

### Cost

- GPU: under 3% extra (one small head).
- CPU: storing Sigma_sub per image, already known to the simulator.
- Coverage tests: CPU minutes.

### Risks

- Coverage of a continuous head under shift is a new pre-registered metric, so it needs its own decision rule
  (e.g. "under-covers if the 95%-interval coverage is below 0.85 with a binomial bound").
- The H-dm label-semantics issue must be written into the pre-registration whatever is chosen.

---

## 2. Nuisance-invariant learning from particle physics

### What it is

- **Learning to pivot (Louppe et al.):** an adversary tries to predict the nuisance from the classifier output.
  The classifier is penalised until its output distribution does not depend on the nuisance.
- **DisCo (Kasieczka and Shih):** the same goal through a distance-correlation penalty, with no adversary.
- **Parameterised classifiers (Baldi et al.):** feed the parameter as an input and train across its range. The
  network interpolates between parameter values.
- **Uncertainty-aware classifiers (Ghosh et al.):** condition on the nuisance instead of removing it.
- FiLM (round 1) is a parameterised classifier with a particular way of injecting the parameter.

### A formal argument: pivoting is incompatible with honest posteriors when information varies [M]

Call a classifier f *class-conditionally pivotal* if the law of f(X) given (Y = y, nu) does not depend on nu (the
DisCo or pivot target applied within each class). Then for any decision rule built on f, the class-conditional
error rates are the same at every nu. So accuracy at the clean condition equals accuracy at the worst condition in
the training support.

The Bayes accuracy is strictly higher on clean images (stage 2: K1 reaches 0.91 at PSF 0.6, and M0 reaches 0.984 on
R0). So a pivotal classifier must **throw away clean information**.

The same holds for calibration. If f is also calibrated within each nu, its expected Brier is the same for every nu,
which is impossible when the Bayes risk varies with nu.

**This is a mechanism for M5's clean-accuracy loss.** Any training pressure towards invariance across observing
conditions pushes towards a pivot. That includes:
- the symmetric clean/shifted consistency loss in plan change 5 (AugMix-style JSD lets gradients pull the clean
  prediction towards the degraded one);
- adversarial or DisCo decorrelation;
- V-REx (section 3).

### When nuisance is known vs unknown

1. **nu_o observed.** Condition on it (section 0: the prior drops out exactly). Decorrelation is unnecessary and
   costs power. Evidence [P]: Ghosh et al. find the nuisance-aware classifier beats invariant ones. The parameterised
   classifier interpolates *within* the parameter range (Baldi), so a held-out instrument whose PSF FWHM, pixel scale
   and noise lie inside the training ranges is an **interpolation** problem for a parameterised classifier.
   - **Recommendation:** replace the discrete instrument bank with a **continuous instrument family**: pixel scale
     uniform on [0.03, 0.15] arcsec/px; PSF FWHM log-uniform covering 1.5-4 pixels at each scale; PSF ellipticity up
     to 0.1; a few PSF profile families (Moffat beta in [2, 5], Airy-like); noise log-uniform. Choose the ranges so
     the H-inst instrument's (pixel scale, FWHM, noise) lies strictly inside them, and pre-register that check.
2. **nu_l unknown but its range is modelled** (sources, lens, LOS, population). It must be *marginalised*. The prior
   matters (★), and the right choice is a least-favourable prior (section 5). Pivoting on nu_l is justified only if
   the information content does not depend on nu_l. It does: source complexity changes detectability (Hughes 2024
   in round 1). So no.
3. **nu_l unmodelled** (outside the simulator). No training objective addresses it. Only off-support detection and
   prior-diverse disagreement can (section 6).

Invariance is right only for **information-preserving** transformations: rotations and flips of the whole scene,
global flux scaling, sub-pixel shifts. Those belong in augmentation or equivariance, not in a pivot penalty.
CoRe (Heinze-Deml and Meinshausen) and ReLIC penalise prediction variance across "style" changes of the same
object. They are valid for these transformations and **invalid for noise, PSF and pixel-grid changes**, by the
argument above.

### Evidence

- [P] Louppe 2016; Shimmin 2017; Kasieczka 2020; Baldi 2016; Ghosh 2021; de Castro 2018 (INFERNO, which optimises
  a summary for population inference with nuisances; not per-image).
- [G] Ganin 2015 (DANN, the domain-label version); Heinze-Deml 2017; Mitrovic 2020.

### Expected effect on the held-out verdict

- Pivot or DisCo: **negative for R0**, roughly neutral elsewhere. Do not use.
- Continuous parameterised instruments: a plausible step change on **H-inst**, which becomes interpolation, and on
  covered instrument rungs. The F7_euclid_vis failure in stage 2 (M5 confident on 0.647 of its errors) is the target.

### Cost

- GPU: 0 extra (FiLM is already in the plan).
- CPU rendering: about the same as a bank. Resampling per image is already needed.

### Risks

- If the held-out instrument's noise is non-Gaussian or correlated, interpolation in (FWHM, scale, sigma) is not
  enough. Add a correlated-noise parameter (noise power-spectrum slope) to nu_o.
- A continuous family weakens the claim "a real instrument never seen". State honestly that H-inst tests
  interpolation to an unseen *named* instrument inside the training hull.

---

## 3. Distributionally robust objectives, worst-group losses, IRM and V-REx, and training on the metric

### What they are

- **Group DRO (Sagawa et al.):** minimise the worst group's loss over predefined groups, using online weights on
  groups.
- **f-divergence or CVaR DRO (Duchi and Namkoong):** reweight individual examples adversarially.
- **IRM (Arjovsky et al.):** learn features whose optimal classifier is the same in every environment.
- **V-REx (Krueger et al.):** penalise the variance of risks across environments.
- **Minimax regret (MRO, Agarwal and Zhang):** worst-case *excess* risk instead of worst-case risk.
- **Agnostic federated learning (Mohri et al.):** minimax over all mixtures of client distributions.

### Math [M]

**(a) Group DRO over simulator worlds is the computable least-favourable prior.** Let the groups g be sub-priors
of the simulator (class x source family x condition tier) with distributions P_g. Then

    max_{λ ∈ Δ} Σ_g λ_g R_g(f) = max over the convex hull of {P_g} of the risk of f.

For a proper loss, min_f max_λ = max_λ min_f (the Grünwald-Dawid minimax duality), so the solution is the **Bayes
posterior under the least-favourable mixture λ\***: the mixture with the largest Bayes risk. Group DRO is a
stochastic algorithm for exactly that saddle point (and Mohri et al.'s mixture formulation is the same object).
So group DRO = "train under the hardest plausible world in the hull", which is section 5's minimax prior made
operational.

**(b) The registered metric has a closed-form optimal post-processing.** Worst-class Brier =
max_y R_y(q) = max over class priors λ of Σ λ_y R_y(q). By the same duality, the minimax predictor is the posterior
under the least-favourable *class* prior λ\*:

    q*(y | x) ∝ (λ*_y / π_y) · p_π(y | x),   i.e. a per-class logit bias b_y = log(λ*_y / π_y).

With an interior saddle, λ\* equalises the class risks. So **two free numbers** (b_cdm, b_axion; b_no_sub = 0) are
the exact Bayes answer to "minimise worst-class Brier" for a given world. It is cheap, and it is aligned with the
registered score (section 7c gives the recipe).

**(c) Example-level DRO collapses.** Hu et al. prove that f-divergence DRO over individual examples, for
classification losses, just returns the classifier that fits the training distribution. Use *group-structured*
DRO with groups from simulator labels, not CVaR on examples.

**(d) Overparameterisation.** Sagawa et al.: if the network drives every group's training loss to about 0, group
DRO equals ERM. It needs strong L2 or early stopping. In our case the noisy groups keep a non-zero loss (noise is
irreducible), so DRO has something to act on. But a group whose information is truly gone keeps a high loss
*forever* and would absorb all the weight. Hence the regret form (MRO): weight by R_g − b_g, where b_g is the
best achievable risk for that group, or cap the weights.

**(e) IRM and V-REx.** Rosenfeld et al. show IRM fails off the training distribution unless test data are close
to training, and Gulrajani and Lopez-Paz find ERM matches all domain-generalisation algorithms when carefully tuned.
V-REx *equalises* risks across environments. By the pivot argument in section 2, equalising risk across observing
conditions with different information content forces the clean risk up. **Both are rejected here.**

**(f) Proper score as training loss.**
- Brier and cross-entropy (CE) are both strictly proper, so with infinite data and capacity both converge to the
  Bayes posterior. The difference is finite-sample.
- CE is unbounded. Its gradient on hard or ambiguous training images keeps growing, which encourages memorisation
  and overconfidence.
- Brier's loss is bounded (at most 2 per image). Square loss is competitive with CE (Hui and Belkin), and focal
  loss improves calibration (Mukhoti et al.).
- Training on CE + Brier makes the training objective match the registered score. Expected gain: modest, mainly
  fewer confident errors near decision boundaries.

### Evidence

- [G] Sagawa 2019; Duchi 2018; Hu 2016; Mohri 2019; Agarwal 2022; Arjovsky 2019; Krueger 2020; Rosenfeld 2020;
  Gulrajani 2020; Kirichenko 2022 (last-layer retraining as a cheap alternative); Mukhoti 2020; Hui 2020.
- [M] above. No lensing paper uses group DRO or worst-class objectives (I found none).

### Applied to our setup (recipe in section 9)

- 27 groups = class (3) x source family (real / multi-clump / Sersic) x condition tier (clean R0-like / moderate /
  severe, set by S/N and PSF-to-pixel ratio). About 3.3k images per group at 90k.
- Stratified batches with fixed composition (keep the plan's 30% clean). Exponentiated-gradient group weights on
  the loss.
- The DRO weights move *loss* emphasis, not sampling, so the clean fraction is kept.

### Expected effect on the held-out verdict

- Directly targets the amortisation gap of Case A. Covered rungs: likely large, given the 0.385 vs 0.910 gap.
- Held-out groups: moderate, through better features on hard conditions and sources.
- R0: neutral to slightly negative. Clean images have the lowest loss and get the smallest weight; the floor on
  λ_g and the fixed 30% sampling protect it.

### Cost

- GPU: under 5% extra (group loss bookkeeping).
- To *attribute* the effect, an ablation "M7 with ERM weights" at 3 seeds costs about 3.9 T4-h.

### Risks

- Group DRO without strong regularisation reverts to ERM. Use early stopping on worst-group training-side
  validation Brier.
- Group definitions are a design choice: pre-register them.
- Information-dead groups need the weight cap.

---

## 4. Calibration theory under covariate vs concept shift; conformal prediction with known shift

### What is provably achievable [M]

1. **Within the support, conditioned on nu_o.** By section 0, a shift in observed conditions is covariate shift
   in (x, nu_o) with known w(nu_o) = pi_te(nu_o)/pi_tr(nu_o). Then:
   - weighted conformal prediction (Tibshirani et al.) gives finite-sample coverage with the *exact* weights,
     because we know both priors;
   - importance-weighted calibration (Park et al. 2020) fits a temperature for a *named target survey's*
     distribution of seeing and noise without any test labels;
   - group-conditional conformal (Mondrian; Vovk; Gibbs et al.) gives coverage for every condition bin at once;
   - Gibbs et al. read conditional coverage as coverage **over a class of covariate shifts**: with a basis of
     functions of nu_o, coverage holds at the same time for *every* reweighting of observing conditions in that
     linear class;
   - multicalibration (Hébert-Johnson et al.) is the probabilistic analogue: calibrated on every subgroup
     definable from (nu_o, score).
   - **This is a real, nearly free guarantee for the covered observing-condition rungs and for H-inst if it lies
     inside the hull.**
2. **Concept shift (Case B).** p(y | x, nu_o) itself changes, because the latent prior changed. No method that uses
   only labelled training data and x can recover the test posterior: (★) depends on the unknown w(nu_l). Calibration
   cannot be "provably achieved". It can only be *made robust* by choosing the training prior well (section 5).
3. **Off-support (Case C).** Weighted conformal needs w < ∞, so it does not apply. Barber et al. show exact
   conditional guarantees are impossible without assumptions. Garg et al. prove that estimating accuracy under
   arbitrary shift is as hard as finding the optimal predictor. **For held-out families, no distribution-free
   guarantee exists.** The paper should say so plainly and treat held-out honesty as an empirical question.

### Label shift (side note)

The ladder is class-balanced, so label-shift methods (BBSE; EM with bias-corrected calibration, Alexandari et al.)
do not matter for v3. They will matter for any real-survey application, where class fractions are unknown.
Record this in `docs/later.md`.

### Evidence

[G] Tibshirani 2019; Park 2020 and 2021; Vovk 2012; Gibbs 2023; Barber 2019; Hébert-Johnson 2017; Garg 2022;
Alexandari 2019. No lensing paper found.

### Applied to our setup

1. Fit per-bin temperatures and conformal thresholds on training-simulator validation data reweighted by w(nu_o)
   for each pre-registered target condition distribution (e.g. Euclid-like seeing and noise).
2. Add an exact **metadata-support gate**: if nu_o of a test image lies outside the convex hull (or the 99.5%
   quantile box) of the training nu_o, flag it as off-support with no calibration guarantee. This check is exact
   and *cannot saturate the way feature-distance abstention did*: it fires only on observed-condition novelty,
   never on unseen latent physics.

### Expected effect on the held-out verdict

- None on the Brier "fixes" count (sets and gates do not change probabilities).
- Positive on the honesty story: guaranteed coverage on covered and interpolated observing conditions, and an
  explicit "no guarantee" label elsewhere.

### Cost

About 0 GPU. CPU minutes.

### Risks

- Weighted conformal guarantees are marginal over the reweighted population, not per image.
- The gate depends on the claimed metadata being right. Plan change 4 already trains with metadata errors; keep the
  gate's box wider than the error.

---

## 5. Bayes-optimal view: which training prior minimises worst-case risk

### Math [M]

Let Γ be the set of test priors we consider plausible: a convex set of mixtures over source families, LOS
amplitudes, multipole ranges, observing conditions and the clean point. The learner picks a predictor q, nature
picks π in Γ, and the risk R(q, π) = E_π[S(q(x), y)] uses a proper score S.

- R is convex in q and linear in π.
- By the minimax duality (Grünwald and Dawid; the redundancy-capacity theorem for log loss):

      min_q max_{π∈Γ} R(q, π) = max_{π∈Γ} H_S(π),

  where H_S(π) is the Bayes risk (generalised entropy) under π.
- The robust predictor is the Bayes posterior under the **least-favourable prior** π\* = argmax H_S: **the
  plausible world in which the classification is hardest.**

Implications for designing the randomisation distribution:

1. **Observed nuisances (nu_o, conditioned on):** the prior does not change the target function (section 0). It
   only decides where the network spends capacity and samples.
   - The right rule is minimax *regret* across condition bins (Agarwal and Zhang): oversample or upweight bins
     where the network falls furthest short of the best achievable.
   - Broad log-uniform is a reasonable support, but its *weights* should come from group DRO, not be fixed.
   - The clean spike costs nothing in the Bayes limit (the target at nu_o = clean is fixed). M5's clean loss was
     an allocation failure (1.6% clean). Keep the plan's 30% clean.
2. **Latent nuisances (nu_l, marginalised):** the prior changes the target. The minimax answer is: put weight on
   the hardest plausible sub-worlds, e.g. clumpy sources that mimic subhalos, strong multipoles, high LOS amplitude.
   - The posterior then hedges exactly where worlds disagree, which is what "knows when it is wrong" means for
     Case B.
   - Price: in an *easier* world (smooth sources) the least-favourable posterior is less confident than the
     posterior for that world. That costs some Brier on easy rungs. It does not cost accuracy at R0 if R0's
     conditions are in nu_o (observed) and R0's sources are in Γ.
3. **Support beats weights.** Equation (★) says Case C (no support) is unrecoverable. Case B (support with the
   wrong weights) is recoverable by reweighting or a hierarchical step. So when the budget forces a choice,
   **widen support at low weight** rather than add weight to already-covered regions.
4. **Domain randomisation theory** (Chen et al., in reinforcement learning) shows sim-to-real can succeed with no
   real samples when the real world lies in the randomised family. That is the support condition again, not a
   weighting result.

**Mixture of priors vs mixture of models.** Under a mixture prior Σ_k a_k π_k, the Bayes posterior is
Σ_k w_k(x) p_k(y | x) with w_k(x) ∝ a_k · p_k(x), the evidence for world k given x. It is *not* the plain average of
the per-world posteriors. A plain average (section 6) is more conservative than the Bayes mixture. That is
acceptable for honesty but not optimal for the "fixes" count.

### Evidence

- [M] above.
- [G] Grünwald and Dawid 2004; Mohri 2019; Agarwal 2022; Chen 2021.
- [L] Wagner-Carena 2020 (training-prior bias in lensing posteriors, removed hierarchically); Filipp 2024
  (nuisance shifts bias NRE and NPE).

### Applied to our setup

Run group DRO (section 3) over sub-worlds, with groups that include the hard latent families. That is the
least-favourable prior found by computation instead of guessed.

### Expected effect on the held-out verdict

- Positive on Case-B-like held-out rungs (H-src with a new catalogue whose features overlap the multi-clump family;
  H-lens with stronger multipoles), because the posterior learns to hedge on clump-like and multipole-like
  features.
- Little effect on true Case C.

### Cost

0 extra GPU beyond section 3.

### Risks

- If Γ includes worlds where cdm and no_sub cannot be told apart, π\* concentrates there and the network becomes
  timid everywhere. The weight cap and regret form prevent this.

---

## 6. Ensembles, diversity, selective prediction and risk-coverage under shift

### What and why stage 2 failed [M]

Seed ensembles (Lakshminarayanan; Fort) estimate *within-prior* epistemic spread: members differ by random
initialisation but share the training prior. Under Case B, all members learned the same wrong posterior (★), so
they agree and are confidently wrong. That is the stage-2 calibrate-then-pool result.

Feature-distance abstention (Mahalanobis, M1) measures novelty, not error probability. On a broad shift *every*
image is novel, yet many are still classified correctly, so a threshold fitted in-distribution refuses nearly
everything. Saturation is the expected behaviour of any novelty score with an in-distribution threshold.

### Methods that address these failures

**(a) Prior-diverse ensemble: robust-Bayes posterior range [M]+[G].** Train K members, each under a different
sub-prior π_k from Γ (different source-family mixes, LOS ranges, multipole ranges). Then:
- the spread {p_k(y | x)} is the **posterior range over a class of priors**: robust Bayesian sensitivity;
- members agree where the answer does not depend on unverifiable assumptions and disagree exactly where it
  does (Case B);
- the score is zero on the clean distribution and does not saturate on rungs where the latent physics does not
  matter;
- averaging (plain mean) gives a conservative prediction, in the direction Hermans et al. and Delaunoy et al. show
  is safer for SBI posteriors.

It is a cheap cousin of D-BAT and DivDis, which need unlabelled *target* data. We may not use v3 rungs for that, so
diversity comes from priors instead.

**(b) Learned error predictor (selector) fitted on pseudo-OOD worlds.** Kamath et al.: a calibrator trained to
predict the model's errors, using the model's behaviour on *some* out-of-domain data, transfers to other domains,
and beats softmax-based abstention. Fisch et al.: selective calibration trained with simulated perturbations and a
DRO-style objective.

For us:
- Reserve 2-3 **pseudo-OOD worlds** from backbone training, chosen by rule before the tag and disjoint from all v3
  held-out families. Candidates: the top 15% of the PSF/pixel range, the 5-clump source sub-family, the top
  LOS-amplitude bin. Spent v1/v2 rungs whose generators are not in M7 training also qualify.
- Fit a logistic regression P(error | max prob, margin, entropy, ensemble disagreement, prior-range width, DDU
  log-density, nu_o, off-support flag).
- Choose the threshold by Learn-then-Test risk control (Angelopoulos et al.) at a target selective error.
- It cannot saturate the way M1 did, because it predicts *error*, not novelty.

**(c) Label-free rung-level honesty.** Agreement-on-the-line (Baek et al.), ATC (Garg et al.) and disagreement
(Jiang et al.) predict a rung's accuracy from *unlabelled* images.
- Pre-register: for each v3 rung, M7's predicted accuracy (ATC threshold fitted on training-side validation) vs its
  actual accuracy.
- This gives a population-level "does it know how wrong it is", and is cheap.
- Garg et al. prove no such method works under every shift, so it is a test, not a guarantee.

**(d) Risk-coverage reporting.** Report AURC/AUGRC and the selective worst-class Brier at fixed coverage (80%,
50%). Liang et al. argue generalised selective classification needs margin-type scores under covariate shift; the
softmax margin is one of the selector's inputs.

### Evidence

[G] Lakshminarayanan 2016; Fort 2019; Pagliardini 2022; Lee 2022; Kamath 2020; Fisch 2022; Liang 2024; Geifman
2017; Angelopoulos 2021, 2022; Baek 2022; Garg 2022; Jiang 2021; Hermans 2021 and Delaunoy 2022 (SBI analogues).

### Expected effect on the held-out verdict

- Prior-diverse averaging: turns confident errors into hedges on Case-B rungs. Worst-class Brier moves from about
  1.5 towards 0.67: "helps", rarely "fixes".
- Selector and label-free checks: no effect on the Brier count; a large effect on the honesty claim.

### Cost

- Prior-diverse ensemble: 3 extra members x 1.25 = about 3.75 T4-h, or 0 extra if the 5 M7 seeds are each given a
  sub-prior. That would break the "seeds are replicates" assumption behind the 4-of-5 rule, so it is not
  recommended.
- Selector, ATC and agreement: CPU minutes.

### Risks

- Sub-priors must be chosen by rule before the tag.
- Members trained on narrower priors are individually weaker; report them only as an ensemble.
- Pseudo-OOD worlds remove a little training coverage.

---

## 7. Other formulations with real potential

### 7a. Privileged-teacher distillation: a provably unbiased, lower-variance target for degraded images [M]+[G]

Plan change 5 has "a light consistency loss between a clean and a shifted render" (KL or JSD in round 1). Make it
one-directional, and make the teacher privileged.

**Math.**
- Let x_c be the *noiseless, unblurred, fine-grid* render of a lens, and let x_d = g(x_c, ε) be any observed
  version: PSF convolution, pixelisation or resampling, noise, with ε independent of (y, x_c). Then
  y → x_c → x_d is a Markov chain.
- By the tower property:

      p(y | x_d) = E[ p(y | x_c) | x_d ].

- Therefore the minimiser over q of E[ KL( p(· | x_c) ‖ q(· | x_d) ) ] is exactly the Bayes posterior p(y | x_d).
  The same holds for a Brier distillation loss.
- So distilling from a calibrated teacher on x_c gives the student an **unbiased target for the honest posterior on
  the degraded image**.
- Its variance is lower than the one-hot label's (law of total variance): Rao-Blackwellisation. It is the
  per-image analogue of Brehmer's joint-ratio "gold mining" and an instance of Lopez-Paz et al.'s generalised
  distillation with privileged information.

**Conversely:**
- A *symmetric* loss (JSD, or no stop-gradient) also pulls p(· | x_c) towards p(· | x_d): the pivot pressure of
  section 2, and a likely cause of clean-accuracy loss.
- Using the *clean observed* image (R0 conditions) as teacher is valid only for degradations that are garblings of
  it (extra noise, wider Gaussian PSF, coarser grid). It is not valid for a narrower or differently shaped PSF.
  The noiseless fine-grid render is a valid teacher view for **every** observing-condition degradation.
- The argument covers only observing-condition nuisances. Changing the source or the halo population is not a
  garbling of x_c, so those pairs get no distillation term.

**Recipe.**
1. Teacher T: ResNet-18, trained on noiseless fine-grid renders with the full stage-3 physics (all source families,
   pyHalo, LOS, multipoles), 30 epochs. Then temperature-scale it on noiseless validation renders.
2. Cache T's probabilities for every training lens (3 floats per lens).
3. Student loss on each degraded render: (1 − α)·[CE + Brier](y, f(x_d, nu_o)) + α·KL(T(x_c) ‖ f(x_d, nu_o)),
   α = 0.5, teacher fixed.
4. Clean R0 renders get the label loss only.

**Expected effect.**
- Better calibrated and less overconfident on every observing-condition rung, and plausibly better accuracy
  (lower-variance targets).
- Protects R0 by removing the symmetric pull.
- Little direct effect on held-out latent families.

**Cost.** Teacher about 0.75 T4-h (30 epochs, one seed). Student overhead about 0 with cached teacher outputs.

**Risks.**
- If the teacher is miscalibrated, its bias is copied. Check teacher calibration on noiseless validation before use,
  with a pre-registered ECE bound (e.g. < 0.02).
- Noiseless 64x64 images may still be ambiguous for low-mass subhalos. That is correct behaviour: the teacher is
  then honestly uncertain.

### 7b. Nested (spike-and-slab) formulation of no_sub vs cdm [M]+[L]

See section 1. Its practical use here:
- **Pre-register the minimum Sigma_sub of the cdm class** in training and in the v3 ladder, and report cdm
  results binned by Sigma_sub.
- Errors at Sigma_sub near the detection limit are then labelled as information-limited, not as failures.
- Evidence that ML can resolve population cut-offs in lensing: Varma et al. [L].
- Cost 0.

### 7c. Least-favourable class-prior shift for worst-class Brier [M]

Section 3(b).

**Recipe.**
- Fit a temperature τ and logit biases (b_cdm, b_axion) by grid search (τ in [0.5, 5], b in [−2, 2] in steps of
  0.05) to minimise the worst-class Brier on the union of training-side validation and pseudo-OOD worlds.
- Constraint: R0 worst-class Brier may rise by no more than 0.005.

**Evidence.** It is the exact minimax solution for the registered score on the fitting worlds. Last-layer
retraining (Kirichenko et al.) is the larger version: refit the final linear layer with Brier loss and group-DRO
weights on the same worlds, which takes minutes.

**Expected effect.**
- Small but systematic gains where the network collapses onto one class.
- It cannot repair image-level sign errors.

**Cost.** CPU minutes.

### 7d. An "achievable" reference per held-out group (information limit)

K1 in stage 2 showed what a network trained *on* a condition reaches (e.g. F2_noise_x8: worst-class Brier 0.473).

- For each v3 held-out group, a short oracle trained on a *development* rendering of that family (new seeds, never
  shown to M7, 20 epochs, 30k images) bounds what is reachable.
- Report M7's regret = Brier(M7) − Brier(oracle).
- Groups where even the oracle fails 0.60 are labelled information-limited before unsealing.

Cost: about 6 x 0.25 = 1.5 T4-h. Risk: the design team then knows the held-out families better. That is
acceptable because M7's training is frozen first, but the run order must be pre-registered: oracles after
`models-frozen-v3`, on dev renders only.

### 7e. Anchor regression and CoRe

Anchor regression (Rothenhäusler et al.) gives guaranteed robustness to shifts in exogenous "anchor" variables up
to a chosen strength, and our observing conditions are natural anchors. But it is linear and regression-based (the
distributional version, Kook et al., covers ordinal and censored outcomes only). And it again equalises residual
behaviour across anchors, which conflicts with varying information (section 2).

Not recommended beyond the conceptual point.

---

## 8. What is NOT likely to help (decisive)

| Idea | Verdict | Reason |
|---|---|---|
| Replace classification with full SBI / TMNRE | No | Same estimator for a discrete target (section 1); TMNRE is per-observation; NRE and NPE are as shift-fragile in lensing (Filipp) |
| Learning to pivot, DisCo, DANN on observing conditions | No, harmful | Pivot ⇒ clean accuracy capped at the worst condition (section 2) |
| Symmetric (JSD) clean/shifted consistency loss | Replace | Pivot pressure; use the one-directional privileged teacher (7a) |
| IRM | No | Rosenfeld: fails off-distribution; Gulrajani: no gain over tuned ERM |
| V-REx | No | Equalising risks across information levels is the pivot problem again |
| CVaR / f-divergence DRO on examples | No | Hu et al.: collapses to fitting the training distribution |
| Weighted conformal for held-out families | Not applicable | Density ratio infinite off-support; Barber limits |
| D-BAT / DivDis | Not allowed | Need unlabelled target data = v3 rungs |
| More seed-only ensembling | Little | Members share the prior, so they share the Case B error (stage-2 result) |
| Post-hoc calibration alone for Case B rungs | Cannot work | (★) depends on x through the nuisance posterior, not the logits |

---

## 9. Ranked top 5 changes to add to or swap into the stage-3 plan

Ordered by expected effect on the pre-registered v3 verdict, then on the honesty question. The fixed baseline is
the plan's M7 with changes 1-6.

**1. Group-DRO over simulator sub-worlds with a proper-score loss (add to M7).** It is the computable form of the
least-favourable training prior and targets the amortisation gap stage 2 showed on covered conditions (0.385 vs
0.910).
- Groups: class (3) x source family (real / multi-clump / Sersic) x condition tier (clean / moderate / severe by
  S/N and PSF-to-pixel ratio) = 27.
- Batches: stratified, 30% clean as in the plan.
- Loss: per-image CE + 1.0·Brier.
- Group weights: λ_g ← λ_g·exp(η·EMA₅₀(ℓ_g)) with η = 0.01, renormalised, clipped to [0.25/G, 4/G] (the regret
  guard against information-dead groups).
- Regularisation: weight decay 1e-3 (up from the default); early stopping on training-side worst-group validation
  Brier.
- Cost: about 0 extra GPU. An attribution ablation (ERM weights, 3 seeds) is about 3.9 T4-h if the quota allows;
  otherwise declare it untested.

**2. Swap the clean/shifted consistency loss for privileged-teacher distillation.** It is provably unbiased for the
honest posterior on degraded images, has lower variance than labels, and removes the pivot pressure that likely cost
M5 its clean accuracy.
- Teacher: ResNet-18 on noiseless fine-grid full-physics renders, 30 epochs, temperature-scaled; pre-registered
  noiseless-validation ECE < 0.02.
- Teacher probabilities cached per lens.
- Student loss on degraded renders of the same lens: 0.5·[CE + Brier] + 0.5·KL(T(x_c) ‖ f(x_d, nu_o)), teacher
  fixed (no gradient). Clean renders: label loss only.
- Distillation only for observing-condition degradations, never across source or halo changes.
- Cost: about 0.75 T4-h once.

**3. Make the instrument nuisance continuous, add an exact metadata-support gate, and use known-weight calibration
(swap for the discrete bank).** Conditioning removes the prior over observed conditions exactly, and a
parameterised classifier interpolates, so H-inst becomes interpolation.
- Ranges: pixel scale U[0.03, 0.15]"/px; PSF FWHM log-U over 1.5-4 px; Moffat beta U[2, 5] plus an Airy-like
  family; PSF ellipticity up to 0.1; noise sigma log-U; correlated-noise slope U[0, 2].
- Pre-register that H-inst's values lie inside the hull.
- Gate: flag images whose nu_o is outside the 99.5% box of the training nu_o.
- Per-tier temperatures and Mondrian conformal sets, reweighted by the exact w(nu_o) to a named survey's
  condition distribution.
- Cost: 0 GPU, about +10-20% CPU rendering.

**4. Prior-diverse ensemble plus a learned error predictor fitted on pseudo-OOD worlds (add; replaces
feature-distance-only abstention).** The spread across priors measures exactly the Case B "depends on unverifiable
assumptions" uncertainty, and an error-predicting selector cannot saturate.
- 3 extra M7 members, each with a sub-prior fixed by rule before the tag:
  - source-mix weights (0.6, 0.2, 0.2), (0.2, 0.6, 0.2) and (0.2, 0.2, 0.6) over (real, clumpy, Sersic);
  - one with the LOS range doubled;
  - one with multipole amplitudes doubled.
- Reserve 2-3 pseudo-OOD worlds from all training.
- Selector: logistic regression on [max prob, margin, entropy, seed disagreement, prior-range width, DDU
  log-density, nu_o, gate flag], threshold by Learn-then-Test at 10% selective error.
- Pre-register ATC-predicted vs actual accuracy per v3 rung as a rung-level honesty test.
- Cost: about 3.75 T4-h. Fund it by dropping the optional backbone run.

**5. Metric-aligned post-processing and reporting (add; nearly free).** The least-favourable class-prior shift is
the exact minimax answer to worst-class Brier, and SBI-style coverage on a continuous head is a sharper honesty
measurement than the 3-class probabilities.
- Fit τ plus (b_cdm, b_axion) by grid search to minimise worst-class Brier on training-side validation plus
  pseudo-OOD worlds, with R0 worst-class Brier allowed to rise by at most 0.005.
- Add a Gaussian-mixture NPE head on log Sigma_sub (weight 0.2) and pre-register its 68% and 95% coverage per rung.
- Pre-register the cdm class's minimum Sigma_sub and report results binned by it.
- Optional: an information-limit oracle per held-out group (dev renders, after the freeze tag), about 1.5 T4-h.

### Budget against the plan's 20-25 T4-h

| Item | T4-h |
|---|---|
| Plan as proposed (M7 x 5, ablations A-C, overhead) | about 20-25 |
| + Teacher (rank 2) | +0.75 |
| + 3 prior-diverse members (rank 4) | +3.75 |
| − Optional larger backbone run (dropped) | −3.5 to −7 |
| Optional: DRO attribution ablation | +3.9 |
| Optional: held-out oracles (7d) | +1.5 |
| **Net, without the optional items** | **about 21-26** |

### Honest expectation

- Ranks 1-3 are the ones that can move the "fixes" count. The most likely gains are on covered rungs and H-inst.
- On held-out latent families (H-src, H-dm, H-lens, H-vortex), no formulation in this note gives a guarantee.
  Theory (★) says the outcome depends on whether the held-out family overlaps the training support (Case B) or not
  (Case C).
- Ranks 4-5 change how *honest* the model is about those families, typically turning confident errors (Brier about
  2) into hedges (about 0.67). That counts as "helps", not "fixes", under the registered 0.60 bar. The paper should
  report both readings.

---

## 10. Sources (all opened via the arXiv API on 2026-12-05; quotes verbatim from the abstract)

### Strong lensing [L]

| ID | First author, year | Title (short) | Quote |
|---|---|---|---|
| arXiv:1909.02005 | Brehmer, 2019 | Mining for Dark Matter Substructure | "the likelihood function for realistic simulations of population-level parameters is intractable" |
| arXiv:2010.13787 | Wagner-Carena, 2020 | Hierarchical Inference With Bayesian Neural Networks | "mitigates the bias introduced by an unrepresentative training set's interim prior" |
| arXiv:2203.00690 | Wagner-Carena, 2022 | From Images to Dark Matter | "place constraints on populations of lenses generated using a separate set of galaxy sources" |
| arXiv:2404.14487 | Wagner-Carena, 2024 | A Strong Gravitational Lens Is Worth a Thousand Dark Matter Halos | "current constraints are limited primarily by methodology and not the data itself" |
| arXiv:2205.09126 | Anau Montel, 2022 | WDM mass from strong lensing with TMNRE | "enables empirically testable inference of the dark matter cutoff mass" |
| arXiv:2010.07032 | Coogan, 2020 | Targeted Likelihood-Free Inference of Dark Matter Substructure | "marginalization over stochastic model components like the distribution of substructure" |
| arXiv:2209.09918 | Coogan, 2022 | One never walks alone | "the full subhalo and line-of-sight halo population must be included" |
| arXiv:2411.05905 | Filipp, 2024 | Robustness of NRE and NPE to Distributional Shifts | "they exhibit significant biases when confronted with slight deviations from the examples seen" |
| arXiv:2005.05353 | Varma, 2020 | Dark Matter Subhalos, Strong Lensing and Machine Learning | "detect a low mass cut-off in the spectrum of dark matter sub-halos" |

### Simulation-based inference and model comparison [G] ([A] where marked)

| ID | First author, year | Title (short) | Quote |
|---|---|---|---|
| arXiv:1805.12244 | Brehmer, 2018 | Mining gold from implicit models | "can often be extracted from simulators and used to augment the training data" |
| arXiv:1506.02169 | Cranmer, 2015 | Approximating Likelihood Ratios with Calibrated Discriminative Classifiers | "discriminative classifiers can be used to approximate the generalized likelihood ratio statistic" |
| arXiv:1605.06376 | Papamakarios, 2016 | Fast ε-free Inference | "a new approach to likelihood-free inference based on Bayesian conditional density estimation" |
| arXiv:1903.04057 | Hermans, 2019 | Likelihood-free MCMC with Amortized Approximate Ratio Estimators | "learning a flexible amortized estimator which approximates the likelihood-to-evidence ratio" |
| arXiv:2107.01214 | Miller, 2021 | Truncated Marginal Neural Ratio Estimation | "estimating a locally amortized posterior our algorithm enables efficient empirical tests" |
| arXiv:2110.06581 | Hermans, 2021 | A Trust Crisis In Simulation-Based Inference? | "can yield overconfident posterior approximations" |
| arXiv:2208.13624 | Delaunoy, 2022 | Balanced Neural Ratio Estimation | "produces conservative posterior surrogates on all tested benchmarks and simulation budgets" |
| arXiv:1804.06788 | Talts, 2018 | Simulation-Based Calibration | "a general procedure for validating inferences from Bayesian algorithms" |
| arXiv:2302.03026 | Lemos, 2023 | TARP coverage testing | "necessary and sufficient to show that a posterior estimator is accurate" |
| arXiv:2102.10473 | Zhao, 2021 | Diagnostics for Conditional Density Models (LCT) | "distinguishes an arbitrarily misspecified model from the true conditional density" |
| arXiv:2306.03580 | Linhart, 2023 | L-C2ST | "allows for a local evaluation of the posterior estimator at any given observation" |
| arXiv:2310.13402 | Falkiewicz, 2023 | Calibrating Neural SBI with Differentiable Coverage Probability | "include a calibration term directly into the training objective" |
| arXiv:2305.11241 | Jeffrey, 2023 [A] | Evidence Networks | "the Bayesian interpretation of optimal classification is well-known" |
| arXiv:2004.10629 | Radev, 2020 | Amortized Bayesian model comparison | "circumvents the step of explicitly fitting all alternative models" |

### Particle physics nuisance handling [P]

| ID | First author, year | Title (short) | Quote |
|---|---|---|---|
| arXiv:1611.01046 | Louppe, 2016 | Learning to Pivot with Adversarial Networks | "whose distribution does not depend on the unknown values of the nuisance parameters" |
| arXiv:1703.03507 | Shimmin, 2017 | Decorrelated Jet Substructure Tagging | "despite having a slightly worse signal-background separation power" |
| arXiv:2001.05310 | Kasieczka, 2020 | DisCo Fever | "much simpler and more stable to train" |
| arXiv:1601.07913 | Baldi, 2016 | Parameterized Machine Learning for HEP | "the resulting parameterized classifier can smoothly interpolate between them" |
| arXiv:2105.08742 | Ghosh, 2021 | Uncertainty Aware Learning for HEP | "this dependence can actually enhance the sensitivity to parameters of interest" |
| arXiv:1806.04743 | de Castro, 2018 | INFERNO | "do not account for the presence of nuisance parameters" |

### Robust objectives, invariance and causality [G]

| ID | First author, year | Title (short) | Quote |
|---|---|---|---|
| arXiv:1911.08731 | Sagawa, 2019 | Group DRO | "regularization is important for worst-group generalization in the overparameterized regime" |
| arXiv:1810.08750 | Duchi, 2018 | Uniform Performance via DRO | "distributional robustness sometimes comes at a cost in convergence rates" |
| arXiv:1611.02041 | Hu, 2016 | Does DRSL Give Robust Classifiers? | "giving a classifier that exactly fits the given training distribution" |
| arXiv:1902.00146 | Mohri, 2019 | Agnostic Federated Learning | "optimized for any target distribution formed by a mixture of the client distributions" |
| arXiv:2202.05436 | Agarwal, 2022 | Minimax Regret Optimization | "the DRO formulation does not guarantee uniformly small regret under distribution shift" |
| arXiv:1907.02893 | Arjovsky, 2019 | Invariant Risk Minimization | "estimate invariant correlations across multiple training distributions" |
| arXiv:2003.00688 | Krueger, 2020 | Risk Extrapolation (REx) | "a penalty on the variance of training risks (V-REx)" |
| arXiv:2010.05761 | Rosenfeld, 2020 | The Risks of IRM | "IRM can fail catastrophically unless the test data are sufficiently similar" |
| arXiv:2007.01434 | Gulrajani, 2020 | In Search of Lost Domain Generalization | "empirical risk minimization shows state-of-the-art performance across all datasets" |
| arXiv:2204.02937 | Kirichenko, 2022 | Last Layer Re-Training | "simple last layer retraining can match or outperform state-of-the-art approaches" |
| arXiv:2002.09437 | Mukhoti, 2020 | Focal Loss calibration | "allows us to learn models that are already very well calibrated" |
| arXiv:2006.07322 | Hui, 2020 | Square Loss vs Cross-Entropy | "little compelling empirical or theoretical evidence indicating a clear-cut advantage to the cross-entropy loss" |
| arXiv:1505.07818 | Ganin, 2015 | Domain-Adversarial Training | "features that cannot discriminate between the training (source) and test (target) domains" |
| arXiv:1710.11469 | Heinze-Deml, 2017 | Conditional Variance Penalties (CoRe) | "penalize the conditional variance of the prediction or the loss" |
| arXiv:2010.07922 | Mitrovic, 2020 | ReLIC | "enforces invariant prediction of proxy targets across augmentations" |
| arXiv:1801.06229 | Rothenhäusler, 2018 | Anchor regression | "makes use of exogeneous variables to solve a relaxation of the causal minimax problem" |
| arXiv:2101.08224 | Kook, 2021 | Distributional Anchor Regression | "test data arise from a specific class of interventions on exogenous random variables" |
| arXiv:2005.01856 | Ilse, 2020 | Selecting Data Augmentation for Simulating Interventions | "data augmentation can serve as a tool for simulating interventional data" |
| arXiv:1511.03643 | Lopez-Paz, 2015 | Unifying distillation and privileged information | "unifies these two techniques into generalized distillation" |
| arXiv:2110.03239 | Chen, 2021 | Understanding Domain Randomization | "sim-to-real transfer can succeed under mild conditions without any real-world training samples" |
| arXiv:math/0410076 | Grünwald, 2004 | Game theory, maximum entropy, robust Bayesian decision theory | "these two problems are shown to be dual to each other" |

### Calibration, conformal prediction and shift theory [G]

| ID | First author, year | Title (short) | Quote |
|---|---|---|---|
| arXiv:1904.06019 | Tibshirani, 2019 | Conformal Prediction Under Covariate Shift | "the likelihood ratio between these two distributions is known" |
| arXiv:2003.00343 | Park, 2020 | Calibrated Prediction with Covariate Shift | "importance weighting relies on the training and real-world distributions to be sufficiently close" |
| arXiv:2106.09848 | Park, 2021 | PAC Prediction Sets Under Covariate Shift | "Our algorithm assumes given importance weights" |
| arXiv:1209.2673 | Vovk, 2012 | Conditional validity of inductive conformal predictors | "explores various versions of conditional validity" |
| arXiv:2305.12616 | Gibbs, 2023 | Conformal Prediction With Conditional Guarantees | "reformulating conditional coverage as coverage over a class of covariate shifts" |
| arXiv:1903.04684 | Barber, 2019 | Limits of distribution-free conditional predictive inference | "exact conditional inference guarantees are known to be impossible without imposing assumptions" |
| arXiv:1711.08513 | Hébert-Johnson, 2017 | Multicalibration | "guarantees accurate (calibrated) predictions for every subpopulation that can be identified" |
| arXiv:1901.06852 | Alexandari, 2019 | Bias-Corrected Calibration at Label Shift | "maximum likelihood with appropriate calibration is a formidable and efficient baseline" |
| arXiv:2201.04234 | Garg, 2022 | Predicting OOD Performance (ATC) | "identifying the accuracy is just as hard as identifying the optimal predictor" |

### Ensembles and selective prediction [G]

| ID | First author, year | Title (short) | Quote |
|---|---|---|---|
| arXiv:1612.01474 | Lakshminarayanan, 2016 | Deep Ensembles | "able to express higher uncertainty on out-of-distribution examples" |
| arXiv:1912.02757 | Fort, 2019 | Deep Ensembles: A Loss Landscape Perspective | "random initializations explore entirely different modes" |
| arXiv:2202.04414 | Pagliardini, 2022 | D-BAT | "agreement among the models on the training data, but disagreement on the OOD data" |
| arXiv:2202.03418 | Lee, 2022 | DivDis | "leveraging unlabeled data from the test distribution" |
| arXiv:2206.13089 | Baek, 2022 | Agreement-on-the-Line | "without any labeled data, we can predict the OOD accuracy of classifiers" |
| arXiv:2106.13799 | Jiang, 2021 | Generalization via Disagreement | "measuring the disagreement rate between the two networks on unlabeled test data" |
| arXiv:2006.09462 | Kamath, 2020 | Selective QA under Domain Shift | "the calibrator benefits from observing the model's behavior on out-of-domain data" |
| arXiv:2208.12084 | Fisch, 2022 | Calibrated Selective Classification | "we apply simulated input perturbations to the known, in-domain training data" |
| arXiv:2405.05160 | Liang, 2024 | Selective Classification Under Distribution Shifts | "covers label-shifted (or out-of-distribution) and covariate-shifted samples" |
| arXiv:1705.08500 | Geifman, 2017 | Selective Classification for DNNs | "the classifier rejects instances as needed, to grant the desired risk" |
| arXiv:2110.01052 | Angelopoulos, 2021 | Learn then Test | "reframe the risk-control problem as multiple hypothesis testing" |
| arXiv:2208.02814 | Angelopoulos, 2022 | Conformal Risk Control | "control the expected value of any monotone loss function" |

### Gaps

- I found no strong-lensing paper that uses group DRO, worst-class objectives, privileged-teacher distillation,
  prior-diverse ensembles, conformal or multicalibration, or a learned error predictor. Every recommendation in
  ranks 1-5 rests on [G] evidence plus the [M] arguments above.
- This is good for novelty but must go through the P1-style novelty check before any "first" wording (rule 6).
