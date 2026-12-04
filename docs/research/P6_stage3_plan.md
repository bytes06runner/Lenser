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
