# Lenser

**Do dark-matter substructure classifiers know when they are wrong?**
A pre-registered, calibrated stress test of DeepLense-style classifiers under realistic observing shifts.

Neural networks trained on simulated strong-lensing images can tell apart three kinds of dark-matter
substructure: none, cold dark matter (CDM) subhalos, and vortices of axion-like dark matter. They are usually
trained and tested on the same clean simulation. This project asks what happens when the test images become
more realistic (telescope blur and noise, different lens models, real galaxy sources, realistic subhalo
populations, line-of-sight halos, real instruments), and whether the models' confidence still tells you when
they are wrong.

## Project status

| Phase | What | State |
|---|---|---|
| P0-P2 | Setup, literature and novelty check, data inventory | closed and audited |
| P3 | Baselines (ResNet-18 from scratch and pretrained, ViT-Tiny) | closed and audited |
| P4 | Pre-registration (`prereg-v1`), models frozen (`models-frozen-v1`) | closed and audited |
| P5 | Frozen models on every sealed test set (the shift ladder) | closed and audited |
| P6 | Registered repairs and replication completed. Exploratory localization of small halos in complex galaxies | Stage 3 in progress |
| P7-P8 | Paper; GSoC proposal and upstream contribution drafts | not started |

P6 stage 2 added an abstention method, two calibration methods and a domain-randomised retraining, all fixed in
`docs/preregistration_v2.md` and tagged `prereg-v2` before any of them saw a new test image. The models were frozen
(`models-frozen-v2`) and evaluated once on a fresh sealed ladder; the P6 audit is in `docs/audits/P6_audit.md`.
Stage-2 results appear here only as audited claims. A post hoc diagnosis of the outcome is in
`docs/generated/P6_diagnosis.md`. Current state: `docs/HANDOFF.md`.

### What improved and what remains open

Lenser's image classifier scored above the [ML4SCI DeepLense](https://github.com/ML4SCI/DeepLense)
transformer median on a regenerated simulation. Our revised ResNet improved on our original training
recipe but still scored below the published ResNet. Neither comparison measures whether we can find
a small halo. Lenser is an independent project. We have no matched benchmark against
[CERN openlab](https://openlab.cern/) and no evidence of superior localization on real galaxies.

The [registered study](docs/claims.md) found that classifiers can be confident and wrong when
observing conditions change. None of the tested repairs passed the overall transfer criteria.
Our [current work](docs/research/P6_arc_response.md) traces light from several distorted images back
to the same background galaxy. We found more matching regions, but errors in the reconstructed
galaxy can still resemble a halo. [Removing shared patterns](docs/generated/P6_arc_common_bound.md)
failed to recover the nearest location. [Shifting the galaxy reconstruction grid](docs/generated/P6_arc_grid_error.md)
predicted some errors but also weakened some simulated halo signals in a fixed-fit check.
[Reconstruction errors repeated across fits](docs/generated/P6_arc_bias_transfer.md) on reused
simulated scenes. [Removing the repeating pattern](docs/generated/P6_arc_interference.md)
narrowed the score gap without recovering the nearest location. Estimating its strength from
each image also weakened the response to injected halos in several comparisons.
[Changing the strength or sign](docs/generated/P6_arc_signed_bound.md) could not make the
nearest location win in any nearby development pair, even with the known simulation pattern.
[Separating reconstruction error and noise](docs/generated/P6_arc_wide_rerank.md) in the simulator
put all nearby winners inside tolerance when reconstruction error was removed. Some nearest
locations still lost with both terms removed. This check requires simulator information.
[Letting each location choose the halo strength](docs/generated/P6_arc_template_strength.md)
left a neighboring pattern better aligned in both views of the difficult region. Scores on
images without a halo rose, with no gain in nearby location counts.
[Supplying the simulated source light](docs/generated/P6_arc_wide_physics.md) restored the isolated
nearest ranking with adjustable strength. Even fully supplied templates missed on observed maps.
The [whole-grid noise replay](docs/generated/P6_arc_joint_risk.md) shows why the correct neighborhood can survive while the nearest point loses. Removing the smooth error helps unevenly.
[Noise weighting](docs/generated/P6_arc_grid_information.md) left observed localization counts unchanged. Neighboring trial responses remain hard to distinguish in the compressed scores.
[Tracing the same neighboring locations](docs/generated/P6_arc_information_path.md) places most of the squared separation loss in pixel exclusion and exterior prediction. The comparison assumes the smooth light is known.
[Separating response and noise](docs/generated/P6_arc_exterior_split.md) shows a larger cost from imported noise on each nearby pair, conditional on a fixed reconstruction and known smooth light.
[Tracing both noise paths](docs/generated/P6_arc_noise_paths.md) points to the source fit for location errors and a mixed picture for signal presence. These diagnostics supply the smooth background.
[Using a second exterior measurement](docs/generated/P6_arc_paired_exterior.md) reduced exterior noise while leaving the nearest result unchanged. Some no-halo peaks rose. The candidate failed the development screen.
[Full matched averaging](docs/generated/P6_arc_paired_regions.md) also failed. Despite lower direct variance, it lost a previous neighborhood win and raised some no-halo peaks. The fixed-fit averaging branch is closed.
[Replaying identical measurements](docs/generated/P6_arc_anchor_effects.md) changed the preferred location across the nearby injected scenes. Fitted pixel weighting contributed most to changes across these grids. Smooth reconstruction errors also affected the no-halo controls.
[Tracing changes in the weights](docs/generated/P6_arc_anchor_covariance.md) points to source-light uncertainty across the nearby grids. Lens uncertainty still leads in some fixed settings.
The detector is unchanged and the final localization holdout remains sealed.

## Results so far

`scripts/make_readme.py` builds these tables from committed results, development reports and the
claims register. `tests/test_readme.py` checks the generated section for drift.

<!-- BEGIN GENERATED: scripts/make_readme.py (do not edit by hand) -->

### Image classification compared with ML4SCI DeepLense

Accuracy measures how often the model labels a whole simulated image correctly. The last column subtracts the published reference from the Lenser mean in percentage points.

| Experiment | Lenser | Published reference | Difference |
|---|---:|---:|---:|
| ViT-Tiny on regenerated Model I images | 93.76% | 90.395% transformer median | +3.36 |
| ResNet-18 on the Kaggle copy, original recipe | 76.29% | 96.84% ResNet-18 | -20.55 |
| ResNet-18 on the Kaggle copy, revised recipe, post hoc | 95.64% | 96.84% ResNet-18 | -1.20 |

Changing the training recipe and duration gained **19.35 points** on the same Lenser split and seeds. The revised model still trails the reference. Its macro AUC was 0.9941 versus a reported AUROC of 0.996. The averaging conventions may differ.

The [transformer median](https://github.com/ML4SCI/DeepLense/tree/0f17e80b4e8e5a720aeeea563573881ccd70adb0/Transformers_Classification_DeepLense_Kartik_Sachdev) covers 8 published runs after excluding scores below 50%. Exceeding that median does not establish a win over the best model. The external comparisons use unpaired test sets. See the [ResNet reference](https://github.com/ML4SCI/DeepLense/tree/0f17e80b4e8e5a720aeeea563573881ccd70adb0/Domain_Adaptation_for_DeepLense_Marcos_Tidball), [run records](docs/generated/P3_evidence.md) and [audit](docs/audits/P3_audit.md).

#### ResNet follow-up on internal validation

The checkpoint-selection images were reused. These are ensembles, so the scores do not replace the individual test results above. We averaged class probabilities across seeds and compared the original view with all square rotations and reflections.

| Training recipe | Original view | All views | Corrected | Newly wrong |
|---|---:|---:|---:|---:|
| Original | 78.80% | 80.43% | 123 | 74 |
| Revised | 96.53% | 96.70% | 21 | 16 |

The revised recipe was already ahead at the same training epoch. The optimizer, decay and schedule changed together. Averaging views reduced log loss but increased binned calibration error in both ensembles. The revised accuracy gain was inconclusive. [Matched training epochs, class recalls and paired checks](docs/generated/P3_resnet_views.md).

### Can we locate a small halo in a complex galaxy?

**Blind development search.** In the [guarded fine search](docs/generated/P6_arc_scale.md) with the smaller template, the detector located **1/72** injections of 500,000,000 solar masses before truncation. A location had to exceed the alarm threshold and fall within 0.3 arcsec. It also flagged **3/72** matched images without an injection. These galaxies had been studied before.

**Local diagnostics.** We then examined selected regions in simulated lenses with COSMOS galaxy light. The nearby tests reuse locations and noise draws on a small subset. Counts below describe different checks and cannot be read as independent detections.

| Check | What changed |
|---|---|
| [Trace matching regions](docs/generated/P6_arc_sector_trace.md) | Searching beyond the opposite arc increased sectors with a usable match from 28/64 to 60/64 across injected views. |
| [Protect the halo pattern](docs/generated/P6_arc_protected.md) and [fit both views](docs/generated/P6_arc_joint_pixels.md) | Higher injected score in 1/6 versus no correction and 0/6 versus context alone, respectively. |
| [Finer positions](docs/generated/P6_arc_fine_disk.md) | The combined score rose in 6/6 and the injection-minus-control difference rose in 4/6. The peak moved closer in 0/6. |
| [Simulation-only diagnostic](docs/generated/P6_arc_fine_terms.md) | Subtracting known noise and smooth mismatch on fixed maps moved the peak closer in 6/6. It picked the nearest trial in 3/6. A real search lacks these exact corrections. |
| [Average exposures](docs/generated/P6_arc_fine_repeat.md) | The peak moved closer in 0/3 nearby regions using high-overlap pixels. |
| [Check in both directions](docs/generated/P6_arc_repeat_transfer.md) | 5/6 proposals beat the center on the other exposure. Of those, 5/5 also did so without the halo. The final rule moved closer in 0/3 and raised control scores in 7/8. |
| [Explain repeated peaks](docs/generated/P6_arc_repeat_terms.md) | Holding proposals fixed, removing the simulated smooth mismatch erased 5/5 positive preferences near injections. Removing direct noise alone erased 0/5. |
| [Predict errors from other arcs](docs/generated/P6_arc_bank_error.md) | The protected predictor reduced smooth error in 6/6 groups versus no correction. Control peaks did not increase in 8/16. Positions improved in 2/6. The signed response held up in 1/6 at fixed fit and 2/6 after refitting. |
| [Trace the change after refitting](docs/generated/P6_arc_bank_factors.md) | The weights used to borrow information from other arcs contributed most to the fitted correction change in 5/6 near comparisons. |
| [Protect the average pattern](docs/generated/P6_arc_mean_gain.md) | Control peaks stayed flat or fell in 8/16. Positions improved in 2/6. Signed response was preserved in 0/6 at fixed fit and 4/6 after refitting. |
| [Protect each trial and its local slopes](docs/generated/P6_arc_local_gain.md) | Control peaks stayed flat or fell in 9/16. Positions improved in 2/6. Signed response was preserved in 2/6 at fixed fit and 4/6 after refitting. |
| [Supply the simulated source light](docs/generated/P6_arc_response.md) | At fixed fitted geometry, the supplied light reduced target pattern error after exterior subtraction in 6/6. This requires simulation truth. |
| [Fit smoother light from the image](docs/generated/P6_arc_spline.md) | Against the original target-only maps, error fell in 6/6. Peaks moved closer in 1/6. The nearest trial won in 0/6. Control peaks stayed flat or fell in 8/16. |
| [Supply the complete physical model](docs/generated/P6_arc_oracle_grid.md) | The nearest trial won in 6/6 on the isolated signal and 0/6 with both errors. The supplied center beat the grid in 6/6 and 0/6, respectively. |
| [Separate subtraction and weighting](docs/generated/P6_arc_projection_gap.md) | For the simulated halo versus no-halo contrast, subtraction cost more squared separation than weighting in 6/6. The center beat the no-halo alternative in 3/6 with fixed weights and 0/6 with weights optimized for noise alone. These are injected views. |
| [Use every eligible pixel](docs/generated/P6_arc_eligible.md) | Compared with original target-only scores, control peaks stayed flat or fell in 5/16. The new peak was closer in 2/6 and nearest in 0/6. Signed response was preserved in 6/6 at fixed fit and 5/6 after refitting. |
| [Remove the shared pattern for location](docs/generated/P6_arc_common_mode.md) | Compared with wide cubic, ranking peaks stayed flat or fell in 8/16 controls. Peaks moved closer in 1/6, were nearest in 0/6 and inside tolerance in 5/6. Signed response was preserved in 0/6 at fixed fit and 2/6 after refitting. Presence scores were unchanged. |
| [Predict errors by shifting the source grid](docs/generated/P6_arc_grid_error.md) | Both error measures fell in 7/16 no-halo views. Grid changes favored smooth errors over halo signals beyond the paired random reference in 2/6 nearby views. The predicted correction preserved the fixed halo response in 3/6. No search decisions changed. |

See the [ranking limits](docs/generated/P6_arc_margin.md), [pixel audit](docs/generated/P6_arc_footprint.md), [added pixel comparison](docs/generated/P6_arc_increment.md) and [independent review](docs/audits/P6_arc_response_review.md). The fine-position and repeat checks above use high-overlap pixels. **No new detector passed.** A [fixed pool of pixels](docs/generated/P6_arc_bank_split.md) also failed. In the [follow-up](docs/generated/P6_arc_gain_inputs.md), changes in the protected patterns contributed more than covariance changes in 6/6 nearby comparisons. On these sites [no fixed blend](docs/generated/P6_arc_paired_bound.md) of the earlier corrections preserved every paired response. The [position bounds](docs/generated/P6_arc_blend_position.md) apply only to those archived maps. [Independent checks](docs/audits/P6_arc_bank_error_review.md). See the [method](docs/research/P6_arc_trace.md) and [checks](docs/audits/P6_arc_trace_review.md).

### Pre-registered tests (stage 1, `prereg-v1`)

Family `prereg_family_v1`: 19 one-sided tests, Holm correction at alpha = 0.05, 10,000 bootstrap resamples. The unit is the 5-seed ensemble of each architecture. Source: `results/p5/confirmatory_v1.json`; audit: `docs/audits/P5_audit.md`.

| Test | What it says | Ensemble | Estimate (C2: share; others: effect size) | Holm p | Supported |
|---|---|---|---|---|---|
| C2 | On realistic-CDM lenses, most cdm images carry too little signal once the lens is refitted. | none (data only) | 0.998 | < 0.001 | yes |
| P-1 | From clean images to large lens-model changes, vortex accuracy falls and the confidence gap grows. | ResNet-18 (from scratch) | 0.333 | 0.002 | yes |
| P-1 | From clean images to large lens-model changes, vortex accuracy falls and the confidence gap grows. | ResNet-18 (pretrained) | 0.381 | 0.002 | yes |
| P-1 | From clean images to large lens-model changes, vortex accuracy falls and the confidence gap grows. | ViT-Tiny | 0.178 | 0.002 | yes |
| P-2 | That confidence gap grows more for vortex predictions than for cdm predictions. | ResNet-18 (from scratch) | -0.209 | 1.000 | no |
| P-2 | That confidence gap grows more for vortex predictions than for cdm predictions. | ResNet-18 (pretrained) | -0.184 | 1.000 | no |
| P-2 | That confidence gap grows more for vortex predictions than for cdm predictions. | ViT-Tiny | -0.417 | 1.000 | no |
| P-3 | The refitted signal-to-noise predicts correctness better than the oracle signal-to-noise. | ResNet-18 (from scratch) | 0.204 | 0.002 | yes |
| P-3 | The refitted signal-to-noise predicts correctness better than the oracle signal-to-noise. | ResNet-18 (pretrained) | 0.166 | 0.002 | yes |
| P-3 | The refitted signal-to-noise predicts correctness better than the oracle signal-to-noise. | ViT-Tiny | 0.246 | 0.002 | yes |
| P-4 | On realistic-CDM lenses, the confidence gap on cdm predictions is larger than on clean images (gap measured against the refitted signal; read with C018). | ResNet-18 (from scratch) | 0.687 | 0.002 | yes |
| P-4 | On realistic-CDM lenses, the confidence gap on cdm predictions is larger than on clean images (gap measured against the refitted signal; read with C018). | ResNet-18 (pretrained) | 0.737 | 0.002 | yes |
| P-4 | On realistic-CDM lenses, the confidence gap on cdm predictions is larger than on clean images (gap measured against the refitted signal; read with C018). | ViT-Tiny | 0.706 | 0.002 | yes |
| P-5 | Temperature scaling fitted on clean validation data does not remove the vortex confidence gap. | ResNet-18 (from scratch) | 0.340 | 0.002 | yes |
| P-5 | Temperature scaling fitted on clean validation data does not remove the vortex confidence gap. | ResNet-18 (pretrained) | 0.378 | 0.002 | yes |
| P-5 | Temperature scaling fitted on clean validation data does not remove the vortex confidence gap. | ViT-Tiny | 0.173 | 0.002 | yes |
| P-6 | Pooled over cdm and vortex images, the physical signal-to-noise ranks the ensemble's errors better than its own confidence (a between-class effect: see C016). | ResNet-18 (from scratch) | 0.164 | 0.002 | yes |
| P-6 | Pooled over cdm and vortex images, the physical signal-to-noise ranks the ensemble's errors better than its own confidence (a between-class effect: see C016). | ResNet-18 (pretrained) | 0.196 | 0.002 | yes |
| P-6 | Pooled over cdm and vortex images, the physical signal-to-noise ranks the ensemble's errors better than its own confidence (a between-class effect: see C016). | ViT-Tiny | 0.056 | 0.002 | yes |

16 of 19 tests supported. How to read each test (the reading rules of D-115) is in `docs/claims.md` (C015).

### Accuracy on every test set (descriptive)

![Accuracy by rung](docs/generated/figures/p5_accuracy_by_rung.png)

Each row is one sealed test set (a rung of the shift ladder; R0 is the clean training distribution). Dots are the 5-seed ensembles; the grey bar is a lensing-blind model that sees only brightness statistics (C017); the dotted line is a random guess. Source: `results/p5/descriptive_v1.json`.

### When the models are confident, are they right? (descriptive)

![Confident answers](docs/generated/figures/p5_confident_answers.png)

Left: the share of images on which each ensemble is at least as confident as the threshold that answers 80% of clean validation images (the registered abstention threshold). Right: accuracy on those confident answers. On a well-behaved model the share drops when images get harder and accuracy on what remains stays high. Source: `results/p5/descriptive_v1.json` (`selective`).

<details><summary>Table: accuracy per rung</summary>

| Rung | ResNet-18 (from scratch) | ResNet-18 (pretrained) | ViT-Tiny | Lensing-blind |
|---|---|---|---|---|
| R0 | 0.966 | 0.985 | 0.976 | 0.788 |
| F1_psf_0.2 | 0.568 | 0.555 | 0.771 | 0.564 |
| F1_psf_0.45 | 0.359 | 0.333 | 0.333 | 0.333 |
| F1_psf_0.6 | 0.338 | 0.333 | 0.333 | 0.333 |
| F2_noise_x2 | 0.648 | 0.668 | 0.719 | 0.334 |
| F2_noise_x4 | 0.336 | 0.368 | 0.333 | 0.333 |
| F2_noise_x8 | 0.333 | 0.347 | 0.333 | 0.333 |
| F3_lens_large | 0.411 | 0.399 | 0.365 | 0.366 |
| F3_lens_medium | 0.415 | 0.421 | 0.401 | 0.403 |
| F3_lens_small | 0.449 | 0.454 | 0.447 | 0.472 |
| F4_cosmos | 0.380 | 0.392 | 0.424 | 0.481 |
| F4_cosmos_twin | 0.348 | 0.349 | 0.356 | 0.413 |
| F5_pyhalo_0.025 | 0.656 | 0.661 | 0.658 | 0.572 |
| F5_pyhalo_0.05 | 0.656 | 0.661 | 0.658 | 0.572 |
| F5_pyhalo_0.1 | 0.656 | 0.661 | 0.658 | 0.572 |
| F6_los_0.5 | 0.624 | 0.631 | 0.634 | 0.562 |
| F6_los_1 | 0.580 | 0.589 | 0.607 | 0.551 |
| F7_euclid_vis | 0.333 | 0.333 | 0.363 | 0.333 |
| F7_hst_f160w | 0.333 | 0.333 | 0.427 | 0.333 |
| R4a | 0.339 | 0.333 | 0.336 | 0.344 |
| R4b | 0.332 | 0.333 | 0.334 | 0.322 |

</details>

### Audited claims

Every claim below passed an independent audit (`docs/audits/`). It is copied from `docs/claims.md`; post hoc and descriptive claims are labelled as such.

- **C001** (PASS): As of 2026-11-15, no prior work was found that measures calibration and selective prediction of dark-matter substructure classifiers across a controlled realism ladder (search limits apply).
- **C002** (PASS): Prasha et al. 2025 report a reliability diagram for a DeepLense 3-class classifier on in-distribution data and list domain shift as not addressed.
- **C003** (PASS): Domain adaptation for DeepLense substructure classification has been evaluated with accuracy/AUROC, without calibration metrics (Alexander et al. 2021 and the upstream DA folder at commit 0f17e80).
- **C004** (PASS): For strong-lens parameter regression, unsupervised domain adaptation improved calibration/coverage of uncertainties under a noise shift (Agarwal et al. 2024; Swierc et al. 2024).
- **C005** (PASS): NRE/NPE estimators of subhalo populations show significant biases under small distributional shifts (Filipp et al. 2024).
- **C006** (PASS): No calibration-metric, abstention or out-of-distribution terms appear in the `.py`, `.md` and `.ipynb` files of the DeepLense repository at commit 0f17e80 (keyword scan; temperature-scaling matches are the NT-Xent loss).
- **C007** (PASS): On 2026-11-15, every Google Drive download link for the DeepLense Model I-III datasets documented in the DeepLenseSim READMEs (and one Drive folder linked from an ML4SCI/DeepLense README) returned HTTP 404.
- **C008** (PASS): At DeepLenseSim commit a0c0191, `simple_sim_2` (used by the Model II/III scripts) saves model + model, so the computed noise is never added; `set_instrument` has no HST branch although the Model III script requests one.
- **C009** (PASS): At DeepLenseSim commit a0c0191, no random seed is set in the simulation code, the CDM subhalo count is fixed, the mass-function slope in code (−0.9) differs from its docstring (−1.9), and Model IV splits train/val by loop index over one hand-picked list of source galaxies.
- **C010** (PASS): The ML4SCI/DeepLense repository had no detectable licence on 2026-11-15 (GitHub API).
- **C011** (PASS): On the Kaggle copy, ResNet-18 trained with our pre-stated recipe fell outside the pre-stated tolerance of the published DeepLense ResNet-18 (below).
- **C012** (PASS (post hoc)): POST HOC: on the same data, split and seeds, ResNet-18 trained with the upstream optimiser recipe fell within that tolerance.
- **C013** (PASS): On re-simulated DeepLenseSim Model I data, ViT-Tiny exceeded the median of the non-failed published Model I transformers by more than the pre-stated tolerance.
- **C014** (PASS (descriptive)): DESCRIPTIVE (in-distribution, recipe as coded): for the vortex class most images keep a refit-marginalised S/N below 3 although their oracle S/N is high; the trained classifiers' accuracy on vortex images falls as the refit S/N rises (negative rank correlation).
- **C015** (PASS): As pre-registered (prereg-v1, family of 19 tests, Holm, 10,000 resamples): C2 (no model, so no robustness rule) was supported; P-1, P-3, P-4, P-5 and P-6 were supported and robust for all three model units; P-2 was not supported for any unit. Must be worded with the reading rules of D-115 (P-6 pooled over two classes; P-4 composition; the lensing-blind floor beside every accuracy).
- **C016** (PASS (post hoc)): POST HOC: P-6's pooled advantage is a between-class effect; within the cdm class the ensembles' confidence ranks errors better than the prior-aware S/N; within the vortex class the ensembles' confidence ranks errors worse than chance and the S/N does not beat chance; a class-only score beats both pooled.
- **C017** (PASS (descriptive)): DESCRIPTIVE: a lensing-blind logistic model on brightness statistics (fitted on R0 training statistics only) is far above chance on R0, and on most shifted rungs it is at or near the networks' accuracy; on the mildest noise rung (F2 noise x2) the networks keep more.
- **C018** (PASS (post hoc)): POST HOC: on the realistic-CDM rung F5_pyhalo_0.025, all three ensembles call every true cdm lens "no substructure" with near-certain confidence, while the approximate (linear-Gaussian) prior-aware S/N and the oracle S/N of those lenses are high and only the refit S/N is low.
- **C019** (PASS (secondary, post hoc)): SECONDARY (S5, fix 1, registered order: pool the members, then one R0-validation temperature): it significantly lowers NLL on every shifted rung for resnet18_pt and vit_tiny and raises it on every shifted rung for resnet18_scratch, whose pooled temperature is below 1. Because most shifted images are confidently wrong, the direction follows the sign of T - 1 and the size is dominated by images near the probability floor; Brier changes are small on every rung. POST HOC: scaling each member by its own temperature and then pooling lowers NLL on every shifted rung for all three units, so the scratch backfire depends on the registered order.
- **C020** (PASS (secondary)): SECONDARY (S5, fix 2): the 5-seed ensemble has lower NLL and lower Brier than the mean of its members on every rung. Both are guaranteed by convexity (Jensen), so only the sizes are informative; the change is zero where every member collapses to the same answer. ECE: significantly lower on many rungs, higher on a few.
- **C021** (PASS (secondary, post hoc; reworded per D-156, `docs/audits/P6_recheck.md`)): SECONDARY (S5, fix 5): a temperature that depends on the known PSF width and noise level (fitted on val_shift only) significantly lowers the ensembles' NLL on all six blur and noise rungs, mostly by moving the predictions towards a uniform guess, and significantly raises NLL on every F3-F6 rung for all three units. POST HOC: in Brier score it is clearly better on F1/F2, small but significantly worse on the F3, F4 and F6 rungs (seed-and-image bootstrap), and on F5_pyhalo_0.1 for vit_tiny; unchanged or nearly so on the other F5 rows (D-156). Its fitted temperature at R0 conditions is below 1 for all three ensembles.
- **C022** (PASS (post hoc, descriptive)): POST HOC, DESCRIPTIVE: on every shifted rung except F2_noise_x2 (and, for vit_tiny, F1_psf_0.2), every uncorrected 5-seed ensemble has a Brier score at or above that of a uniform guess (2/3); on the rungs where every member gives one class to nearly every image with near-certain confidence, Brier is near its value for a single confident answer (4/3).
- **C023** (PASS (post hoc clause labelled per `docs/audits/P6_recheck.md`)): As pre-registered (prereg-v2, sealed v2 ladder, Holm, 20,000 resamples): no post-hoc method (M1 abstention, M2 last-layer Laplace, M4 calibrate-then-pool) met the "yes, post hoc" bar, and neither M5 (domain-randomised retraining) nor M6 met the "yes, by retraining" bar: M5 and M6 fixed none of their unseen families and M5 failed the R0 non-inferiority rule. POST HOC: M1's family fixes (F5, F6 on both ResNets) come from abstaining on nearly all true cdm images, not from detecting realistic CDM.
- **C024** (PASS): As pre-registered: the stage-1 finding (C022) replicates on the fresh sealed v2 ladder for every architecture: the uncorrected ensembles' Brier is at or above that of a uniform guess on almost every shifted rung.
- **C025** (PASS (descriptive)): DESCRIPTIVE (K1): a network trained on the hardest rung of a family (blur, noise, lens, real sources, real instrument with real sources) reaches far higher accuracy and far lower worst-class Brier there than the frozen stage-1 model, so on those rungs the collapse is not an information limit. K1's real-galaxy training and validation splits share source galaxies (registered; affects only its checkpoint choice; test galaxies are held out).
- **C026** (PASS): As pre-registered (K2): a network trained at realistic-CDM conditions separates cdm from no-substructure lenses on fresh images ("separated by this network"). The benchmark's lens is fixed at F5, so the network may use exact knowledge of the lens.
- **C027** (PASS): As pre-registered (controls): resampling onto the Euclid VIS grid alone raises the worst-class Brier for every architecture (C1 supported); restoring R0's contrast on F7_euclid_vis does not lower it (C2 not supported), so the contrast mechanism of D-130 is not supported.
- **C028** (PASS (post hoc reading, D-156; `docs/audits/P6_recheck.md`)): As pre-registered, H-M5c is not supported. POST HOC reading (D-156): on F7_euclid_vis M5 is significantly worse than the fix-3 ensemble when pooled but not consistent across seeds, so the registered label "no detectable effect" there does not mean "no different".
- **C029** (PASS (post hoc, descriptive; `docs/audits/P6_recheck.md`)): POST HOC, DESCRIPTIVE: M5 is labelled fixes or helps on every rung of the families its training covered, and its share of errors made confidently falls to near zero there; on the families it never saw it is labelled only helps; on R0 it loses accuracy.

<!-- END GENERATED -->

Earlier figure (P3, descriptive): signal-to-noise against classifier accuracy on in-distribution vortex images
(claim C014).

![P3 S/N join](docs/generated/figures/p3_snr_join_resnet18.png)

## How the study is protected against fooling itself

- **Pre-registration.** Hypotheses, metrics, thresholds, sample sizes and the analysis plan were committed and
  git-tagged (`prereg-v1`, later `prereg-v2`) before any frozen model saw a shifted test image.
- **Sealed test sets.** Each test set has a committed `SEAL.json`. Evaluation code can open a set only through
  `lenser.seal`, which refuses unless the pre-registration tag exists, the models were frozen on a strictly later
  commit, and every file matches its recorded hash.
- **No leakage.** Training, validation and every test set come from disjoint seeds and source galaxies, checked
  by content hash (`lenser.hashing.assert_disjoint`).
- **Provenance.** Every results file records its seeds, config, dataset version, package versions, producing
  script and git commit. Results from uncommitted code are marked dirty and cannot reach the paper.
- **Independent audits.** At the end of each phase a separate reviewer re-runs the scripts and recomputes every
  reported number from the raw files (`docs/audits/`). Only claims marked PASS in `docs/claims.md` are reported.
- **Checked citations.** Every reference is resolved on arXiv or Crossref (`make verify-bib-online`).

## Repository layout

```
src/lenser/      installable package: simulation, training, evaluation, statistics, seal, provenance
scripts/         one script per analysis step; each writes a results JSON
configs/         one YAML per run (never edited after a result used it)
kaggle/jobs/     GPU jobs run on Kaggle from a pinned commit
results/         results JSON files (p3 ... p6, kaggle/)
data/sealed/     SEAL.json of every sealed test set (images are not in git)
docs/            pre-registrations, decisions, claims, audits, plain-language notes (docs/learning/)
tests/           pytest suite, including repository-hygiene and consistency checks
```

## Quick start

```bash
make setup   # Python 3.11 virtualenv via uv, installs lenser[dev]
uv pip install --python .venv/bin/python -e ".[sim,ml,halo]"
make test    # full test suite
```

```bash
make readme   # rebuild the results section and figures above
```

## Built on

[DeepLense](https://github.com/ML4SCI/DeepLense) (ML4SCI), [DeepLenseSim](https://github.com/mwt5345/DeepLenseSim),
[lenstronomy](https://github.com/lenstronomy/lenstronomy) and [pyHalo](https://github.com/dangilman/pyHalo).
Licenses and attribution: `docs/data_cards.md`.

## License

MIT for this repository's code (`LICENSE`). Reused data and code keep their own terms.
