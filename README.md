# Lenser

**Can a model tell when a gravitational lens has fooled it?**

A foreground galaxy can bend light from a more distant galaxy into several arcs. A small dark matter halo can distort one of those arcs. A mistake in reconstructing the background galaxy can leave a similar pattern.

Lenser tests whether models stay reliable when simulated observations change. It also investigates whether matching several views of the same galaxy can help locate a small halo.

[Results](#results) · [Research progress](#research-progress) · [Reproduce the charts](#reproduce-the-charts) · [Claims and audits](docs/claims.md) · [Handoff](docs/HANDOFF.md)

| Research question | What we found |
|---|---|
| **Can we improve image classification?** | The revised ResNet-18 recipe substantially improved accuracy on our benchmark. It still trails the published DeepLense ResNet-18 score. |
| **Can we trust confident predictions?** | Models sometimes stayed confident as accuracy collapsed under unfamiliar conditions. The [replication](docs/audits/P6_audit.md) confirmed the problem. |
| **Can we locate small halos?** | Matching arcs gave us more usable views. Reconstruction errors can still draw the detector to the wrong place, even when the measured pixels stay the same. |

**Phase 6 · Stage 3** is exploratory. We have not demonstrated reliable small-halo localization. The detector is unchanged and the final localization holdout remains sealed.

## Results

The location search asks **where** a halo is. Classification asks **what kind of image** the model sees. High classification accuracy alone cannot establish that a model can locate a halo.

<!-- BEGIN GENERATED: scripts/make_readme.py (do not edit by hand) -->

### Can we locate a small halo in a complex galaxy?

**Blind development search.** In the [guarded fine search](docs/generated/P6_arc_scale.md) with the smaller template, the detector located **1/72** injections of 500,000,000 solar masses before truncation. A location had to exceed the alarm threshold and fall within 0.3 arcsec. It also flagged **3/72** matched images without an injection. These galaxies had been studied before.

#### Why identical pixels can lead to different guesses

**Development sample** · 8 sites, 3 nearby from 2 development galaxies. We scored the same averaged image using reconstructions A and B, each fitted to a different exposure. The [preferred location changed](docs/generated/P6_arc_anchor_effects.md) at every nearby injected site. We then changed each part of the uncertainty calculation separately to see which moved the scores most.

![Source-light uncertainty had the largest overall effect at each nearby injection and matched control](docs/generated/figures/p6_weighting.svg)

Longer bars mean a larger effect on the score gaps between candidate locations. We report the root mean square (RMS) across location pairs. Signed changes can cancel, so the bar lengths do not add. Each control has no added halo. The measurement term estimates pixel variance from the fit.

Uncertainty in the reconstructed source light led overall. With fit A’s predictions and halo patterns fixed, the lens term led at site `38709/210`. Swapping source uncertainty alone did not consistently recover fit B’s winning location across the full grid.

[Numerical results](docs/generated/P6_arc_anchor_covariance.md) · [Method](docs/research/P6_arc_anchor_covariance.md) · [Independent checks](docs/audits/P6_arc_anchor_covariance_review.md)

<details><summary>Earlier changes to arc matching, reconstruction and the location search</summary>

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

</details>

### Image classification compared with ML4SCI DeepLense

Accuracy measures how often the model labels a whole simulated image correctly. The last column subtracts the published reference from the Lenser mean in percentage points.

| Experiment | Lenser | Published reference | Difference |
|---|---:|---:|---:|
| ViT-Tiny on regenerated Model I images | 93.76% | 90.395% transformer median | +3.36 |
| Same ViT-Tiny run, post hoc comparison | 93.76% | 91.64% LeViT (highest Model I accuracy in that table) | +2.12 |
| ResNet-18 on the Kaggle copy, original recipe | 76.29% | 96.84% ResNet-18 | -20.55 |
| ResNet-18 on the Kaggle copy, revised recipe, post hoc | 95.64% | 96.84% ResNet-18 | -1.20 |

Changing the training recipe and duration gained **19.35 points** on the same Lenser split and seeds. The revised model still trails the reference. Its macro AUC was 0.9941 versus a reported AUROC of 0.996. The [reference paper, Table III](https://arxiv.org/pdf/2112.12121#page=7) also reports macro averaging.

The [transformer median](https://github.com/ML4SCI/DeepLense/tree/0f17e80b4e8e5a720aeeea563573881ccd70adb0/Transformers_Classification_DeepLense_Kartik_Sachdev) covers 8 published runs after excluding scores below 50%. The maximum uses the entire supervised Model I table. The external comparisons use unpaired test sets. The regenerated images and different training recipes prevent a controlled ranking or any conclusion about halo locations. See the [ResNet reference](https://github.com/ML4SCI/DeepLense/tree/0f17e80b4e8e5a720aeeea563573881ccd70adb0/Domain_Adaptation_for_DeepLense_Marcos_Tidball), [run records](docs/generated/P3_evidence.md) and [audit](docs/audits/P3_audit.md).

#### ResNet learning curves on internal validation images

![Mean validation accuracy by epoch for original and revised ResNet-18 training](docs/generated/figures/p3_resnet_training.svg)

Each line ends when that training run stopped. These images helped select checkpoints. The table above uses separate test images.

<details><summary>What happens when we average rotated and reflected views?</summary>

The checkpoint-selection images were reused. These are ensembles, so the scores do not replace the individual test results above. We averaged class probabilities across seeds and compared the original view with all square rotations and reflections.

| Training recipe | Original view | All views | Corrected | Newly wrong |
|---|---:|---:|---:|---:|
| Original | 78.80% | 80.43% | 123 | 74 |
| Revised | 96.53% | 96.70% | 21 | 16 |

The revised recipe was already ahead at the same training epoch. The optimizer, decay and schedule changed together. Averaging views reduced log loss but increased binned calibration error in both ensembles. For the revised recipe, the extra accuracy gain from averaging views was inconclusive. [Matched training epochs, class recalls and paired checks](docs/generated/P3_resnet_views.md).

</details>

### Reliability when observing conditions change

The models can give confident answers even when accuracy drops. The [registered replication](docs/preregistration_v2.md) found that none of the tested repairs met the overall criteria for transfer to new conditions. [Phase 6 audit](docs/audits/P6_audit.md) · [Recheck](docs/audits/P6_recheck.md)

<details><summary>Registered tests and adjusted p-values</summary>

Family `prereg_family_v1` included 19 one-sided tests, Holm correction at alpha = 0.05, 10,000 bootstrap resamples. The unit is the 5-seed ensemble of each architecture. [Results](results/p5/confirmatory_v1.json) · [Audit](docs/audits/P5_audit.md)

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

16 of 19 tests supported. How to read each test (the reading rules of D-115) is in [the claims register](docs/claims.md) (C015).

</details>

<details><summary>Accuracy, confidence and the brightness-only comparison on each test set</summary>

![Accuracy by rung](docs/generated/figures/p5_accuracy_by_rung.png)

Each row represents a sealed test set. R0 uses the clean training distribution. Dots show the 5-seed ensembles. The grey bar shows a model that sees only brightness statistics (C017). The dotted line marks random guessing. [Source](results/p5/descriptive_v1.json)

### When the models are confident, are they right? (descriptive)

![Confident answers](docs/generated/figures/p5_confident_answers.png)

The left panel shows the share of images on which each ensemble is at least as confident as the threshold that answers 80% of clean validation images (the registered abstention threshold). The right panel shows accuracy on those confident answers. On a well-behaved model the share drops when images get harder and accuracy on what remains stays high. [Source](results/p5/descriptive_v1.json) (`selective`).

#### Accuracy by test set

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

<details><summary>Audited findings and their limitations</summary>

The [claims register](docs/claims.md) links each finding to its [audit](docs/audits/). Post hoc and descriptive claims are labelled as such.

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

</details>

<!-- END GENERATED -->

## Research progress

| Stage | Status | Evidence |
|---|---|---|
| P0–P2 · Study design and data inventory | Complete | [Literature](docs/related_work.md) · [Data cards](docs/data_cards.md) |
| P3 · Classifier baselines | Audited | [Benchmarks](docs/generated/P3_evidence.md) · [Review](docs/audits/P3_audit.md) |
| P4–P5 · Freeze the models and change the observations | Audited | [Study plan](docs/preregistration.md) · [Findings explained](docs/learning/P5_explained.md) |
| P6 · Repairs and replication | Audited | [Replication plan](docs/preregistration_v2.md) · [Diagnosis](docs/generated/P6_diagnosis.md) |
| P6 · Small-halo localization | **In progress** | [Latest analysis](docs/research/P6_field_outskirts.md) · [Review](docs/audits/P6_field_outskirts_review.md) |
| P7–P8 · Paper and contribution drafts | Planned | [Project handoff](docs/HANDOFF.md) |

### What changed in the halo search

We [traced light back to matching regions](docs/generated/P6_arc_sector_trace.md) of the source galaxy, tested [finer search positions](docs/generated/P6_arc_fine_disk.md) and tried to [predict reconstruction errors from other arcs](docs/generated/P6_arc_bank_error.md). A correction can reduce the visible error while weakening the halo signal.

Averaging [two simulated exposures](docs/generated/P6_arc_paired_regions.md) reduced noise but sometimes made the selected location worse. That led to the [same-image comparison](docs/generated/P6_arc_anchor_effects.md) and the uncertainty analysis above.

[D-387](docs/generated/P6_arc_source_design.md) separated the source mapping and its brightness scale from the weights assigned to visible pixels. Changing the mapping and scale together had the larger effect across nearby sites and controls.

[D-388](docs/generated/P6_arc_source_scale.md) found that moving the fitted rays on the source grid changed the scores much more than the exposure’s brightness scale. The same pattern appeared without a halo.

[D-389](docs/generated/P6_arc_source_interactions.md) showed that the apparent effect of changing geometry on the correct neighborhood could reverse with the surrounding fit. The original winner comparison missed this variation.

[D-390](docs/generated/P6_arc_source_outer.md) found that the fitted lens uncertainty interacted most strongly with the ray mapping across nearby grids. The strongest effect on which neighborhood won varied by site.

[D-391](docs/generated/P6_arc_source_pool.md) put more simulated halos within the target radius by using both fits to weight the scores. The nearest grid point still lost every time, some no-halo peaks rose and some halo responses weakened. We kept the original detector.

[D-392](docs/generated/P6_arc_source_hull.md) found a competing point at each nearby site that beat the nearest location on every archived map. Any convex average using the same weights at every location preserves that ordering.

[D-393](docs/generated/P6_arc_source_terms.md) found that removing both simulated error terms still left one nearby site where the nearest point could never win within this family. This experiment requires knowledge of the simulation.

[D-394](docs/generated/P6_arc_source_alignment.md) found that the wrong point still matched the isolated signal better at the hardest nearby site after fitting strength. Another site gained some nearest wins. Every observed control peak rose.

[D-395](docs/generated/P6_arc_source_exchange.md) found that every individual win disappeared when the fits were exchanged. Sharing one strength across both orders retained some wins over paired controls on one image, only with mixed fit components.

[D-396](docs/generated/P6_arc_source_transfer.md) found that the wins at one site disappeared when we removed the simulated halo’s direct contribution. On a different image that contribution favored the wrong position.

[D-397](docs/generated/P6_arc_source_crossfit.md) got closer on one simulated image but weakened the signal on another and increased some control peaks. We rejected the change.

[D-398](docs/generated/P6_arc_source_cubic.md) reduced hidden-pixel prediction errors on every development scene. Neither strength rule found the nearest trial on the nearby sites. We kept the original detector.

[D-399](docs/generated/P6_arc_source_residuals.md) showed that residual galaxy light canceled the nearest halo response at one site. Even after removing that error from the calculation, noise alone still moved the highest score to the wrong point.

[D-400](docs/generated/P6_arc_source_feasibility.md) found a combination of artificial error reductions where the nearest point wins at each nearby site under cubic reconstruction. This uses hidden simulation information.

[D-401](docs/generated/P6_arc_source_region.md) found that no shared reduction of the two errors lets all nearby locations beat every no-halo image in this set. One image needs more residual light to win than another can tolerate. The detector remains unchanged.

[D-402](docs/generated/P6_arc_exterior_warning.md) compared predictions from visible parts of each galaxy. Both versions missed the strongest false peak. Subtracting the warning could also weaken a real halo response. The detector remains unchanged.

[D-403](docs/generated/P6_arc_shared_residual.md) found that two reconstructions can agree on the wrong location. When we remove direct noise from the hidden pixels, the same scoring rule favors the same false peak for both predictions on these positive controls. Changing the scoring rule often moves the peak. The detector remains unchanged.

[D-404](docs/generated/P6_arc_shared_transfer.md) found that switching pixel weights moved scores more across the search grid on every nearby injection. Neither change recovered the nearest location.

[D-405](docs/generated/P6_arc_shared_blocks.md) found that the background galaxy and the lens both affect the weights. The nearby result depends on which galaxy is included, and no combination recovered the nearest trial.

[D-406](docs/generated/P6_arc_shared_repeat.md) held the exterior reconstructions fixed and repeated the noise in the hidden pixels. The nearest trial rarely won, even when it often scored positively. These bounds apply only to the simulated measurements and selected search grids.

[D-407](docs/generated/P6_arc_exterior_repeat.md) changed the noise in the visible galaxy and rebuilt the fit. The same broad regions stayed suspicious. The exact top location often moved, and neither fresh matched refit found the nearest halo trial.

[D-408](docs/generated/P6_arc_refit_blend.md) found that even with the correct location known, no weighted average of the matched maps could put it first. This limit applies only to those maps and a single set of weights per patch.

[D-409](docs/generated/P6_arc_refit_radius.md) found a repeatable peak inside the older distance limit. The averaged no-halo image also peaks there, and the nearest trial still loses.

[D-410](docs/generated/P6_arc_refit_angles.md) checked that apparent match by moving only the reference direction. Many other directions also passed. None satisfied the control check on both separate pairs and their mean.

[D-411](docs/generated/P6_arc_positive_response.md) tested whether requiring nonnegative galaxy brightness weakens a simulated halo. The average change was small and depended on the galaxies included. The detector picked the same locations with and without that constraint in the source-only comparison.

[D-412](docs/generated/P6_arc_lens_rivals.md) found that removing the lens adjustment helped against the original competitor on average in nearby patches. The gain disappeared when all locations competed. No-halo controls showed a similar shift against the original competitor.

[D-413](docs/generated/P6_arc_lens_repeat.md) checked whether another fit could flag misleading peaks. The correction weakened the halo’s advantage over matched controls in every nearby paired comparison. [Single exposures](docs/generated/P6_arc_lens_single.md) showed a similar risk. Both checks shared the same clean light inside the search patch.

[D-414](docs/generated/P6_arc_lens_cross.md) found that the change in the reconstructed galaxy contributed more on average to the lost score advantage than the change in the filter. This held for the nearby group when either galaxy was left out. Individual patches differed.

[D-415](docs/generated/P6_arc_lens_margin.md) used the no-halo simulation to correct part of the score. That improved the halo’s advantage over the background in every nearby comparison. The nearest location still never won.

[D-416](docs/generated/P6_arc_lens_freeze.md) found that the halo alone pointed to the right spot in some patches. Even a reconstruction made without the halo left errors that erased those wins. In another patch the isolated halo favored a close neighbor.

[D-417](docs/generated/P6_arc_lens_bound.md) found a patch where reducing the background error enough to beat one wrong location let another win. No uniform reduction worked there with the original fit.

[D-418](docs/generated/P6_arc_lens_conflict.md) showed why success on a single exposure pair could mislead us. Borrowing the scoring filter from a no-halo simulation gave a possible setting for each pair separately, but the settings did not overlap.

[D-419](docs/generated/P6_arc_lens_factors.md) separated the expected halo pattern from the weights given to pixels. Near the halo, changing the weights moved the gap between locations more. It sometimes helped the wrong location. No swap recovered the nearest spot with the reconstruction error still present.

[D-420](docs/generated/P6_arc_lens_blocks.md) traced those weights to uncertainty in the background galaxy and in the foreground lens. Both changed the competition between nearby locations by similar amounts. The estimated measurement noise had a smaller average effect. None of the changes recovered the nearest location.

[D-421](docs/generated/P6_arc_lens_interaction.md) checked whether the galaxy and lens effects add up. Combining them improved the average gap over simple addition near the halo, mostly through the leftover galaxy image. Some isolated halo scores fell relative to the original method. No full search found the nearest spot.

[D-422](docs/generated/P6_arc_lens_scale.md) found that changing the units of one template could reverse which part of the calculation seemed responsible for a weaker halo score. The score itself stayed identical.

[D-423](docs/generated/P6_arc_lens_pairing.md) gave both exposures equal weight. The nearby score drops persisted. They arose mainly within individual exposures.

[D-424](docs/generated/P6_arc_lens_norm.md) found that changing pixel weights mostly affected the strength of the nearby halo score. How well the weighted pattern matched the signal mattered more for the gap to competing locations. The full search still missed the nearest location.

[D-425](docs/generated/P6_arc_lens_response.md) found that the error left by fitting the no-halo image alone was enough to erase every nearby win in the simulation. Changes to the reconstruction after injection could still change close decisions.

[D-426](docs/generated/P6_arc_lens_reference.md) used a second simulated no-halo reference. It reduced average background error but lost every nearby win in the primary paired comparison. We rejected this correction.

[D-427](docs/generated/P6_arc_lens_refit.md) found that changing just the way a simulated reference was scored could erase every nearby win. Changing the reconstructed galaxy also mattered. The ranking of their effects depended on the galaxy.

[D-428](docs/generated/P6_arc_lens_metric.md) separated the pattern from the weights inside that filter. Pixel weighting had the larger effect on nearby margins. Some wider comparisons reversed the ordering.

[D-429](docs/generated/P6_arc_lens_pool.md) tested shared pixel weights on each image without using its twin for scoring. The correct spot came closer to winning on average. The halo response weakened, and the detector still missed the nearest location. We kept the original rule.

[D-430](docs/generated/P6_arc_lens_path.md) ruled out every partial mix of those inverse covariances on these development pairs. Either the closest trial stays nonpositive or a rival always scores higher.

[D-431](docs/generated/P6_arc_lens_null.md) made the filter ignore the pattern that separated two galaxy predictions. It kept the earlier regional wins, but it still missed the closest spot and sometimes weakened the halo score.

[D-432](docs/generated/P6_arc_lens_square.md) ruled out weaker versions of the same correction on these simulations, even with a separate setting for each exposure. We kept the original detector.

[D-433](docs/generated/P6_arc_detail.md) let each arc predict the other. Sharing the extra detail barely changed the average pixel error compared with separate detail, and the predictive log score was worse. The test stopped before halo localization.

[D-434](docs/generated/P6_arc_correspondence.md) found that changing the lens mapping changed which regions appeared to match. Making the grid larger left coverage unchanged. Prediction errors far exceeded the stated uncertainty even without an added halo. We retired these galaxies from tuning. The [source inventory](docs/generated/P6_arc_source_inventory.md) found no verified unused galaxy in the current development pack.

[D-435](docs/generated/P6_field.md) ruled out GOODS-South under the whole-field rule because the area overlaps the Euclid target list. This leaves individual galaxy identities unresolved.

[D-436](docs/generated/P6_fields.md) identified AEGIS, GOODS-N and UDS as spatially separate from the recorded targets. Individual galaxy eligibility is still open.

[D-437](docs/generated/P6_field_photometry.md) found enough bright catalogue rows for a closer check. Only AEGIS and UDS have the required F814W columns in this release. No galaxy is approved for tuning.

[D-438](docs/generated/P6_field_ambiguity.md) found that discarding every row with a warning would leave too few candidates. The catalogue alone cannot tell whether split detections are separate galaxies. Detector development is paused at the source identity check.

[D-439](docs/generated/P6_field_positions.md) found that rounding and numeric precision can explain the position differences across both fields. The original detection tables give no independent estimate of how accurate each position is.

[D-440](docs/research/P6_field_visits.md) checked Hubble's catalogue procedure. Several filter entries can use the same position measurement. We still need to verify which exposures contributed to the original mosaics.

[D-441](docs/generated/P6_field_exposures.md) verified separate Hubble visits through the same filter in both fields. The repeats cover too few candidate centres to check every galaxy this way. Shared errors in mapping the sky remain possible.

[D-442](docs/generated/P6_field_epochs.md) found much wider coverage by pairing separate periods of the original survey. Both periods can contribute to the catalogue that selected the galaxies.

[D-443](docs/generated/P6_field_redundancy.md) found backup frames for most centres in both periods. Differences in exposure time and shared position errors still matter.

[D-444](docs/generated/P6_field_transfer.md) found matching later visit pairs in AEGIS. The repeated UDS visits used a different filter, which can shift the apparent centre of a galaxy.

[D-445](docs/generated/P6_field_identifiability.md) showed that repeated positions can hide shared errors. The available observations cannot tell us how accurate the combined galaxy positions are without additional assumptions or an independent reference.

[D-446](docs/research/P6_field_references.md) reviewed published Hubble and JWST references. Different detection filters or shared observations prevent us from assuming that their position errors apply to our galaxies.

[D-447](docs/research/P6_field_relative.md) shows how to bound the distance between neighbouring galaxies if local distortions and errors from nearby light are known. A shift of the whole image cancels. Repeated images can still share the same local mistake.

[D-448](docs/research/P6_field_centroid.md) traced how Webb images were aligned in AEGIS and UDS. Some reductions use Hubble positions as references. We tested a way to calculate how uncertain light affects a galaxy’s measured centre. Neither field has the independent calibration needed to apply it yet.

[D-449](docs/research/P6_field_passbands.md) compared the published Webb and Hubble filter ranges. [Extra filters](docs/generated/P6_field_overlap.md) could help in AEGIS. Both fields still need a check on how the colour of individual bright regions affects the measured centre. The calculation used published specifications only.

[D-450](docs/research/P6_field_spectroscopy.md) found spatial spectra in AEGIS and UDS. They reveal bright knots, but a map can miss faint light far from the centre. We derived and tested a way to bound that shift. Neither field yet has the required measurements for our galaxy pairs in the studies reviewed.

[D-451](docs/research/P6_field_outskirts.md) checked wider images. A faint patch on the left and the same patch on the right can look identical in a radial brightness profile while pulling the centre in opposite directions. Neither field supplied a validated limit on that shift for individual neighbouring galaxies.

**Current limit · [Independent galaxy checks](docs/research/P6_field_spectral_overlap.md).** The [reliability study](docs/research/P6_D452_scope.md) has been audited. The [sample calculation](docs/generated/P6_field_capacity.md) requires evidence for overlapping light beyond our strict repeat visits. Spectra can reveal distinct emitters, but we still need to verify which patch of light belongs to each. The detector stays frozen before the [matched comparison](docs/research/P6_D453_comparison.md).

[Comparison planning](docs/generated/P6_comparison_budget.md) accounts for uncertain alarm thresholds. [D-457](docs/research/P6_comparison_power.md) shows why the same false-alarm rate can hide a loss of correct locations. The [D-458 pilot design](docs/research/P6_localization_pilot.md) tests whether Lenser would still win with a stricter cutoff for itself and an easier one for each rival. Only the mathematics has been tested. No detector gain has been measured here.

[D-459 review](docs/research/P6_D459_director.md) found examples of overlapping galaxies in both fields, but no independent check that reliably separates neighbouring galaxies from bright knots in a single galaxy across the required sample. Once suitable sources qualify, the next test will compare two ways of tracing light to predict the same hidden pixels. The [statistical check](docs/generated/P6_D459_geometry.md) keeps the existing requirements.

**Public cluster experiment.** Given one image of a galaxy, can a lens model predict where its other images appear? In [D-460](docs/generated/P6_counterimage.md), an oval lens reduced average error but lost close matches. [D-461](docs/generated/P6_counterimage_metric.md) recovered some matches at the cost of more error and more unmatched predictions. We stopped that experiment and kept the halo detector unchanged.

![MACS1206 companion-image predictions. The round model had the most close matches and the original oval model had the lowest set error.](docs/generated/figures/P6_counterimage.png)

<details><summary>Follow the experiments that led to the current question</summary>

| Investigation | What it ruled out or revealed |
|---|---|
| [Shared patterns](docs/generated/P6_arc_common_bound.md) and [source grid shifts](docs/generated/P6_arc_grid_error.md) | Removing common patterns did not recover the nearest location. Shifting the grid also weakened some injected signals. |
| [Repeating mistakes](docs/generated/P6_arc_bias_transfer.md), [subtraction](docs/generated/P6_arc_interference.md) and [strength or sign](docs/generated/P6_arc_signed_bound.md) | Errors repeated across exposures. Adjusting how much we subtracted did not reliably fix the rankings. |
| [Simulation diagnostics](docs/generated/P6_arc_wide_rerank.md), [halo strength](docs/generated/P6_arc_template_strength.md) and [supplied source light](docs/generated/P6_arc_wide_physics.md) | Supplying hidden simulation information helped isolate the signal. The advantage did not carry through to observed images. |
| [Grid competition](docs/generated/P6_arc_joint_risk.md), [noise weighting](docs/generated/P6_arc_grid_information.md) and [lost information](docs/generated/P6_arc_information_path.md) | A detector can find the right neighborhood while confusing adjacent positions. |
| [Exterior prediction](docs/generated/P6_arc_exterior_split.md), [noise paths](docs/generated/P6_arc_noise_paths.md) and [another exposure](docs/generated/P6_arc_paired_exterior.md) | Uncertainty from pixels outside the search region can affect the ranking inside it. A second measurement alone did not resolve that problem. |

</details>

### How to interpret the evidence

- **Simulation scope.** Some simulations use images of real COSMOS galaxies as sources. The halo injections are simulated. The experiments do not establish a detection in telescope data.
- **Registered tests.** The [original plan](docs/preregistration.md), [amendments](docs/preregistration_amendments.md) and [replication](docs/preregistration_v2.md) define the tests. The [seal code](src/lenser/seal.py) checks tags, model manifests and file hashes.
- **Development checks.** The location studies reuse selected galaxies and exposures. A known injection can reveal where the model loses information. A blind search must also reject images without a halo.
- **Data overlap.** See the [audit](docs/audits/P6_audit.md) and [claim C025](docs/claims.md) for the source galaxies shared between training and checkpoint selection in the K1 reference experiment. Test galaxies were held out.
- **External comparisons.** Lenser is independent of [ML4SCI DeepLense](https://github.com/ML4SCI/DeepLense) and [CERN openlab](https://openlab.cern/). We have no matched localization benchmark against either project.

<details><summary>Earlier diagnostic · signal strength and vortex classification</summary>

The [P3 audit](docs/audits/P3_audit.md) discusses the relationship between simulated signal-to-noise and classifier accuracy on vortex images (C014).

![ResNet-18 accuracy against signal-to-noise on simulated vortex images](docs/generated/figures/p3_snr_join_resnet18.png)

</details>

## Reproduce the charts

Start with Python 3.11 and `uv`. The README uses committed results and generated reports. These commands require no GPU, private images or holdout access.

```bash
make setup
.venv/bin/python scripts/make_readme.py --check
uv pip install --python .venv/bin/python "matplotlib>=3.8"
make readme
```

For the simulation and model tests, install the optional dependencies in the same environment.

```bash
uv pip install --python .venv/bin/python -e ".[sim,ml,halo]"
make test
```

### Repository guide

| Path | Contents |
|---|---|
| [src/lenser](src/lenser/) | Simulation, training, evaluation, data access and provenance |
| [scripts](scripts/) · [configs](configs/) | Experiment runners, analysis scripts and versioned settings |
| [results](results/) · [kaggle/jobs](kaggle/jobs/) | Archived measurements and training jobs |
| [docs/learning](docs/learning/) · [docs/decisions.md](docs/decisions.md) | Plain-language explanations and research decisions |
| [tests](tests/) · [docs/audits](docs/audits/) | Automated checks and independent reviews |

## Credits and license

Lenser builds on [DeepLense](https://github.com/ML4SCI/DeepLense), [DeepLenseSim](https://github.com/mwt5345/DeepLenseSim), [lenstronomy](https://github.com/lenstronomy/lenstronomy) and [pyHalo](https://github.com/dangilman/pyHalo).

The [MIT license](LICENSE) covers Lenser code. Reused software and datasets retain their own terms. See the [data cards](docs/data_cards.md) for attribution and licensing.
