# Stage 2 pre-registration (DRAFT v0.2, not tagged)

Status: DRAFT v0.2, 2026-11-24 (D-127, D-133). It becomes binding only when committed in final form and tagged
`prereg-v2`, together with: the `SEAL.json` files of the fresh v2 ladder; the content hashes of every stage-2 training
and validation set; the power file `results/p6/power_v2.json`; and the frozen M1-M4 settings' results on the v1
development set (§9). All of these must exist before any stage-2 method or model is evaluated on any v2 image. Until
then everything here may change, and every change is recorded in `docs/decisions.md`. Draft v0.1 was reviewed by an
independent reviewer; its findings and the changes they caused are in D-133.

## 0. Question and status of the claims

Stage 1 (`prereg-v1`) found that these classifiers do not know when they are wrong under realistic shifts, and that
its five registered repairs mostly did not change that (D-115 to D-132). Stage 2 asks:

> **Q2.** On fresh images of shifts the models were not trained on, can a classifier of this kind give useful
> probabilities and abstain when it should, and does a post-hoc method on the frozen models or retraining on a broader
> simulator do it? (The shift DEFINITIONS were seen during development: §8. Only the images are new, plus a small
> family of novel shifts, §2.)

Outcome labels, the only ones the abstract may use, per method and architecture: **fixes**, **helps but does not fix**,
**no detectable effect**, **harms** (§5).

## 1. Units, methods and checks

- **M0 baseline:** the 15 frozen stage-1 models as 5-seed ensembles per architecture (resnet18_scratch, resnet18_pt,
  vit_tiny), uncorrected. On v2 it also serves as a registered REPLICATION of the stage-1 headline (C022): on most
  shifted rungs its overall Brier is at or above the uniform reference.

Post-hoc methods (frozen models, CPU):
- **M1 feature-gated abstention.**
  - Features: penultimate, after global pooling (ResNet 512-d before `fc`; ViT timm pre-logits, 192-d), float32,
    eval mode.
  - Fit: class Gaussians with one tied covariance, plus a background Gaussian over all features, fitted on the FINAL
    R0 TRAINING split (p4_final_v1 split 0, re-rendered and hash-checked). Ridge 1e-6 * tr(Sigma)/d on each
    covariance.
  - Member score: min over classes of (class Mahalanobis distance minus background distance).
  - Ensemble score: the mean over members of each member's score converted to its rank among the R0-validation
    scores (split 1).
  - The probabilities are M0's. M1 changes only which images are answered.
  - Descriptive comparator (no test): the plain class Mahalanobis distance. The relative score flags images unfamiliar to
    every class but typical overall; points far out in every direction are partly cancelled (D-134).
- **M2 last-layer Laplace.**
  - Last layer only, full generalised Gauss-Newton on the final R0 training split.
  - Isotropic prior precision chosen from 41 log-spaced values in [1e-4, 1e4] by R0-validation NLL; probit
    predictive.
  - Applied per member, then pooled. Library and version pinned in the stage-2 config (implementation from
    `laplace-torch` or an in-repo equivalent, tested against a closed-form case).
- **M4 calibrate then pool.** Each member scaled by its own R0-validation temperature (the stage-1 fix-1
  temperatures), then pooled.
- **M3 guarded condition temperature (secondary, descriptive; no confirmatory family).**
  - Form: log T = log T_val + softplus(beta) * max(0, ln(psf/0.087)) + softplus(gamma) * max(0, ln(sigma/0.01)),
    with T_val per member as in M4, pooled after scaling.
  - Fit: beta and gamma per member by L-BFGS-B from 0, gtol 1e-8, at most 500 iterations, on mean NLL with each of
    the 7 conditions weighted equally. Data: a FRESH val_shift set (stage-2 split 3, 3,000 per class, the stage-1
    conditions).
  - Scope: applies to the R0-grid rungs. On F3-F6, M3 equals M4 by construction; F1/F2 are "fitted at the rung's own
    condition". So M3 has no unseen-shift evidence and is reported descriptively only.

Retrained models (Kaggle T4 GPU):
- **M5 domain-randomised training.** resnet18_pt with the recipe of `configs/p4_final_models_v1.yaml` unchanged, 5
  seeds, 30,000 training + 3,000 validation images per class (stage-2 splits 0 and 1). Per image:
  - PSF FWHM: keep 0.087" with probability 0.25, else log-uniform on [0.06", 0.8"].
  - Background rms: keep 0.01 with probability 0.25, else log-uniform on [0.005, 0.16].
  - Source amplitude (sets the contrast after min-max scaling, D-130): keep 20 with probability 0.25, else
    log-uniform on [5, A_hi]. Amplitudes on the instrument grids are in other units, so the range is defined by the
    contrast it produces. The statistic is the median over images of the per-image median of the min-max-scaled
    pixels. A_hi is the R0-grid amplitude at which this statistic equals half its value on F7_hst_f160w images of
    the same design split, found by bisection on design split 5 (`scripts/p6_stage2_design.py`, D-135; §8 item 6).
  - Lens population (drawn per image by the simulator): main-halo log10-mass sigma 0.3, ellipticity sigma 0.3,
    shear sigma 0.12, all wider than F3_lens_large.
  - Sources: smooth Sérsic only.

  Checkpoint: best NLL on the randomised validation split. Families "covered by randomisation": F1, F2, F3. Families
  "contrast-covered": F7, R4a. Unseen families for M5: F4, F5, F6, R4b, and the novel family N.
- **M6 = M5 + M1** (M1's procedure on the M5 models; its Gaussians fitted on M5's own training split).

Checks that are not repairs (descriptive unless stated):
- **K1 achieved in-domain reference.** One resnet18_pt per family at its most severe rung (F1_psf_0.6, F2_noise_x8,
  F3_lens_large, F4_cosmos with galaxies from buckets 0-7, R4a with galaxies from buckets 0-7), trained on 30,000 per
  class of that rung's own distribution with the M5 recipe, 1 seed. It is a lower bound on what a network of this
  kind can reach when the shift is seen, not a ceiling.
- **K2 realistic-CDM separability.** resnet18_pt trained 3-class at F5_pyhalo_0.025 conditions (no_sub, pyHalo CDM,
  vortex), 30,000 per class, 3 seeds. Statistic: the cdm-vs-no_sub AUROC on fresh images (2,500 per class) of the
  pooled 3 seeds, with a seed-and-image bootstrap interval. "Separated by this network" if the lower bound is
  above 0.65; "not separated by this network" if the upper bound is below 0.55; "inconclusive" otherwise.

## 2. Test data: the fresh ladder v2

- Every rung of `configs/p4_ladder_v1.yaml` unchanged in definition, rendered from the stage-2 base seed 20261301,
  split 4, 2,500 lenses per class. Splits are registered in `configs/split_registry.yaml` before rendering.
- **Real galaxies** for F4/R4 come from COSMOS hash bucket 8. No stage-1 test used it; it was the validation pool,
  used only in a model-free P4 design run. No stage-2 component may use bucket 8 for training or validation.
- **Novel family N** (never examined in any form before this plan):
  - N1: a lumpy source (`source_knots: 4`, the simulator's compact-knot source). Physically important because source
    structure can mimic substructure.
  - N2: combined blur and noise (psf 0.3", background rms 0.03), a combination present in no fit or training set.
- **Control rungs** (a mechanism family, M0 only; procedures run on design split 5 and committed before the tag):
  - C1: each R0 image resampled onto the Euclid VIS pixel grid (0.101") and back to the R0 grid with the instrument
    rungs' code (`lenser.sim.resample`). It isolates the resampling step (D-135).
  - C2: F7_euclid_vis with extra Gaussian noise added after resampling, at the rms where the contrast statistic (the
    median over images of the per-image median of the min-max-scaled pixels) equals R0's, found by bisection on design
    split 5 (`scripts/p6_stage2_design.py`). It isolates contrast.
- Every v2 set is sealed (`SEAL.json`) and leakage-checked by content hash and galaxy id against: all stage-1
  training, validation, fix and test sets; and all stage-2 training, validation and design sets (M5, K1, K2, the
  fresh val_shift). All hashes are recorded before the tag.

## 3. Metrics

- **Primary: worst-class Brier**, the largest over the three true classes of the class-mean Brier score. It cannot
  be met by softening one class's errors while the other two are untouched (the F5/F6 trap of overall Brier).
- Secondary: overall Brier with the uniform reference 2/3 and the lensing-blind floor's Brier; exact NLL and NLL
  with the stage-1 floor; accuracy; confident-error rate (share of errors with confidence > 0.9); top-label ECE (15
  equal-mass bins) with the share of collapsed members beside it.
- **Abstention (M1, M6):** primary AUGRC (area under the generalised risk-coverage curve, the stage-1 abstention
  metric) against M0's (M6: M5's) ensemble softmax max-probability. Beside it: realised coverage and selective risk
  at the R0-validation 80% threshold; selective risk at matched realised coverage per rung; predictive entropy and
  ensemble mutual information as further comparators.
- Descriptive: split-conformal APS prediction sets at 90%, fitted on R0 validation (coverage and mean set size per
  rung), to show what coverage guarantees do under these shifts.

## 4. Statistics

- **Comparisons:**
  - M1, M2 and M4 each against M0 (same architecture and seeds).
  - M5 against M0 resnet18_pt; M6 against M5 (abstention).
  - **Head-to-head:** M5 against the probability-changing post-hoc method (M2 or M4) with the lower mean worst-class
    Brier on resnet18_pt over the shifted rungs of the v1 DEVELOPMENT set, computed and committed before the tag (§9).
    The pick is computed by `scripts/p6_stage2_stats.py` on the development methods file (`head_to_head_pick`; an
    exact tie goes to M4, the simpler method); the confirm run reads it from that committed file (`--pick`). Settings
    in `configs/p6_stage2_tests_v1.yaml` (D-146). Its per-rung labels say where M5 is better or worse; it has no
    family verdict and no R0 test of its own (M5's R0 test is against M0).
    M1 does not change probabilities; its counterpart is M6 (M1's procedure on M5), compared with M5 on AUGRC.
  - **H-M5c (§5):** M5 against the stage-1 fix-3 ensemble (same architecture, seeds and recipe) on F7_euclid_vis and
    R4a, worst-class Brier, its own family of 2 tests with Holm at 0.05; the "fixes" bound at 0.05/2 (one-sided). The
    fix-3 models enter `models/FROZEN_MANIFEST_v2.json` as the comparator (taken from `models/FIXES_MANIFEST.json` at
    `fixes-frozen-v1`) and are run on v2 by `scripts/p6_stage2_methods.py --models fix3` (D-146).
- **Test:** two-sided paired bootstrap over images, stratified by true class, and clustered by source galaxy on the
  F4 and R4 rungs. Same image indices in both arms; models fixed; B = 20,000 resamples.
- **Seed rule (replaces the seed bootstrap; 5 seeds give too few distinct multisets):** a "helps" or "harms" verdict
  also requires the same direction for at least 4 of 5 members, comparing member i of the method with member i of
  the comparator. For M5 against M0 the pairing is by seed index; it is arbitrary but fixed here.
- **Families and multiplicity:**
  - Each method's family is 20 shifted rungs x its architectures: 60 tests for M1, M2 and M4; 20 for M5, M6 and the
    head-to-head. The novel family N (2 rungs) is added to every family.
  - Holm at alpha = 0.05/3 within each of M1, M2 and M4, and at alpha = 0.05/3 within each of M5, M6 and the
    head-to-head.
  - Control family: 2 tests x 3 architectures, Holm at 0.05.
  - The smallest attainable two-sided p, 2/20,001 (about 1e-4), is below 0.0167/62 (about 2.7e-4).
- **No harm on R0 (non-inferiority, every method):** the upper 95% bound of the R0 worst-class Brier change is below
  +0.01, and the upper bound of the R0 accuracy drop is below 1.0 percentage point.
- Secondary metrics are reported without tests and cannot support a claim. K1 is descriptive. K2 uses its own
  registered reading (§1).

## 5. Success criteria

- A method **helps** on a rung if its worst-class Brier (AUGRC for M1/M6) is significantly lower than its
  comparator's after Holm and the seed rule holds. It **fixes** the rung if, in addition, its worst-class Brier is
  below 0.60 (a Brier skill of at least 0.10 against the uniform guess): the one-sided upper bootstrap bound at level
  alpha/m (the family's alpha divided by its size; conservative) lies below 0.60. M1/M6 fix a rung if their selective
  risk at the R0 80% threshold is below that of an abstainer that drops a random 20% (the overall error rate), minus
  0.05. M1 and M6 do not change probabilities, so they have no R0 Brier test; their R0 rule is not applicable.
- **Families:** a factor family (F1 ... F7, R4a, R4b, N; 10 families) is fixed if a majority of its severities are
  fixed.
- **Verdict:**
  - "Yes, post hoc": one named post-hoc method fixes at least 5 of the 10 families on resnet18_pt and at least 3 on
    each other architecture, and passes the R0 rule.
  - "Yes, by retraining": M5 or M6 fixes at least 3 of its 5 unseen families (F4, F5, F6, R4b, N) and passes the R0
    rule. Fixes on F1-F3, F7 and R4a are reported separately as covered.
  - "Which kind": decided by the head-to-head.
  - Anything else is reported with the per-rung labels.
- **H-M5c:** on F7_euclid_vis and R4a, M5's worst-class Brier is below 0.60 and significantly lower than that of
  the stage-1 fix-3 ensemble (PSF and noise randomisation only; same architecture, seeds, recipe and data size),
  evaluated on v2. Supported if BOTH rungs are labelled "fixes" in the H-M5c family (§4); otherwise the two labels
  are reported. The mechanism (contrast or the other axes) is read from the control family, not from H-M5c.

## 6. Order of events

1. Final plan, configs, the data registry entries, and the hashes and leakage checks of every stage-2 training,
   validation and design set are committed. The power file `results/p6/power_v2.json` is committed: the smallest
   detectable worst-class-Brier change under this test and Holm, with seed spreads from the v1 development set.
   The frozen M1-M4 settings' development results on v1 are committed (§9). The v2 ladder is rendered and sealed.
   The seal API is extended and tested for `prereg-v2` and `models-frozen-v2`.
2. Tag `prereg-v2` and push it.
3. Train M5, K1 and K2. Write `models/FROZEN_MANIFEST_v2.json` with `scripts/p6_freeze_v2.py` (every run clean,
   from its registered config, complete, and trained from a commit descending from `prereg-v2`; plus the five
   fix-3 models as H-M5c's comparator), commit it, then tag `models-frozen-v2` on a strictly later commit.
4. Only then evaluate any method on any v2 image, through the extended seal API.

## 7. Compute plan and cut rule (projections)

- **GPU:** M5 about 6.5 T4-hours (5 seeds); K1 about 6 (5 rungs, 1 seed); K2 about 3.6 (3 seeds); stage-1 fix 3
  about 6.3. Total about 22, within one weekly quota only if nothing fails.
- **Cut rule if the quota forces a cut:** K1 shrinks to F3_lens_large, F4_cosmos and R4a. Then K2 drops to 1 seed,
  which makes it "inconclusive" by definition. M5 always keeps 5 seeds.
- **CPU (Mac and Kaggle CPU):** the v2 ladder (about the v1 generation cost), the stage-2 training sets (realistic-CDM
  and real-galaxy renders are the slowest), M1-M4, the evaluation.

## 8. What was chosen by looking at the stage-1 (development) results

Every item below was chosen AFTER seeing stage-1 sealed results (decisions in brackets):
1. Worst-class Brier as primary, overall Brier with the uniform reference, exact NLL beside the clipped one (collapse,
   clip and F5/F6 effects; D-127, D-128, D-133).
2. The image bootstrap with a 4-of-5 seed rule (seed variance ignored in S5; D-127, D-133).
3. M3's guard and monotone form (fix 5 sharpened clean-looking images; D-122, D-126).
4. M4, calibrate then pool (fix 1's order effect; D-128).
5. M1 and M6, feature-gated abstention (D-130).
6. M5's contrast axis, its source-amplitude range, H-M5c and the control rungs (instrument contrast mismatch; D-130).
7. K2 (realistic-CDM images lie nearest the no_sub class in feature space; D-130).
8. Not taking DANN, test-time batch-norm statistics, TENT, SWAD or a shortcut-control model into stage 2. DANN's
   features stayed fully separable (D-132). TENT sharpens, the wrong direction here. BN statistics are transductive
   and ResNet-only. SWAD and shortcut control were dropped for scope; they go to `docs/later.md`.
9. The timing of stage-1 fix 3: the GPU quota allowed it to be trained before `prereg-v2` (D-139), as registered in
   stage 1. It is frozen (`models/FIXES_MANIFEST.json`, tag `fixes-frozen-v1`) as soon as it finishes, but no fix-3
   or fix-4 model is shown any sealed set (v1 or v2) before `prereg-v2` exists. So none of their sealed results can
   inform this plan (D-146). Their v1 sealed evaluation then follows A5 unchanged.

None of these choices used a v2 image.

## 9. Development results committed before the tag

The frozen settings of M1, M2 and M4 (and M3, descriptively) are run once on the v1 development set and committed
before the tag. Any later change to a setting is then visible in git and is listed in §8.

## 10. Exploratory (labelled exploratory, not confirmatory)

M1 and M5 on the U11 real images under amendment A3's protocol (label-free). An M5 variant without contrast
randomisation, and M5 on vit_tiny, are left to `docs/later.md` unless GPU time remains after §7.
