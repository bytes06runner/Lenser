# Pre-registration (P4) — DRAFT, NOT FROZEN

> **Status: DRAFT written 2026-11-16 by Account B for Srijeet's review.** The tag `prereg-v1` does **not**
> exist. Nothing here binds until Srijeet approves, the open items (§10) are settled, the sealed test sets are
> generated and their `SEAL.json` committed, and the tag is created and pushed (rules 2, 3). Every number cited
> comes from a committed results file; this draft types none.

## 1. Question

Do dark-matter substructure classifiers trained on DeepLense-style simulations **know when they are wrong**
when images become more realistic? Specifically: do accuracy, calibration and abstention behaviour degrade,
factor by factor, as realism increases, and do they follow the **physically available signal** (the information
limit, `lenser.information`) or something else? Do common fixes restore honest confidence, or only accuracy?

## 2. Training distribution (R0) and models (U1)

- **R0 = the DeepLenseSim Model I recipe as coded** (`deeplensesim_model_I`): the benchmark as practitioners use it.
- **Models (frozen at `models-frozen-v1`):** ResNet-18 from scratch; ResNet-18 ImageNet-pretrained (`resnet18_pt`);
  ViT-Tiny ImageNet-pretrained. **5 seeds each.** Training recipe: **OPEN (§10.1)**, to be chosen from the v2
  diagnostic (`configs/p3_baselines_kaggle_v2.yaml`) and the P3 under-training evidence (D-032, D-040); the
  selection rule stays "best validation NLL", never test data.
- **Data:** new registered train/val/test splits (`configs/split_registry.yaml`), disjoint from every P3 split.
  The P3 test sets are NOT reused as sealed sets.

## 3. The ladder (U7): one factor at a time, several severities, then combined

Every rung's test set re-renders the **same sealed R0 test lenses** (same seeds, registered as test pairings),
changing only the named factor, so per-image paired comparisons with R0 are possible. Image grid fixed at
R0's (150 × 150 pixels of 0.05″) unless stated.

| Factor | Setting varied (simulator field) | Severities (OPEN §10.2 for exact values) | Why |
|---|---|---|---|
| F1 blur | `psf_fwhm` | R0 value, then three wider PSFs up to Euclid-VIS-like seeing (`instrument_settings("euclid_vis")`) | instrument resolution |
| F2 noise | `background_rms` and exposure time | R0, then 2×, 4×, 8× noise | depth |
| F3 lens-model diversity | `main_halo_log10_mass_sigma`, `lens_e_sigma`, `shear_sigma` | 0 (R0), small, medium, large | removes the fixed-lens cue (H2, P-1) |
| F4 source complexity | `source_model`: `cosmos_twin` → `cosmos` (test-pool galaxies) | twin (control) and real galaxy | real sources (U6); twin isolates complexity |
| F5 physical subhaloes | `substructure_model: pyhalo_cdm` (cdm class only) with `pyhalo_sigma_sub` levels | 2-3 normalisations | claim C2 (U4) |
| F6 line-of-sight haloes | `pyhalo_los_normalization` | 0, 0.5, 1 | interlopers (R3 of the brief) |
| F7 instrument | full `instrument_settings` (Euclid VIS, HST F160W), resampled to the R0 grid (`lenser.sim.resample`, flux-conserving bilinear; the interpolation is part of the shift) | 2 instruments | realism as an astronomer means it |
| R4 combined | F1-F4, F6 at their medium severity | 1 | the realistic case |

**Test size:** 2,500 images per class per rung (OPEN §10.3; chosen from `results/p4/power_v2.json`, which gives
per-class AND pooled precision: per-class numbers apply to the class-level predictions P-1, P-2 and class-wise
calibration; audit P3 M1).

## 4. Metrics (U9; estimators fixed here, computed by `lenser.metrics` / `lenser.uncertainty`)

- **Primary (proper scores):** NLL and Brier score on every rung.
- **Calibration:** top-label ECE with **15 equal-mass bins** (`lenser.uncertainty.ece`, binning="equal_mass"), with
  its noise floor from `results/p4/power_v2.json`; and class-wise ECE as implemented in
  `lenser.uncertainty.classwise_ece` (for each class, 15 EQUAL-WIDTH bins of that class's probability over all
  images, averaged over classes). The class-wise estimator's noise floor is NOT yet simulated: an extension of
  `scripts/p4_power.py` must compute it before the tag (re-check N5). A miscalibration is claimed only above the
  relevant floor.
- **Abstention:** risk-coverage curve, AUGRC (primary), AURC and selective accuracy at coverage 0.8 (secondary).
- **Accuracy and macro AUC:** reported, not primary.
- **Information limit** (the refit S/N is an UPPER bound on the fully marginalised S/N within the stated smooth
  model family: the refit starts at the true values and finds a local optimum; re-check N6):
  per image oracle, linearised and refit-marginalised S/N (`lenser.information`,
  nuisance set = the 14 parameters of D-038 for Sérsic sources; for real-galaxy sources a separate nuisance set,
  OPEN §10.4).

## 5. Hypotheses, each with what would count against it

From `docs/research/P3_predictions_before_P4.md` (committed before any shifted evaluation):

- **C1:** in the recipe as coded the substructure is far above the noise for an oracle (supported in P3,
  descriptive: `results/p3/oracle_snr_v1.json`). The second half, that the task is hard because of lens/source
  ignorance rather than noise, is NOT yet established: it is what the marginalised limit and the ladder test.
- **C2:** with a physically normalised CDM population (F5) the cdm-vs-no-substructure signal falls below the
  marginalised limit for most images. *Against:* the marginalised S/N stays above 3 for most F5 images.
- **C3 / P-3:** per-image refit S/N predicts correctness better than oracle S/N (compared by the AUC of each S/N as
  a predictor of correctness, paired bootstrap). *Against:* oracle S/N predicts as well or better.
- **P-1 (shortcut collapse, F3):** vortex accuracy falls with F3 severity while vortex confidence stays high:
  the confidence-minus-accuracy gap on vortex predictions grows (paired bootstrap, R0 vs each severity).
  *Against:* gap does not grow (honest models) or accuracy does not fall (morphology used).
- **P-2:** the cdm class's gap grows less than the vortex class's under F3. *Against:* equal or larger.
- **P-4 (F5):** models trained on R0 stay confident on F5 cdm images that carry no marginalised signal.
- **P-5 (fixes):** temperature scaling fitted on R0 validation does not remove the F3 vortex gap.

## 6. Statistics

- Paired bootstrap (2,000 resamples, stratified by class) for every difference between rungs or methods on the
  same images; exact McNemar for accuracy differences; **Holm correction** over the family listed in §5 and §7
  (family size fixed when the list is final, OPEN §10.5).
- Seed variation: every model reported as mean over 5 seeds plus the 5-seed ensemble; differences must hold
  for the ensemble AND in at least 4 of 5 seeds to be called robust.

## 7. Fixes (P6, U10), each fitted only on data this plan allows

1. Temperature scaling, fitted on R0 validation logits.
2. Deep ensemble of the 5 seeds (scaled after pooling).
3. Realism augmentation during training (PSF and noise draws from F1/F2 ranges, on registered training seeds
   disjoint from all test lenses).
4. One domain-adaptation method (DANN), with unlabelled images from a separate registered target split, never
   from sealed test sets.
5. Condition-aware temperature (a function of recorded PSF width and noise level), fitted on validation sets
   rendered at F1/F2 severities from registered validation seeds.

## 8. Seals, tags, order of events

1. Srijeet approves this plan (§10 closed). 2. Generate every sealed test set from registered seeds on Kaggle,
write `SEAL.json`, commit. 3. Commit this file without the DRAFT banner; tag `prereg-v1`; push the tag.
4. Train the final models (§2), write `models/FROZEN_MANIFEST.json`, commit; tag `models-frozen-v1` on a later
commit; push. 5. Only then evaluate, through `lenser.seal.open_sealed_set` and `frozen_model_path`.

## 9. What counts as post hoc

Any rung, severity, metric, model, subgroup or test not listed here; any change after the tag. Post-hoc analyses
are reported in a separate, labelled section and cannot support claims in the abstract.

## 10. Open items for Srijeet (must be closed before the tag)

1. Final training recipe and epochs for U1. **Proposal (Account B, from committed evidence only):**
   (a) ResNet-18 from scratch: the upstream optimiser recipe of the v2 diagnostic (Adam, one-cycle, up to
   50 epochs), which reproduced the published ResNet-18 on the Kaggle copy within tolerance (C012, post hoc);
   (b) ResNet-18 pretrained and ViT-Tiny pretrained: AdamW with warm-up and cosine decay as in P3, with the
   epoch budget chosen by a short validation-only comparison (30 vs 50 epochs) on the R0 training data before
   freezing; (c) model selection by validation NLL for all; 5 seeds each. GPU-hour estimate printed by `scripts/p4_gpu_estimate.py` (`results/p4/gpu_estimate_v1.json`, shown in
   `docs/generated/P3b_evidence.md`): close to one week of Kaggle GPU quota, so the run may need two weeks or a
   smaller plan (fewer epochs for the pretrained models). It covers final TRAINING only: data generation, the
   30-vs-50-epoch validation comparison and all evaluation come on top (re-check N8). Srijeet decides.
2. Exact severities for F1-F7 (proposal: chosen so that the median refit S/N spans from far above to below 3
   across each factor's severities, computed on a separate registered DESIGN split, never on test lenses:
   `configs/p4_design_severities_v1.yaml` and `_v2`; no model involved).
3. Test size per rung (proposal: 2,500 per class) and total Kaggle cost (estimate to write before generation).
4. Nuisance set for the marginalised limit with real-galaxy sources.
5. The final family of confirmatory comparisons (for Holm).
6. Whether U11 (label-free look at real lenses) is included in P5 or kept as a separate, explicitly exploratory report.
