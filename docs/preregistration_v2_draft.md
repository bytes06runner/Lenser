# Stage 2 pre-registration (DRAFT, not tagged)

Status: DRAFT, written 2026-11-24 (D-127). It becomes binding only when committed in final form and tagged
`prereg-v2`, together with the `SEAL.json` files of the fresh v2 ladder, before any stage-2 method is evaluated on
any v2 image. Until then everything here may change, and every change is recorded in `docs/decisions.md`.

## 0. Why there is a stage 2, and what it may claim

Stage 1 (`prereg-v1`) answered "do these classifiers know when they are wrong under realistic shifts?" with a
registered "mostly no", and tested five registered repairs. Several repairs failed in ways the literature predicts
(`docs/research/P6_stage2_research.md`). Stage 2 asks the follow-up question:

> **Q2.** Can a classifier of this kind be made to give useful probabilities and to abstain when it should, on
> realistic shifts it has NOT seen, and which kind of method does it: post-hoc methods on the frozen models, or
> retraining on a broader simulator?

Stage-2 methods were chosen AFTER the stage-1 results were known. That is legitimate only because:
(a) the stage-1 sealed sets are declared a DEVELOPMENT set for stage 2 (every choice made by looking at them is
listed in §8), (b) the confirmatory evaluation uses a FRESH ladder (§2) that no person or model has seen, sealed
before the tag, and (c) every method is fully specified here before that evaluation.

## 1. Units and methods

Baseline **M0**: the 15 frozen stage-1 models, as 5-seed ensembles per architecture, uncorrected.

Post-hoc methods on the frozen models (no new training; CPU):
- **M1 feature-gated abstention.** Relative Mahalanobis score on penultimate features, Gaussians fitted on the final
  R0 training features; the model abstains when the score exceeds the threshold that keeps 80% of R0-validation
  images (the stage-1 coverage target). Evaluated as selective risk at that coverage and as risk-coverage curves.
- **M2 last-layer Laplace.** Gaussian posterior over the last layer (generalised Gauss-Newton), prior precision
  chosen by R0-validation NLL, probit predictive.
- **M3 guarded condition temperature.** log T = log T_val + softplus(b' ln(psf/0.087)) + softplus(c' ln(sigma/0.01)),
  T_val the R0-validation temperature, so T >= T_val always and T grows monotonically with blur and noise. Fitted on
  a FRESH val_shift split (new split id), not the stage-1 val_shift images.
- **M4 calibrate then pool.** Each member scaled by its own R0-validation temperature, then pooled.

Retrained models (GPU; Kaggle T4):
- **M5 domain-randomised training.** resnet18_pt, recipe unchanged, 5 seeds, trained on a simulator that draws per
  image: PSF width, noise level, the lens population (main-halo mass, ellipticity, shear) over ranges wider than the
  F1-F3 rungs, AND the source brightness (so the image contrast after min-max scaling varies; D-130 found a contrast
  mismatch on the instrument rungs). Real galaxies, realistic subhalo populations, line of sight and instrument grids
  are NOT in its training, so F4-F7 and R4 stay unseen shifts for M5. F1-F3 are labelled "covered by
  randomisation". Registered hypothesis H-M5c: contrast randomisation alone lifts M5 above the uniform reference on
  the instrument rungs (F7, R4a) although it never saw an instrument grid.
- **M6 = M5 + M1** (feature-gated abstention on the domain-randomised ensemble).

Checks that are not repairs:
- **K1 in-domain ceiling.** One resnet18_pt per key rung family (F1, F2, F3, F4, F5, R4a), trained on fresh renders
  of that rung's own distribution: the best accuracy and Brier a network of this kind reaches when the shift is
  seen. It turns "the information is there" into an empirical statement.
- **K2 pyHalo separability.** A resnet18_pt trained on no_sub vs realistic-CDM (pyHalo) images at R0 conditions.
  If its cdm-vs-no_sub AUC on fresh images is not above chance (§5), the stage-1 F5 failure is reported as "not
  separable at this image quality": low confidence is then the correct behaviour, not a repair target.

## 2. Test data: the fresh ladder v2

- The rung definitions of `configs/p4_ladder_v1.yaml` unchanged, with a new `base_seed` and new split ids
  (registered in the dataset registry before rendering), 2,500 lenses per class per rung as in v1.
- Real galaxies for F4/R4 from COSMOS hash bucket 8, which no stage-1 test used (bucket 9 was the v1 test pool;
  buckets 0-7 are training galaxies). Bucket 8 was used only in a P4 design run (`configs/p4_design_r4_v1.yaml`); it
  is then no longer available for validation.
- Control rungs (to be fixed after the development diagnostics, D-129): R0 images rendered on the Euclid pixel grid
  and resampled back (separates resampling from the instrument's noise and PSF), and an instrument rung with S/N
  matched to R0.
- Every v2 set is sealed (`SEAL.json`), leakage-checked against all training, validation and v1 sets by content
  hash and galaxy id, and its seals are committed before `prereg-v2`.

## 3. Metrics

- **Primary: Brier score** (proper, bounded, not dominated by a few confident errors), with the uniform-guess
  reference 2/3 shown on every rung.
- Secondary: NLL computed exactly in log space (and with the stage-1 floor, for continuity); selective risk at 80%
  coverage and the area under the risk-coverage curve (for M1, M6 and the softmax-confidence baseline); top-label
  ECE (15 equal-mass bins) reported only with the share of collapsed members beside it.
- Accuracy and the lensing-blind floor beside every result.

## 4. Statistics

- Each method against M0 (same architecture, same seeds), per rung, two-sided paired bootstrap resampling BOTH the
  seeds and the images (stratified by true class), 10,000 resamples, Holm within each method's family.
- Confirmatory families (primary metric only; secondary metrics are reported without tests):
  M2, M3, M4: Brier, 3 architectures x 23 rungs (21 ladder rungs + 2 control rungs) = 69 tests each.
  M1: selective risk at 80% coverage, against softmax-confidence abstention at the same coverage, 69 tests.
  M5, M6: Brier (M6: selective risk), resnet18_pt only, 23 tests each.
  The smallest attainable two-sided p with 10,000 resamples (about 2e-4) is below 0.05/69, so every family can reject
  (the A1/A5 lesson).

## 5. Success criteria (to be finalised)

- A method "helps on a rung" if its Brier is significantly lower than M0's after Holm. It "fixes" a rung if, in
  addition, its Brier is below the uniform reference with the whole 95% interval below it.
- Q2 is answered "yes, post hoc" if a post-hoc method fixes at least half of the unseen-shift rungs for every
  architecture without significantly hurting R0; "yes, by retraining" likewise for M5/M6 on rungs it did not see;
  "no" otherwise. Partial outcomes are reported as such.
- K2: separable if the AUC's 95% interval lies above 0.6 (threshold to be justified before the tag).

## 6. Compute plan (projections)

Fresh ladder and fresh val_shift: CPU (Mac and Kaggle CPU sessions). M1-M4: CPU. M5: about one Kaggle GPU session
(5 seeds). K1: a few GPU-hours. K2: about one GPU-hour plus pyHalo rendering on CPU. Stage-1 fix 3 (registered) runs
first, in its own session.

## 7. Post-hoc rules

Anything not listed here is labelled post hoc. No method, threshold or metric is changed after any v2 result.

## 8. What was chosen by looking at the stage-1 (development) results

Every item below was chosen AFTER seeing stage-1 sealed results (decisions in brackets):
1. Brier as the primary metric, exact NLL beside the clipped one, and the uniform reference (collapse and clip
   effects, D-127, D-128).
2. The seed-and-image bootstrap (seed variance ignored in S5, D-127).
3. M3's guard T >= T_val and its monotone form (fix 5 sharpened clean-looking images, D-122, D-126).
4. M4, calibrate then pool (fix 1's order effect, D-128).
5. M1 and M6, feature-gated abstention, and the expectation that it helps the ResNets more than the ViT (D-130).
6. The contrast axis in M5's randomisation, H-M5c and the control rungs (instrument contrast mismatch, D-130).
7. K2 (realistic-CDM images sit nearest the no_sub class in feature space, D-130).
8. Not choosing DANN for stage 2 (its features stayed fully separable, D-132).
None of these choices used a v2 image; the v2 ladder is rendered and sealed only after this plan is final.
