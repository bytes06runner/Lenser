# Stage 2 pre-registration (v1.0, final)

Status: v1.0, final, 2026-11-29 (D-127, D-133, D-148 to D-151). Binding from the commit tagged `prereg-v2`. That commit also
holds: the `SEAL.json` files of the fresh v2 ladder; the content hashes of every stage-2 training and validation set
and the leakage check over them; the power file `results/p6/power_v2.json`; the GPU projection
`results/p6/gpu_estimate_v2.json`; and the frozen M1, M2 and M4 settings' results on the v1 development set (§9). No
stage-2 method or model is evaluated on any v2 image before this tag (the code refuses, §6). Machine form:
`configs/p6_stage2_v1.yaml` and `configs/p6_stage2_tests_v1.yaml` (the second holds the head-to-head, H-M5c and the
rules added after the second review, D-146, D-148 and D-151). Where the two configs differ, this plan and the tests
config win: the keys `m3` and `metrics.conformal` of the never-edit `configs/p6_stage2_v1.yaml` are unused (§1, §3).
Draft v0.1 was reviewed independently (D-133). The final draft was reviewed again
(`docs/audits/P6_prereg_v2_review.md`; blocking items resolved in D-148) and re-checked
(`docs/audits/P6_prereg_v2_recheck.md`; its two blocking items resolved in D-151).
Any change after the tag is an amendment, recorded in `docs/decisions.md` and labelled in every result it touches.

## 0. Question and status of the claims

Stage 1 (`prereg-v1`) found that these classifiers do not know when they are wrong under realistic shifts, and that
its five registered repairs mostly did not change that (D-115 to D-132). Stage 2 asks:

> **Q2.** On fresh images of shifts the models were not trained on, can a classifier of this kind give useful
> probabilities and abstain when it should, and does a post-hoc method on the frozen models or retraining on a broader
> simulator do it? (The shift DEFINITIONS were seen during development: §8. Only the images are new, plus a small
> family of novel shifts, §2.)

Outcome labels, the only ones the abstract may use, per method and architecture: **fixes**, **helps but does not fix**,
**negligible change** (significant but below the minimum effect, D-151), **no detectable effect**, **harms** (§5).

## 1. Units, methods and checks

- **M0 baseline:** the 15 frozen stage-1 models as 5-seed ensembles per architecture (resnet18_scratch, resnet18_pt,
  vit_tiny), uncorrected. On v2 it also serves as a registered REPLICATION of the stage-1 headline (C022): on each
  architecture, M0's pooled overall Brier is at or above the uniform reference 2/3 on a strict majority of the 20
  stage-1-defined shifted rungs (N excluded). "Replicated" if this holds on every architecture. Point estimates,
  descriptive, as C022 was (`m0_replication` in the tests config).

Post-hoc methods (frozen models, CPU):
- **M1 feature-gated abstention.**
  - Features: penultimate, after global pooling (ResNet 512-d before `fc`; ViT timm pre-logits, 192-d), float32,
    eval mode.
  - Fit: class Gaussians with one tied covariance, plus a background Gaussian over all features, fitted on the FINAL
    R0 TRAINING split (p4_final_v1 split 0, re-rendered and hash-checked). Ridge 1e-6 * tr(Sigma)/d on each
    covariance.
  - Member score: min over classes of (class squared Mahalanobis distance minus background squared distance).
  - Ensemble score: the mean over members of each member's score converted to its rank among the R0-validation
    scores (split 1).
  - The probabilities are M0's. M1 changes only which images are answered.
  - Property of the score (D-134): it flags images unfamiliar to every class but typical overall; points far out in
    every direction are partly cancelled. (The plain-Mahalanobis comparator of the draft is dropped: it has no code
    and no test; `docs/later.md`.)
- **M2 last-layer Laplace.**
  - Last layer only, full generalised Gauss-Newton on the final R0 training split.
  - Isotropic prior precision chosen from 41 log-spaced values in [1e-4, 1e4] by R0-validation NLL; probit
    predictive.
  - Applied per member, then pooled. Implementation: the in-repo `lenser.stage2.LastLayerLaplace`, tested against a
    finite-difference Hessian and the MAP limit (`tests/test_stage2.py`; D-134). No external library.
- **M4 calibrate then pool.** Each member scaled by its own R0-validation temperature, then pooled. The temperature
  is re-fitted by the stage-1 fix-1 procedure (`lenser.uncertainty.fit_temperature`) on the same R0 validation
  images, re-rendered and hash-checked.
- **M3 (dropped before the tag, D-148).** The draft's guarded condition temperature was descriptive only, with no
  confirmatory family and no unseen-shift evidence by construction, and no script ran it on the development set. It
  is removed from stage 2 rather than left as an open fork (`docs/later.md`). The fresh val_shift set (stage-2 split
  3, rendered for M3's fit) stays in the leakage check and is otherwise unused.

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

  Checkpoint: best NLL on the randomised validation split. Families "covered by randomisation": F1, F2, F3, and the
  rung N2 (its psf 0.3" and rms 0.03 lie inside the randomised ranges). Families "contrast-covered": F7, R4a. Unseen
  families for M5: F4, F5, F6, R4b, and N, where N is N1 only for M5 and M6 (D-148).
- **M6 = M5 + M1:** M1's procedure on the M5 models. Its Gaussians are fitted on M5's own (randomised) training split,
  and its rank reference and 80% threshold come from M5's randomised validation split (M5 has no plain R0 training
  distribution). M6 uses M5's probabilities unchanged, so it inherits M5's R0 result.

Checks that are not repairs (descriptive unless stated):
- **K1 achieved in-domain reference.** One resnet18_pt per family at its most severe rung (F1_psf_0.6, F2_noise_x8,
  F3_lens_large, F4_cosmos with galaxies from buckets 0-7, R4a with galaxies from buckets 0-7), trained on 30,000 per
  class of that rung's own distribution with the M5 recipe, 1 seed. It is a lower bound on what a network of this
  kind can reach when the shift is seen, not a ceiling.
- **K2 realistic-CDM separability.** resnet18_pt trained 3-class at F5_pyhalo_0.025 conditions (no_sub, pyHalo CDM,
  vortex), 30,000 per class, 3 seeds. Statistic: the cdm-vs-no_sub AUROC on fresh images (2,500 per class) of the
  pooled 3 seeds, with a seed-and-image bootstrap interval. "Separated by this network" if the lower bound is
  above 0.65; "not separated by this network" if the upper bound is below 0.55; "inconclusive" otherwise. With 3
  seeds the seed resampling has only 10 distinct multisets, so the interval is coarse in the seed direction; the
  image resampling carries most of it. Only `k2_train` and `k2_val` are uploaded to Kaggle (dataset
  `lenser-p6-stage2-k2`); `k2_test` never leaves the Mac.

## 2. Test data: the fresh ladder v2

- Every rung of `configs/p4_ladder_v1.yaml` unchanged in definition, rendered from the stage-2 base seed 20261301,
  split 4, 2,500 lenses per class. Splits are registered in `configs/split_registry.yaml` before rendering.
- **Real galaxies** for F4/R4 come from COSMOS hash bucket 8. No stage-1 test used it; it was the validation pool,
  used only in a model-free P4 design run. No stage-2 component may use bucket 8 for training or validation.
- **Novel family N** (never examined in any form before this plan):
  - N1: a lumpy source (`source_knots: 4`, the simulator's compact-knot source). Physically important because source
    structure can mimic substructure.
  - N2: combined blur and noise (psf 0.3", background rms 0.03). It is on no stage-1 rung and in no post-hoc fit set,
    but it lies inside the randomised training ranges of M5 and of stage-1 fix 3, so it is unseen only for the
    post-hoc methods (D-148).
- **Control rungs** (a mechanism family, M0 only; procedures run on design split 5 and committed before the tag):
  - C1: each R0 image resampled onto the Euclid VIS pixel grid (0.101") and back to the R0 grid with the instrument
    rungs' code (`lenser.sim.resample`). It isolates the resampling step (D-135).
  - C2: F7_euclid_vis with extra Gaussian noise added after resampling, at the rms where the contrast statistic (the
    median over images of the per-image median of the min-max-scaled pixels) equals R0's, found by bisection on design
    split 5 (`scripts/p6_stage2_design.py`). It isolates contrast.
- Every v2 set is sealed (`SEAL.json`) and leakage-checked by content hash and galaxy id
  (`scripts/p6_stage2_leakage.py`, `results/p6/stage2_leakage_v1.json`) against: all stage-1 training, validation,
  fix and test sets; and all stage-2 training, validation and test sets (M5, K1, K2, the fresh val_shift). All hashes
  are recorded before the tag. Lens and seed ids are disjoint by the split registry (`tests/test_stage2_config.py`).
- Design split 5 trains and tests no model. It only sets two numbers (A_hi and C2's rms), its images were not stored,
  and it is seed-disjoint from every other split by the registry; it is therefore not in the hash check.
- The K2 test set (`k2_test`) is not a ladder rung. Its file hash and image hashes are committed
  (`results/p6/stage2_data_k2_v1.json`); it is never uploaded to Kaggle, and only `scripts/p6_stage2_checks.py`
  reads it, behind `require_stage2`.

## 3. Metrics

- **Primary: worst-class Brier**, the largest over the three true classes of the class-mean Brier score. It cannot
  be met by softening one class's errors while the other two are untouched (the F5/F6 trap of overall Brier).
- Secondary (descriptive, `descriptive` in the statistics file; D-148): overall Brier with the uniform reference
  2/3; exact NLL (probabilities floored only at the smallest positive float32); accuracy; confident-error rate (share
  of errors with confidence > 0.9); top-label ECE (15 equal-mass bins); per member, the largest predicted-class share
  and the mean confidence (collapse).
- **Abstention (M1, M6):** primary AUGRC (area under the generalised risk-coverage curve, the stage-1 abstention
  metric) against M0's (M6: M5's) ensemble softmax max-probability. Ties in either confidence are resolved by their
  expectation over random orders (`lenser.stage2_stats.augrc_tied`): within a block of equal confidences the error
  indicators are replaced by the block's error rate, which is exact because AUGRC is linear in them. This matters
  where every image of a rung ranks above every reference image (D-148). Beside it: realised coverage, selective risk
  and the overall error rate at the reference 80% threshold.
- Dropped before the tag, with no code (D-148; `docs/later.md`): the lensing-blind floor (v2 has no information
  run), NLL with the stage-1 floor, selective risk at matched coverage, entropy and mutual information comparators,
  and conformal APS sets.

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
  F4 and R4 rungs (whole galaxies resampled within each class; a cluster rung without galaxy ids is refused). Same
  image indices in both arms (labels and lens ids checked equal, 5 members in each arm); models fixed; B = 20,000.
- **Seed rule (replaces the seed bootstrap; 5 seeds give too few distinct multisets):** a "helps" or "harms" verdict
  also requires the same direction for at least 4 of 5 members, comparing member i of the method with member i of
  the comparator. For M5 against M0 the pairing is by seed index; it is arbitrary but fixed here.
- **Families and multiplicity:**
  - Each method's family is the 22 shifted rungs (20 stage-1-defined plus N1 and N2) x its architectures: 66 tests
    for M1, M2 and M4; 22 for M5, M6 and the head-to-head.
  - Holm at alpha = 0.05/3 within each of M1, M2 and M4, and at alpha = 0.05/3 within each of M5, M6 and the
    head-to-head.
  - Control family: 2 tests x 3 architectures, Holm at 0.05.
  - The smallest attainable two-sided p, 2/20,001 (about 1.0e-4), is below 0.0167/66 (about 2.5e-4).
- **No harm on R0 (non-inferiority, every probability-changing method; M6 inherits M5's):** the ONE-sided upper 95%
  bootstrap bound of the R0 worst-class Brier change is below +0.01, and that of the R0 accuracy drop is below 1.0
  percentage point.
- Secondary metrics are reported without tests and cannot support a claim. K1 is descriptive. K2 uses its own
  registered reading (§1).

## 5. Success criteria

- A method **helps** on a rung if its worst-class Brier (AUGRC for M1/M6) is significantly lower than its
  comparator's after Holm and the seed rule holds. It **fixes** the rung if, in addition, its worst-class Brier is
  below 0.60 (a Brier skill of at least 0.10 against the uniform guess): the one-sided upper bootstrap bound at level
  alpha/m (the family's alpha divided by its size; conservative) lies below 0.60. M1/M6 fix a rung if (a) the realised
  coverage at the reference 80% threshold is at least 0.10 and (b) the one-sided upper bootstrap bound, at the same
  level alpha/m, of (selective risk minus the overall error rate, the risk of an abstainer that drops images at
  random) lies below -0.05 (D-148). M1 changes no probabilities, so it has no R0 Brier test; M6 inherits M5's.
- **Minimum effect (D-151):** a change that passes the test and the seed rule but is smaller in size than 0.01
  worst-class Brier (the R0 non-inferiority margin, i.e. a change already treated as negligible), or for M1/M6
  smaller than 10% of the comparator's AUGRC on that rung, is labelled "negligible change", in either direction. It
  is neither "helps", "fixes" nor "harms". Every label is reported with its effect size and interval.
- **Families:** a factor family (F1 ... F7, R4a, R4b, N; 10 families) is fixed if a strict majority of its
  severities are fixed (a 2-rung family needs both).
- **Verdict:**
  - "Yes, post hoc": one named post-hoc method fixes at least 5 of the 10 families on resnet18_pt and at least 3 on
    each other architecture, and passes the R0 rule.
  - "Yes, by retraining": M5 or M6 fixes at least 3 of its 5 unseen families (F4, F5, F6, R4b, and N = N1 only) and
    passes the R0 rule. Fixes on F1-F3, N2, F7 and R4a are reported separately as covered.
  - "Which kind": if only one kind is "yes", that kind. If both: retraining if the head-to-head has more rungs where
    M5 is significantly better (fixes or helps) than where it is worse (harms); post hoc if the reverse; otherwise
    "no detectable difference" (D-148). The head-to-head PICK (M2 or M4) only chooses the comparator; its
    development margin is tiny (`results/p6/stage2_stats_dev_v2.json`), so it says nothing about which post-hoc
    method is better.
  - Anything else is reported with the per-rung labels.
- **H-M5c:** on F7_euclid_vis and R4a, M5's worst-class Brier is below 0.60 and significantly lower than that of
  the stage-1 fix-3 ensemble (PSF and noise randomisation only; same architecture, seeds, recipe and data size),
  evaluated on v2. Supported if BOTH rungs are labelled "fixes" in the H-M5c family (§4); otherwise the two labels
  are reported. The mechanism (contrast or the other axes) is read from the control family, not from H-M5c.
- **Control family reading (mechanism, M0 only; D-148):** "resampling alone raises the worst-class Brier" is
  supported if C1 is Holm-significantly higher than R0 on at least 2 of the 3 architectures; "restoring R0's
  contrast lowers the worst-class Brier on F7_euclid_vis" is supported if C2 is Holm-significantly lower than
  F7_euclid_vis on at least 2 of 3. Otherwise each is reported as not supported.

## 6. Order of events

1. Final plan, configs, the data registry entries, and the hashes and leakage check of every stage-2 training,
   validation and test set are committed. The power file `results/p6/power_v2.json` is committed: the smallest
   detectable worst-class-Brier change under this test and Holm, with seed spreads from the v1 development set.
   The frozen M1, M2 and M4 settings' development results on v1, and the development statistics with the
   head-to-head pick, are committed (§9). The GPU projection is committed (§7). The v2 ladder is rendered and sealed.
   The seal API is extended and tested for `prereg-v2` and `models-frozen-v2`.
2. Tag `prereg-v2` and push it.
3. Train M5, K1 and K2. Write `models/FROZEN_MANIFEST_v2.json` with `scripts/p6_freeze_v2.py` (every run clean,
   from its registered config as committed at `prereg-v2`, complete, and trained from a commit descending from
   `prereg-v2`; plus the five
   fix-3 models as H-M5c's comparator), commit it, then tag `models-frozen-v2` on a strictly later commit.
4. Only then evaluate any method on any v2 image, through the extended seal API. The confirm statistics refuse a
   methods file not on `configs/p6_ladder_v2.yaml`, and a head-to-head pick file that is not the one committed at
   `prereg-v2` (same path and bytes). Fix-3 and fix-4 models see no sealed set before `prereg-v2`
   (`scripts/p6_predict_fixes.py` refuses).

## 7. Compute plan and cut rule (projections)

- **GPU:** the projection per job (M5 with 5 seeds, the five K1 families with 1 seed, K2 with 3 seeds) is
  `results/p6/gpu_estimate_v2.json` (`scripts/p6_gpu_estimate_v2.py`, from stage-1 fix 3's measured Kaggle T4
  times: same network, recipe and data size). At most two GPU sessions run at a time.
- **Cut rule if the quota forces a cut, in this order** (`gpu_cut_rule`; `scripts/p6_freeze_v2.py --cut`):
  1. K1 shrinks to F3_lens_large, F4_cosmos and R4a (`--cut k1`);
  2. only if that is not enough, K2 also drops to 1 seed (`--cut k1+k2`), which makes K2 "inconclusive" by
     definition (`scripts/p6_stage2_checks.py`).

  M5 always keeps 5 seeds. The level applied is recorded in `models/FROZEN_MANIFEST_v2.json`.
- **CPU (Mac and Kaggle CPU):** the v2 ladder, the stage-2 training sets (realistic-CDM and real-galaxy renders are
  the slowest), M1, M2 and M4, and the evaluation.

## 8. What was chosen by looking at the stage-1 (development) results

Every item below was chosen AFTER seeing stage-1 sealed results (decisions in brackets):
1. Worst-class Brier as primary, overall Brier with the uniform reference, exact NLL beside the clipped one (collapse,
   clip and F5/F6 effects; D-127, D-128, D-133).
2. The image bootstrap with a 4-of-5 seed rule (seed variance ignored in S5; D-127, D-133).
3. M3's guard and monotone form (fix 5 sharpened clean-looking images; D-122, D-126). M3 was then dropped (item 17).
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

10. The "fixes" bar of 0.60 (Brier skill 0.10), chosen after seeing that "below 2/3" is nearly free on F5/F6 and
    on collapsed rungs (D-133 item 2).
11. The R0 non-inferiority margins (+0.01 worst-class Brier, 1 percentage point accuracy), after fix 1 made the
    scratch ResNet worse on R0 (D-128, D-133 item 4).
12. The relative rather than the plain Mahalanobis score for M1, after D-130 showed it flags the realistic-CDM
    errors of the ResNets (D-134).
13. M2 and M5 themselves, and M5's split into covered and unseen families (D-127, D-133).
14. The head-to-head pick: by design a development result (§4, §9).
15. The N2 severities (psf 0.3", rms 0.03, a blur and noise combination between the F1 and F2 rungs) and M1's
    0.05 margin and 80% coverage (the stage-1 abstention analysis used 80%; D-130, D-133).
16. D-135's two design changes: C1 resamples onto the Euclid grid and back (instead of rendering R0 on that grid), and
    A_hi is computed on design images rather than from the v1 development pixel statistics.
17. The rules added after the second review (D-148): AUGRC ties by expectation (the development features show
    shift AUROC 1.0, so saturated ranks, on several resnet18_pt rungs: `results/p6/features_v1.json`); M1's minimum
    coverage and bound; N = N1 only for M5 and M6; M6's reference split and inherited R0 rule; the "which kind",
    control-family and M0-replication rules; the secondary metrics kept and those dropped; M3 dropped.

18. The minimum effect for "helps", "fixes" and "harms" (D-151), after seeing that on the development set M2 and M4
    pass the significance test on almost every rung with changes too small to matter.

None of these choices used a v2 image.

## 9. Development results committed before the tag

The frozen settings of M1, M2 and M4 are run once on the v1 development set and committed before the tag:
- `results/p6/stage2_dev_v1.json` (`scripts/p6_stage2_methods.py --stage dev`, the 15 stage-1 models on the v1
  ladder), with its per-member arrays;
- `results/p6/stage2_stats_dev_v2.json` (`scripts/p6_stage2_stats.py`, the registered B = 20,000, with every rule of
  this plan including D-151's minimum effect), which holds the head-to-head pick read by the confirm run
  (`--pick`). The earlier `results/p6/stage2_stats_dev_v1.json` (same B, before D-151) is kept; its pick is the same,
  because the pick depends only on mean worst-class Brier, not on labels;
- `results/p6/power_v2.json` (`scripts/p6_power_v2.py`, from `stage2_stats_dev_v1.json`; it uses only the
  bootstrap intervals, which D-151 does not change). It covers M1, M2 and M4 on the 20 stage-1-defined rungs
  (family size 60 on v1, against 66 on v2). It says nothing about M5, M6, the head-to-head or H-M5c, which have no
  development models.

Any later change to a setting is visible in git and is listed in §8.

## 10. Exploratory (labelled exploratory, not confirmatory)

M1 and M5 on the U11 real images under amendment A3's protocol (label-free). An M5 variant without contrast
randomisation, and M5 on vit_tiny, are left to `docs/later.md` unless GPU time remains after §7.
