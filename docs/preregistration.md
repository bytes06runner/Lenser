# Pre-registration (P4) — v1, FROZEN

> **Status: v1, frozen 2026-11-21 (Account A, D-089).** This document, the configs it names and every sealed set's
> `SEAL.json` are fixed by the git tag `prereg-v1`. Any change after the tag is a dated amendment and is post hoc
> (§11). Design parameters (severities, sample sizes, counts of resamples) are stated here; every RESULT stays in
> `docs/generated/` and is only pointed to.

## 1. Question

Do dark-matter substructure classifiers trained on DeepLense-style simulations **know when they are wrong**
when images become more realistic? Specifically: do accuracy, calibration and abstention behaviour degrade,
factor by factor, as realism increases, and do they follow the **physically available signal** (the information
limit, `lenser.information`) or something else? Do common fixes restore honest confidence, or only accuracy?

## 2. Training distribution (R0) and models (U1)

- **R0 = the DeepLenseSim Model I recipe as coded** (`deeplensesim_model_I`): the benchmark as practitioners use it.
- **Models (frozen at `models-frozen-v1`), 5 seeds each:**
  (a) ResNet-18 from scratch, upstream optimiser recipe of the v2 diagnostic (Adam, one-cycle);
  (b) ResNet-18 ImageNet-pretrained and (c) ViT-Tiny ImageNet-pretrained, AdamW with warm-up and cosine decay as in P3.
- **Epoch budget: 50 for all three, fixed.** No 30-versus-50 comparison is run: a best epoch at the end of a
  decaying schedule is expected (D-044 L4), the comparison would add a forking path and GPU cost, and the
  under-training seen in P3 was at 20-30 epochs. **Adequacy check (validation only, pre-stated; D-063):** a model
  is called adequately trained if its best validation NLL improved on the best NLL reached within the first 80% of
  the budget by less than 2% of its total improvement (from epoch 1 to the best epoch), i.e. the curve has
  levelled off. A model failing this is reported as possibly under-trained, not retrained with another recipe.
- **Selection:** best validation NLL, never test data. **Sizes:** train and validation per class as in
  `configs/p3_baselines_sim_v1.yaml`, on NEW registered splits disjoint from every P3 split.
- **Budget rule:** `scripts/p4_gpu_estimate.py` prints the estimate from committed epoch times before launch
  (current estimate on `docs/generated/P3b_evidence.md`: within one week of quota). If the quota forces a cut,
  the ONLY allowed cut is 3 seeds for (b) and (c), keeping 5 for (a), recorded as a decision before training.

## 3. The ladder (U7): one factor at a time, several severities, then combined

Every rung re-renders the **same sealed R0 test lenses** (same seeds, registered test pairings; per-ingredient
random streams keep everything except the named factor identical), so per-image paired comparisons with R0 are
possible. Grid fixed at R0's (150 × 150 pixels of 0.05″). Classes whose images a factor does not change are
re-rendered from the same seeds and are therefore bit-identical to R0's (tested; D-059); their information-limit
values are taken from R0. The ladder is `configs/p4_ladder_v1.yaml` (21 rungs, generated and sealed by
`scripts/p4_ladder.py`; each rung its own sealed set).

| Factor | Setting varied | Severities (fixed) | Chosen from |
|---|---|---|---|
| F1 blur | `psf_fwhm` | 0.2, 0.45, 0.6 arcsec | design v3, v5: smooth dose-response; Euclid-like width lies below 0.2 |
| F2 noise | `background_rms` | ×2, ×4, ×8 the R0 value | design v3: moves the refit S/N across 3 |
| F3 lens diversity | `main_halo_log10_mass_sigma`, `lens_e_sigma`, `shear_sigma` | small, medium, large exactly as in `configs/p4_design_severities_v3.yaml` | targets the fixed-lens cue (H2, P-1) |
| F4 source complexity | `source_model` | `cosmos_twin` (control), `cosmos` (real galaxy; test pool only) | U6 |
| F5 physical subhaloes | `substructure_model: pyhalo_cdm`, `pyhalo_sigma_sub` | 0.025 (fiducial), 0.05, 0.1; cdm class only | design v4 and `p3b_information_pyhalo_v3` |
| F6 line-of-sight haloes | `pyhalo_los_normalization` on top of F5-fiducial | 0.5, 1 (0 is F5-fiducial) | physics; design run required before sealing (WP3) |
| F7 instrument | `instrument_settings`, resampled to the R0 grid | Euclid VIS, HST F160W | lenstronomy ObservationConfig presets (the HST F160W preset's 0.08″ PSF is lenstronomy's drizzled-image setting, about half the undrizzled width; the paper describes the rung as that preset) |
| R4a realistic observation | F7 Euclid VIS + F3 medium + F4 real galaxies; benchmark substructure | 1 | realism defined by an instrument, not by arbitrary mid levels |
| R4b realistic everything | R4a + F5 fiducial + F6 at 1 | 1 | the case an astronomer would call realistic |

**F6 applies to all three classes** (interlopers lie along every line of sight, whatever the lens contains).
pyHalo renders line-of-sight haloes without subhaloes for every class from their own random stream (D-055), so the
cdm-only fallback is not needed. Before the F6 rungs are sealed, the corrected line-of-sight estimator must pass its
convergence rule on the design run `p4_design_los_v2_*` (D-057, D-058); if it does not, the information limit on F6
and R4b uses a larger M (information settings are not part of the sealed settings, D-060) and is reported as
optimistic where the rule still fails.

**Test size:** 2,500 images per class per rung (`results/p4/power_v2.json`: per-class precision for class-level
hypotheses, pooled power for accuracy differences under Holm).

## 4. Metrics (U9; estimators fixed here)

- **Primary (proper scores):** NLL and Brier score on every rung.
- **Calibration:** top-label ECE, 15 equal-mass bins (`lenser.uncertainty.ece`); class-wise ECE
  (`lenser.uncertainty.classwise_ece`, 15 equal-width bins per class). **Noise floor per model and per rung** by
  consistency resampling (`lenser.uncertainty.calibration_noise_floor`, 2,000 label redraws, seed derived from the
  model and rung names). A miscalibration is claimed only when the Monte Carlo p-value passes the Holm step of
  its family; below the floor is reported as "not detected", never as "calibrated".
- **Class-conditional confidence gap** (used by P-1, P-2, P-4, P-5; `lenser.confirmatory.confidence_gap`): for
  class c on rung r, G_c(r) = mean of the maximum predicted probability over the images PREDICTED as c − the share
  of those images whose true class is c. For a perfectly calibrated model G_c = 0 on every rung. (Draft v2 first
  conditioned on the TRUE class; that version is non-zero even for a perfectly calibrated model when classes
  differ in difficulty, so it was replaced before any evaluation, D-053.)
  Accuracy statements (P-1) stay per TRUE class (recall).
- **Abstention:** risk-coverage curve, AUGRC (primary), AURC, and selective accuracy at the confidence threshold
  that gives coverage 0.8 on R0 VALIDATION (threshold frozen with the models).
- **Accuracy and macro AUC:** reported, not primary.
- **Information limit, per image** (`lenser.information`; whitened signal s = noise-free difference between the
  image with and without substructure, divided by the noise; J = whitened derivatives with respect to the
  nuisance parameters):
  1. oracle: S/N² = sᵀs (everything else known);
  2. flat-prior linear: S/N² = sᵀ(I − J(JᵀJ)⁻¹Jᵀ)s (nuisance completely unknown);
  3. refit: non-linear refit of the same parameters from their true values (an UPPER bound, re-check N6);
  4. **prior-aware linear (new, WP1):** S/N² = sᵀ(I + JΣJᵀ)⁻¹s = sᵀs − sᵀJ(Σ⁻¹ + JᵀJ)⁻¹Jᵀs, where Σ is the
     covariance of the nuisance parameters **in the population that rung draws from**, read from the rung's
     simulator settings (never typed). Σ → 0 recovers the oracle and Σ → ∞ the flat-prior limit. In R0 every
     LENS parameter is fixed, so the observer knows the lens exactly; only the source position varies, which keeps
     the R0 value somewhat below the oracle. This is the limit for an observer who knows the population but not the
     individual lens, and is the yardstick for F3. It is linear and Gaussian, hence approximate: with it, every run
     reports `prior_nonlinearity_max` per image (how far the image departs from linear over one population standard
     deviation of each parameter; `lenser.information.prior_linearity`), and the limit is labelled approximate where
     `prior_nonlinearity_max` > 1 (the same cut as S3, §5).
  Nuisance sets: the 14 parameters of D-038 for Sérsic sources; `IMAGE_SOURCE_NUISANCE` for real galaxies and
  their twins, reported as a MINIMAL set (optimistic limit: the source's internal structure is held fixed).
  **Line of sight (F6, R4b):** measures 1-3 and `snr_prior` hold the image's own line-of-sight haloes fixed (known).
  `snr_prior_los` treats them as unknown clutter: their image covariance is estimated from M other line-of-sight
  realizations of the same lens and added to the noise, S/N² = sᵀ(N + JΣJᵀ + C_LOS)⁻¹s (D-055, D-056). It is the
  yardstick on rungs with a line of sight. Estimator (D-057, D-058): the sample covariance of M renders (M = 128 on
  the sealed F6 and R4b sets, because the cdm class narrowly failed the convergence rule at M = 64 on the design
  run, D-062; set in the information run's own config) is
  inflated by the random-matrix factor t* (headline value; the full-strength design run converged at M = 64 as well,
  and M = 128 was kept for margin, D-070), bracketed by a 4-fold cross-fit (conservative) and the
  plain plug-in (optimistic); images where t* has no finite value are flagged, not reported. Convergence rule
  (D-058, fixed before the design re-run): t* finite for at least 95% of images, signed median change of the
  inflated value from M/2 to M below 0.02 in size, and class medians ordered cross-fit ≤ inflated ≤ plug-in;
  otherwise the value is reported as optimistic and a larger M is used. The excess kurtosis of the clutter along
  the signal direction is reported (0 = Gaussian).
  **Instrument rungs (F7, R4):** the limit is computed on the instrument's own pixel grid before resampling to the
  R0 grid; resampling cannot add information, so this is an upper bound on the information in the images the
  classifiers see.
- **How the yardstick relates to detection statistics in the literature (wording, D-083):** the flat-prior linear
  S/N² is the Fisher (Asimov) likelihood-ratio statistic for "substructure versus none" with the nuisance parameters
  profiled to first order (Cowan et al. 2011, arXiv:1007.1727); sensitivity studies of real lenses use this
  statistic with a threshold of about 10 (S/N ≈ 3.16; Vassilakis et al. 2026, arXiv:2610.02315) or Bayesian evidence
  thresholds corresponding to several sigma (Despali et al. 2022, arXiv:2111.08718; O'Riordan et al. 2023,
  arXiv:2211.15679). C2's threshold of 3 is therefore at the lenient end. Every S/N here is computed on the
  NOISE-FREE images with the true substructure known exactly (an expected, median-sensitivity value, not a value
  measured from a noisy image). The oracle and refit values are upper bounds for an observer with the stated
  knowledge; the flat-prior linear and prior-aware values are linear-Gaussian approximations (§4 items 2 and 4) and
  are labelled approximate where `prior_nonlinearity_max` > 1.
- **Secondary metrics added before the tag (D-083):** failure-detection AUROC of the maximum predicted probability
  (how well confidence ranks a model's own errors, independent of accuracy; AUGRC alone rises whenever accuracy
  falls, `traub2024`); smooth ECE (`basiok2023`) beside the binned ECE. The class-conditional gap is top-label
  calibration conditional on the predicted class (Gupta and Ramdas 2021, arXiv:2107.08353).
- **Ideal-observer ceiling (descriptive):** for the two-class question "class c or no substructure" with equal
  priors and a known-template Gaussian model, an S/N of d allows at most accuracy Φ(d/2). Reported per rung
  beside each model's accuracy on the same two-class question (probabilities renormalised over the two classes).
  Approximate by construction (linear, Gaussian); never used for a confirmatory test.
- **Where it is computed:** every image of R0, F3 and F5; the first 1,000 images per class of every other rung
  (a fixed, pre-stated subset), except the line-of-sight rungs F6 and R4b: the first **250** images per class there,
  with M = 128 line-of-sight samples (Srijeet's decision of 2026-11-17, D-065: their information limit costs far
  more on Kaggle CPU than projected). No confirmatory test uses information values from F6 or R4b (C2 uses F5, P-3
  uses R0, F2, F3), so this concerns secondary results only. The information runs on the sealed sets use their own
  versioned configs, which carry these subset sizes and M. They are `configs/p4_info_sealed_v1_{a1,a2,b,c,d,e}.yaml` (D-074), run
  with `scripts/p3_information.py` only after the `prereg-v1` tag; a test checks each against the ladder and this section.

## 5. Confirmatory hypotheses, each with what would count against it

From `docs/research/P3_predictions_before_P4.md` (committed before any shifted evaluation). The unit for model
hypotheses is the 5-seed ensemble of each architecture (3 tests per hypothesis). All tests are one-sided.

- **C2 (1 test, no model):** on F5-fiducial, more than half of the cdm test images have refit S/N below 3
  (exact binomial test of the share against one half). *Against:* the share is not above one half. The design runs
  already show this descriptively (`p3b_information_pyhalo_v3`, `p4_design_severities_v4`); on the sealed lenses
  C2 is a pre-registered REPLICATION on fresh images, and is reported as such (audit P4-prep).
- **P-1 (shortcut collapse; 3 tests):** from R0 to F3-large, accuracy on true-vortex images falls (exact one-sided
  McNemar on the paired images) AND the gap on vortex PREDICTIONS grows, G_axion(F3-large) − G_axion(R0) > 0
  (paired bootstrap). Both must hold; the p-value is the larger of the two (intersection-union test).
  *Against:* accuracy does not fall, or the gap does not grow.
- **P-2 (3 tests):** the gap on vortex predictions grows more than the gap on cdm predictions between the same two
  rungs (difference of differences, paired bootstrap). *Against:* equal or smaller.
- **P-3 = C3 (3 tests):** over the cdm and vortex images of R0 and all F2 and F3 rungs, the refit S/N predicts
  correctness better than the oracle S/N (difference of AUCs over the pooled lens-rung rows; bootstrap that
  resamples whole LENSES with all their rungs, stratified by true class, because the same sealed lens appears on
  every rung).
  *Against:* the oracle predicts as well or better.
  *Rows (stated before the tag, re-audit L5):* R0 and the three F3 rungs contribute every cdm and vortex lens
  (2,500 per class); the three F2 rungs contribute the first 1,000 lenses per class, the pre-stated information
  subset of §4. A row whose information value is not finite (for example a failed refit) is dropped from the
  statistic and the count of dropped rows is reported; the same rule applies to C2 and P-6.
- **P-4 (3 tests):** on F5-fiducial the gap on cdm predictions exceeds its R0 value, G_cdm(F5) − G_cdm(R0) > 0
  (paired bootstrap): models stay confident when they say "cdm" on images that carry no signal once the lens is
  refitted (flat-prior refit S/N). For an observer who knows the benchmark's FIXED lens, the prior-aware S/N of the
  same images stays high (design runs), so P-4 is about confidence relative to the lens-marginalised signal, and the
  paper states both yardsticks. *Against:* not larger.
- **P-5 (3 tests):** after temperature scaling fitted on R0 validation, the gap on vortex predictions on F3-large
  is still positive (bootstrap). The ensemble is scaled AFTER pooling: one temperature fitted on the ensemble's R0
  validation log-probabilities (§8 item 2); each member, for the robustness rule, with its own temperature.
  *Against:* not positive.

- **P-6 (3 tests; added before the tag, D-083): the title question as a confirmatory test.** On F3-large, over the
  true cdm and true vortex images (all 2,500 lenses per class; rows with a non-finite value dropped and counted),
  the prior-aware S/N (`snr_prior`, the yardstick of §4 for F3) predicts the ensemble's correctness better than the
  ensemble's own confidence (its maximum predicted probability): AUC(S/N → correct) − AUC(confidence → correct) > 0,
  one-sided, bootstrap over whole lenses stratified by true class (`lenser.evaluate`, kind
  `information_vs_confidence`). The two AUCs are also reported per true class (descriptive), so that a positive
  result driven by one class alone is visible. Images flagged as non-linear (`prior_nonlinearity_max`) are included; a secondary
  analysis excludes them. *Against:* the difference is not positive, i.e. the model's confidence already ranks its
  errors at least as well as the physical yardstick. Why it was added: the earlier family had no test linking the
  model's confidence to the information limit, which is the paper's central question; comparing confidence within
  low-S/N subgroups would condition on the true class (the flaw D-053 removed), so the test is a comparison of two
  predictors of the same errors, as in P-3.

**Family: 19 tests, Holm at 0.05.** The list lives in a machine-readable file (`configs/prereg_family_v1.yaml`,
WP5); a script prints the count and the Holm levels from it before the tag.

**Secondary families (defined before the tag, re-audit M1; each Holm-corrected within itself at 0.05; none can
support an abstract claim alone; differences are two-sided, 2,000 resamples, same resampling unit as §6):**
- S1, one family per metric (NLL, Brier, accuracy, AUGRC, failure-detection AUROC): the change from R0 on each of
  the 20 other rungs, for each of the 3 ensembles (60 tests per family).
- S2, calibration: top-label ECE above its noise floor (consistency resampling, §4) on each of the 21 rungs for each
  of the 3 ensembles (63 tests).
- S3, P-3 repeated with the prior-aware S/N in place of the refit S/N (3 tests); P-6 excluding non-linear images,
  i.e. images with `prior_nonlinearity_max` > 1 (the point where the non-linear residual is as large as the linear
  term itself, the definition's own scale; an image whose value is undefined, e.g. a parameter that leaves the
  image unchanged, counts as non-linear and is excluded too; the share excluded is reported) (3 tests); P-1 at F3-small and F3-medium
  (6 tests): one family of 12.
- S4, C2's share below S/N √10 and below S/N 10 on F5-fiducial (2 tests).
- S5, fixes (P6): for each fix and each rung it applies to, the change in NLL and in ECE relative to its
  uncorrected baseline (one family per fix). Baselines: fixes 1, 3, 4 and 5 against the uncorrected ensemble of
  the same architecture and the same seeds: the 5-seed ensemble for fixes 1, 3 and 5 (fix 3 against the
  ResNet-18-pretrained one), and for fix 4 (3 seeds, `configs/p6_fixes_v1.yaml`) the ResNet-18-pretrained ensemble of seeds 0-2;
  fix 2 (the ensemble itself) against the mean of its members' single-model values.
Descriptive only (no test): the lensing-blind floor and worst-group tables (§7), per-seed results, the
ideal-observer ceiling, P-6's statistic on every other R0-grid rung, and a pooled description of correctness and
confidence against log S/N with and without rung terms.

**Earlier list of secondary results (kept for the record; now organised by the families above):**
NLL, Brier, accuracy and AUGRC differences from R0 for every rung and architecture; calibration tests above the
noise floor; P-3 repeated with the prior-aware S/N; P-1 at the small and medium severities (dose-response);
the lensing-blind floor and worst-group results (§7); per-seed results.

## 6. Statistics

- Paired bootstrap with 10,000 resamples, stratified by class, for confirmatory differences on the same images
  (enough resolution for the smallest Holm level); 2,000 for secondary intervals. Exact McNemar for accuracy.
  The resampling unit is the sealed LENS: when a statistic pools several rungs (P-3), a lens's rows on all rungs
  are resampled together (`lenser.confirmatory`).
- Bootstrap p-values are percentile-bootstrap p-values: p = (1 + number of resamples that do not show the effect)
  / (B + 1), consistent with the reported interval. A resample in which the statistic is undefined (for example
  no image predicted as the class) counts as not showing the effect, and the number of such resamples is reported.
  A test whose statistic is undefined on the data as a whole counts as NOT supported (p = 1), with the reason
  reported (`lenser.evaluate.run_family`).
- Seeds: every result is given for the ensemble and for each seed. A supported model hypothesis is called
  **robust** only if, in addition, its point estimate has the hypothesised direction for at least 80% of the
  ensemble members (4 of 5; 3 of 3 if the allowed 3-seed cut of §2 is used). For P-1 the direction means both parts:
  accuracy lower AND gap larger. C2 involves no model and is not subject to the rule (`lenser.evaluate.run_family`).
- Random seeds of all resampling are derived from the names of the model, rung and test (hash), not typed.

## 7. Shortcut controls (U8)

1. **Lensing-blind floor:** a multinomial logistic model on scalar statistics of the model-input images (total
   flux, second-moment ring radius, ellipticity of the light, pixel quantiles, an 8-bin radial profile; peak flux is
   dropped because it is 1 for every min-max scaled image), trained on the final R0 training split, evaluated on
   every rung. Features and penalty: `configs/p4_lensing_blind_v1.yaml` (committed before the tag).
2. **Worst group:** per class × Einstein-radius tercile on F3 (terciles from the rung's own recorded Einstein
   radii): accuracy over images of the true class, gap over images predicted as the class (`group_table`).
3. **Paired flips:** share of test lenses whose predicted class changes between R0 and each F3 severity.
Saliency maps are not evidence and are not produced. Further controls are in `docs/later.md`.

## 8. Fixes (P6, U10), each fitted only on data this plan allows

1. Temperature scaling on R0 validation logits (all models).
2. Deep ensemble of the 5 seeds (all architectures).
3. Realism augmentation (PSF and noise drawn from the F1/F2 ranges; registered training seeds): ResNet-18
   pretrained only, 5 seeds.
4. One domain-adaptation method (DANN) with unlabelled images from a separate registered target split, never
   from sealed sets: ResNet-18 pretrained only, 3 seeds.
5. Condition-aware temperature (a function of recorded PSF width and noise level), fitted on validation sets
   rendered at F1/F2 severities from registered validation seeds.
Exact settings of fixes 3-5 (draw rule, DANN target and hyperparameters, temperature form, fit data, the rungs
each fix applies to, and how rungs inside a fix's training conditions are labelled) are fixed in D-078, D-084, `configs/p4_fix_data_v1.yaml` (data) and `configs/p6_fixes_v1.yaml` (every training and
fitting setting, including those D-078 left open); their training-side images are hashed and leakage-checked before the tag.
Comparisons of fixes are secondary except P-5. The architecture for fixes 3 and 4 is fixed here to avoid choosing
it after seeing results.

## 9. U11 (real lens images)

A separate, explicitly EXPLORATORY report after P5 (label-free: confidence and abstention distributions only),
on HST cutouts of known lenses chosen from `docs/research/P4_research_U8_U11_N5.md` once their references and
terms have passed the scripted checks. Not part of any family; the paper may not call it a validation.

## 10. Seals, tags, order of events

1. Work packages WP1-WP5 of `docs/P4_build_plan.md` (code, tests, cost estimate, design run for F6).
2. Record the content hashes of the final training and validation images (`scripts/p4_training_hashes.py`,
   `configs/p4_final_data_v1.yaml`; the images follow from their registered seeds, so they can be hashed now; the
   training job later re-renders them and must reproduce the same digests).
3. Generate every sealed test set from registered seeds (`scripts/p4_ladder.py generate`; Kaggle CPU sessions, which
   Srijeet allowed on 2026-11-16, or the Mac, resumable), seal it (`seal` refuses incomplete, mixed, edited or
   dirty sets, and a config that is not committed), check it against the training hashes (`disjoint`, which first
   verifies every seal and writes a results file), commit every `SEAL.json`.
4. Remove the draft banner; Srijeet's explicit yes (given as a standing delegation, D-089); tag `prereg-v1`; push the tag.
5. Train the final models (§2) on Kaggle GPU (re-rendered training data must match the digests of step 2), write
   `models/FROZEN_MANIFEST.json`, commit; tag `models-frozen-v1` on a later commit; push.
6. Only then evaluate: open every rung through `lenser.seal.open_sealed_set`, read it with
   `lenser.evaluate.load_sealed_rung`, load models only through `frozen_model_path`, compute the family with
   `lenser.evaluate.run_family` (inputs validated first; only a genuinely undefined statistic counts as p = 1).

## 11. What counts as post hoc

Any rung, severity, metric, model, subgroup or test not listed here; any change after the tag. Post-hoc analyses
are reported in a separate, labelled section and cannot support claims in the abstract.
