# P6 stage 3: plan for a physics-complete retraining, tested once on a fresh sealed ladder (PROPOSAL)

Status: proposal for Srijeet's approval (D-158). Not a pre-registration. Nothing here is built or run yet. When
approved, it becomes `docs/preregistration_v3.md`, is reviewed by an independent reviewer, and is tagged
`prereg-v3` before any stage-3 model sees a stage-3 test image.

Inputs: the registered stage-2 outcome (claims C023-C028), the post hoc diagnosis (`docs/generated/P6_diagnosis.md`,
D-155 as corrected by D-157), and the literature note `docs/research/P6_stage3_research.md`.

## 0. Why a stage 3, and what it may and may not claim

Stage 2 answered its pre-registered question: no registered method met the fix bar (C023). That result stands and
is reported as it is. Srijeet asked (2026-11-29) for the next step: find out why, and build the strongest fix.
Stage 3 is that step. It asks a new question, so it gets its own plan, its own frozen models and its own sealed test.

- **What stage 3 tests:** whether a classifier trained on a physically broad simulator (realistic sources, realistic
  dark-matter populations, varied instruments), told the observing conditions it already knows, (a) stays accurate
  and honest on held-out kinds of realism it never saw, and (b) keeps its clean accuracy.
- **What it cannot claim:** that it "fixes" the v1 or v2 ladders. Those are spent. They are used from now on only as
  development data. Any rung whose generator enters stage-3 training is reported as a **covered shift**, never as
  generalisation.
- **The post hoc readings of D-157 become hypotheses** that stage 3 tests directly, each with its own ablation (§3).

## 1. The method: M7 (physics-complete training)

One network recipe with six changes from M5. Each change targets one stated cause. The literature tags are those of
the research note: [L] strong-lensing evidence, [A] astronomy, [G] general ML only.

| # | Change | Cause it targets (D-155, D-157) | Evidence |
|---|---|---|---|
| 1 | **Varied sources in every class**: real galaxy cutouts (one COSMOS ID pool, disjoint by ID and hash across splits), synthetic multi-clump sources (1-5 clumps) and smooth Sersic, in fixed shares; the source type is independent of the class | real and lumpy sources never seen (F4, N1, R4); source clumps that mimic substructure | [L] strong |
| 2 | **Realistic dark-matter populations**: the cdm class uses pyHalo subhalos with normalisation, slope and minimum mass drawn from broad ranges; line-of-sight halos added to every class (the existing convention: interlopers do not depend on the lens's class) with a randomised amplitude; main-lens multipoles (m = 3, 4) and wider mass, ellipticity and shear in every class | realistic CDM and LOS never seen (F5, F6); fixed-lens shortcut (K2 caveat) | [L] strong |
| 3 | **Instrument bank on one angular grid**: render through several instruments' PSFs, pixel scales and noise; resample to one common angular grid; at least one instrument fully held out (§2) | instrument grids never seen; resampling alone hurts (C027) | [L]/[A] moderate |
| 4 | **Noise-whitened input with condition inputs**: background-subtracted image divided by the known noise level, a fixed arcsinh stretch instead of per-image min-max; PSF width, noise level and pixel scale fed to every ResNet stage (FiLM), with small errors added to these values in training | the network could not know the conditions; min-max scaling changes with contrast | [G]/[A] weak; not found in lensing work |
| 5 | **Protect clean accuracy**: about 30% of each batch fully clean (R0 conditions jointly), separate batch-norm statistics for randomised images, and a light consistency loss between a clean and a shifted render of the same lens | M5 lost R0 accuracy (C023); under 2% of M5's images were R0-like | [G] moderate |
| 6 | **Distance-aware abstention and condition-wise calibration**: spectral normalisation plus a feature-density score (DDU-style) for abstention; temperature per condition group; all fitted only on training-simulator validation data | M1's score saturated (refused almost everything off the reference) | [G] moderate |

Backbone: ResNet-18 pretrained (as M0 and M5), so that changes in data and recipe are not confused with a change of
network. A larger or rotation-equivariant backbone is an optional, separately labelled run only if budget remains.

## 2. The stage-3 test: a fresh sealed v3 ladder

New seeds, a new split id, and source galaxies never rendered in ANY earlier set (checked by ID against every
record). Two groups of rungs, labelled before the tag:

- **Covered rungs** (their generator is in training; reported separately, never as generalisation): R0, the
  blur/noise/lens/source/pyHalo/LOS/instrument rungs of the v2 design re-rendered with new seeds, and the in-range
  combinations.
- **Held-out rungs** (nothing like them in training; these decide the verdict):
  - **H-src**: a source family never used in training (a different real catalogue, or sources with clump counts or
    sizes outside the training range).
  - **H-dm**: CDM populations with a concentration-mass relation or truncation model not used in training, and
    subhalo normalisation and LOS amplitude above the training ranges.
  - **H-inst**: the held-out instrument (Euclid VIS is the candidate, because it is the survey the paper speaks to and
    C027 shows its grid matters), with its real PSF, pixel scale and noise.
  - **H-lens**: multipole amplitudes above the training range, and one main-lens profile family not in training.
  - **H-vortex**: vortex parameters outside the training range.
  - **H-combo**: one realistic combination of held-out source, held-out instrument and realistic CDM (the closest
    thing to a real survey image).

Calibration, temperatures and abstention thresholds are fitted only on training-side validation splits. No
stage-3 quantity is ever fitted on a v3 rung.

## 3. Comparisons and what each one tests

| Run | What | Tests (hypotheses from D-157) |
|---|---|---|
| M7 | all six changes, 5 seeds | the main question |
| A | M7 without change 4 (min-max input, no condition inputs), 3 seeds | does telling the network the conditions matter? |
| B | M7 without change 5 (independent randomisation, no clean fraction, no consistency loss), 3 seeds | was M5's clean-accuracy loss caused by too few clean images? |
| C | M7 with smooth Sersic sources only (no change 1), 3 seeds | is source realism what fixes the real-source rungs (reading 3)? |
| M0, M5 | the frozen stage-1 and stage-2 models, evaluated on v3 | replication of C024, and M7 versus M5 head-to-head |

## 4. Metrics and verdict (same machinery as stage 2, so results are comparable)

- Main score: worst-class Brier; "fixes" a rung if Holm-significant, the 4-of-5 seed rule holds, the change is at
  least the minimum effect (0.01), and the worst-class Brier is below 0.60 (the stage-2 rules, unchanged).
- Seed-inconsistent significant rows are reported as "significant for the pooled ensemble but not consistent across
  seeds" (D-156), now registered in advance.
- Clean images: the stage-2 R0 rule unchanged (one-sided upper 95% bound of the accuracy drop below 0.01 and of the
  worst-class Brier increase below 0.01, against M0).
- **Verdict "generalises"**: M7 fixes at least 4 of the 6 held-out groups (each group fixed if a strict majority of
  its rungs is fixed) AND passes the R0 rule. "Partly": 2-3 groups. Covered rungs are reported separately and never
  count towards this verdict.
- Ablations: each is compared with M7 on the rungs its hypothesis names (paired, Holm within the ablation); a
  hypothesis is supported if removing the change makes those rungs significantly worse.
- The number of tests, family sizes and the minimum detectable effect (power) are computed by a committed script
  before the tag, as in stage 2.

## 5. Compute (projection; a committed script recomputes it before the tag; rule 9)

- GPU (Kaggle T4), scaled from the measured 1.25 T4-hours per seed of the 90,000-image M5 run: M7 about 6.5 h,
  ablations A-C about 3.9 h each, overhead about 2.5 h; about 20-25 T4-hours, inside one weekly quota (the current
  quota resets around 5 Dec). If rendering forces a smaller set, images per class are cut before seeds.
- CPU: rendering the stage-3 training sets and the v3 ladder (real sources, pyHalo with LOS and the instrument bank
  are the slowest). Timed on a small batch first; Kaggle CPU sessions and the Mac (at most 4 workers).
- Srijeet approves the scripted projection before any GPU run.

## 6. Order of events

1. Srijeet approves this proposal (scope, hold-outs, verdict rule, compute).
2. Build (separate coding sessions, each with tests and an independent code check): sources, populations and
   multipoles, instrument bank, input and conditioning, recipe changes, abstention and calibration. Development runs
   use only v1/v2 and design data.
3. Write `docs/preregistration_v3.md`; independent review; render and seal the v3 ladder; leakage check; power and
   GPU projection committed; tag `prereg-v3`.
4. Train M7 and the ablations; freeze (`models-frozen-v3`, strictly later).
5. Evaluate once on v3; statistics; P6 stage-3 audit; claims; README.

## 7. Risks

- **Scope.** This is a large build (new source families, an instrument bank, a new input pipeline). It extends P6
  by Srijeet's explicit request; the stage-1 and stage-2 results are already complete and audited, so the paper is
  safe whatever stage 3 finds.
- **Held-out rungs that are too easy or too hard.** Their ranges are fixed in the plan before any stage-3 model
  exists, using only design data.
- **Change 4 is new for lensing**; it may not help. Ablation A measures that.
- **A success on covered rungs only** is not a "generalises" verdict, by construction.

## Amendment after research round 2 (D-160, 2026-12-05)

Approved by Srijeet on 2026-12-05. D-160 replaces §1's change list where they differ:
- counterfactual triplet bank, streamed painting at supersampling 4 (R0 kept at the recipe's supersampling 1);
- a continuous instrument family with a support gate;
- CE + Brier loss with group-DRO weights;
- one-way privileged-teacher distillation in place of the symmetric consistency loss;
- D4 view disagreement, an error predictor and a minimax class bias for honesty.

The data engine is D-159. The v3 ladder renders every rung except R0 at supersampling 4. Rejected and parked ideas are listed in D-160 and `docs/later.md`.

## Development review (2026-12-12)

The bank and teacher are built. The small and medium student pilots reached their session limits and saved
checkpoints. The previous large-bank run was cancelled. The current pilots can inform a development decision.
The v3 plan still needs its own data design, review and tag.

### What the comparison should answer

DeepLense develops classifiers, simulation tools and representations for lensing. Its Lens-LeJEPA work makes
physical use of rotations and reflections and studies performance when labelled data are scarce. Lenser's
benchmark asks whether a model's confidence stays reliable when the simulated observing conditions, source or
mass model changes. Ranking methods requires predictions on the same images under the same label definition.
Lens finding, pixel-level perturber localisation and estimation of the dark-matter population each require
their own comparison. [DeepLense project index](https://github.com/ML4SCI/DeepLense#research-map) ·
[Lens-LeJEPA workshop abstract](https://representations-physical-sciences.github.io/workshop-2026/papers/paper-54.html)

First compare M7, M0 and M5 on the same development scenes. Give each model its own documented input
preprocessing. Use the worst-class Brier score for probability quality, accuracy for classification, and
error versus coverage for deciding when to abstain. Compare brightness-only, observing-metadata-only and
arc-masked controls. On matched counterfactuals, keep the same source, macro lens and instrument while
changing the injected perturbation. Report the paired probability change and false positives on smooth images.
Use whole lens scenes as the resampling unit and account for repeated source galaxies. A useful model should
respond to changes in the arc caused by the injection while staying stable when a nuisance changes.

Separate the teacher effect with a matched teacher-off run. Keep the lens bank, condition prior, clean-image
share, paired images, checkpoint selection and training compute fixed. The existing ablation B measures a
bundle of three changes. The old teacher ECE check separates rows of the fixed validation set, so a lens
triplet can span the temperature fit and scoring sets. Before using a teacher for confirmatory candidates,
fit and check calibration on disjoint lens and source IDs, apart from checkpoint selection. Compare teacher
and student behaviour by class and range of degradation. A calibrated clean-view teacher alone does not
guarantee good probabilities on observed views. The tower-property argument requires the observed view to
be a label-independent degradation of the teacher representation, conditional on any shared observing
information. Fine instrument sampling can retain structure absent from the teacher's pixel grid.

### What would make a result scientifically useful

Use a genuinely different macro-lens profile for a held-out family. The multipole parameter in the current
bank config caps the Gaussian standard deviation. It permits occasional draws above that cap in amplitude,
so a cut there defines a tail test. Keep a distinct, physically feasible held-out PSF and noise covariance
family, and track the parameter support of each rung. Define an injection-and-recovery experiment on a
separate observational-background sample with known injected masses and locations. A recovery curve at a
fixed false-positive rate is interpretable for observers. The real-source mock lenses and the observational
cutouts already in Lenser serve different purposes, and the cutouts lack three-class truth labels.
[Angular complexity, arXiv:2310.10714](https://arxiv.org/abs/2310.10714) ·
[Euclid sensitivity, arXiv:2211.15679](https://arxiv.org/abs/2211.15679) ·
[Realistic substructure detection, arXiv:2401.16624](https://arxiv.org/abs/2401.16624) ·
[Shift sensitivity in population inference, arXiv:2411.05905](https://arxiv.org/abs/2411.05905)

The practical GSoC contribution is the benchmark harness and a reproducible report that an upstream mentor
can run on a classifier of their choice. DeepLense sits under ML4SCI. CERN-HSF has its own program listing.
[ML4SCI 2026 listing](https://summerofcode.withgoogle.com/programs/2026/organizations/machine-learning-for-science-ml4sci) ·
[CERN-HSF 2026 listing](https://summerofcode.withgoogle.com/programs/2026/organizations/cern-hsf) ·
[GSoC timeline](https://developers.google.com/open-source/gsoc/timeline)

### External comparison candidates

- **Same task.** The masked-autoencoder lensing paper reports a simulation-only three-class result and
  explicitly leaves observational shift open. Its repository lists a classifier artifact. Verify which
  configuration produced the artifact, establish its reuse terms and confirm the input transform before
  proposing it as a frozen external baseline on the common ladder.
  [Paper](https://arxiv.org/abs/2512.06642) · [Artifact and setup](https://github.com/achmadardanip/mae-lensing)
- **Physics-aware representation.** Polar coordinates improved subhalo mass detection in simulated
  Hubble images. A matched Cartesian and polar comparison is worth a separate development experiment
  if the perturbation controls show that arc geometry is limiting the current models. Determine the
  lens centre from accessible inputs. Apply the same centre estimation and interpolation to every class.
  [Campbell et al.](https://arxiv.org/abs/2607.02663)
- **Information limit.** Recent simulator work measures which substructure signals can be absorbed by
  the macro lens and flexible source. For hard cases, stratify injection recovery by location relative
  to the arc and compare known-macro and refitted-macro sensitivity. An image-level three-class score
  cannot replace a subhalo mass-function measurement.
  [Adam](https://arxiv.org/abs/2608.18224)
