# P6 re-check: corrections after the P6 audit (D-156), claims C023-C029, the post hoc diagnosis (D-155), README

- **Date:** 2026-11-29 IST.
- **Repo state checked:** `main` at `91278db` (clean apart from an untracked `AGENTS.md`). `docs/audits/P6_audit.md` is unchanged from the reviewer's file.
- **Reviewer:** the same independent reviewer sub-agent, with the same rules. It edited nothing except this file. Scratch code is outside the repo.
- **Scope:**
  - the 6 FAIL/UNCLEAR rows of `docs/audits/P6_audit.md`, against the new text (D-156, README, learning note, `docs/claims.md`, `docs/data_cards.md`);
  - claims C021 and C023-C029 against their evidence;
  - D-155's four readings and its plain-words paragraph;
  - the README's generated section and hand-written text.
- **Recomputed with own code:**
  - every M0, M5 and K1 number in `results/p6/diagnosis_v1.json` (accuracy, worst-class Brier, confident-error rate), from the per-member v2 arrays (hash-checked by the audit) and `stage2_checks_v1.json`;
  - M5's labels grouped by training coverage, using the plan's §1 split (covered F1, F2, F3, N2; contrast-covered F7, R4a; unseen F4, F5, F6, R4b, N1);
  - which classes M1 refuses on R0, F5, F6, F1_psf_0.6 and C1 for both ResNets;
  - the R0 lens settings of the preset and M5's config.
- **Provenance and tests:**
  - The diagnosis file is clean, from aa77dc4, and its entry script matches that commit. `build()` re-run from the repo reproduces it exactly. The generated page equals the script's rendering, except that the list order of one section follows the JSON's sorted keys.
  - `tests/test_readme.py`, `tests/test_repo_hygiene.py`, `tests/test_p6_stage2_review.py` and `tests/test_p6_diagnosis.py`: 58 passed, 1 skipped.

## Table

| # | Claim | Evidence file | Result | Note |
|---|---|---|---|---|
| **R1** | **The six items of the P6 audit** | | | |
| R1.1 | Audit 1.10 (D-154 wording) | D-156 | PASS | D-156 states that the crashed run's log printed per-family Holm counts, no test-level value, label or verdict, and that the repair is safe because the run is deterministic. This matches `Lenser_runs/logs/p6_confirm_stats.log`. D-154 itself is left as written. |
| R1.2 | Audit 6.4 (README status) | `README.md` l.24-28 | PASS | Now says the models were frozen and evaluated once, points to the audit, and says stage-2 results appear only as audited claims. Nothing in it is out of date or overclaimed. |
| R1.3 | Audit 6.5 (learning note) | `docs/learning/P6_explained.md` | PASS | M3 is marked dropped before the tag. M1 is described by its rule, and the description matches the data: R0 coverage 0.80 (pt) and 0.796 (scratch); coverage 0 on F1_psf_0.6 and C1. The "negligible change" rule has the registered values. The fix-3/4 rows point to `s5_fix3_fix4_v1.json`. §5 remains a placeholder, as the note says. |
| R1.4 | Audit C021 (F5 clause) | `docs/claims.md` C021, D-156 | PASS (secondary, post hoc) | The reworded clause matches `posthoc_v1.json`. vit_tiny F5_pyhalo_0.1 is +0.0097 [+0.0022, +0.0114]. The other F5 rows are within ±0.0003; scratch's are significantly but negligibly better, so "nearly so" fits. "Small" replaces "slightly". D-156 also corrects D-128 item 4. The register row can move to PASS. |
| R1.5 | Audit 4.4 (K1 galaxy overlap) | `docs/data_cards.md`, D-156, C025 | PASS | The overlap is recorded, with its limited effect (checkpoint choice only) and the held-out bucket-8 test galaxies. That matches the audit's counts and buckets. The Kaggle dataset statement in the card was not checked (no external contact). |
| R1.6 | Audit 5.3 ("no detectable effect" for significant rows) | D-156 | PASS | A reading rule written after the results and labelled POST HOC. Registered labels and verdicts are unchanged. "13 rows" and the H-M5c example are correct. |
| **R2** | **New claims** | | | |
| C021 | (see R1.4) | | PASS (secondary, post hoc) | |
| C023 | As pre-registered: no post-hoc method met "yes, post hoc", and neither M5 nor M6 met "yes, by retraining" (0 unseen families, M5 fails R0). M1's family fixes (F5, F6 on both ResNets) come from abstaining on the true cdm images, not from detecting realistic CDM. | `stage2_stats_confirm_v1.json`, audit 3.1-3.5, 3.9 | UNCLEAR | The first sentence is exactly the registered result (PASS). The second sentence is correct in substance. On F5_pyhalo_0.025, M1 refuses 2,499 of 2,500 (pt) and 2,500 of 2,500 (scratch) true cdm images and answers almost only no_sub and axion. On F6_los_1 it answers 153 and 119 cdm images. But this is a post hoc reading, from the audit's note, not part of the registration. Inside a claim that opens "As pre-registered" it carries no POST HOC label. Also, M1 already refuses about 45% (pt) and 33% (scratch) of cdm images on clean R0 images. |
| C024 | As pre-registered: C022 replicates on the fresh v2 ladder for every architecture | `m0_replication`, audit 3.11 | PASS | 19/20, 19/20 and 18/20 rungs at or above 2/3. Note: the plan registers this replication as descriptive point estimates ("descriptive, as C022 was"). Adding "DESCRIPTIVE (point estimates)" would match C022's wording. |
| C025 | DESCRIPTIVE (K1): far higher accuracy and far lower worst-class Brier than the frozen model on each K1 rung, so the collapse is not an information limit there; galaxy overlap stated | `stage2_checks_v1.json`, audit 2.9, 4.4 | PASS (descriptive) | K1 vs M0, accuracy / worst-class Brier: F1_psf_0.6 0.910 / 0.211 vs 0.333 / 2.000; F2_noise_x8 0.802 / 0.473 vs 0.337 / 1.525; F3_lens_large 0.842 / 0.289 vs 0.407 / 1.778; F4_cosmos 0.933 / 0.151 vs 0.394 / 1.785; R4a 0.886 / 0.177 vs 0.333 / 2.000. Re-run in the audit. The conclusion is limited to "those rungs", which is correct. |
| C026 | As pre-registered (K2): separated by this network; the lens is fixed, so the network may use it | `k2`, audit 2.10 | PASS | AUROC 0.9999995, interval lower bound 0.9999974 > 0.65. The caveat is correct: the preset's lens mass, ellipticity and shear sigmas are 0 (`lenser.sim.deeplense_like`), and F5 keeps them. "Fixed at F5" would read better as "fixed in the F5 conditions". |
| C027 | As pre-registered (controls): C1 supported for every architecture; C2 not supported, so D-130's contrast mechanism is not supported | `control_reading`, `controls`, audit 3.10 | PASS | Matches the registered reading. These are M0 results (frozen stage-1 ensembles), which is implicit; say "for the frozen stage-1 ensembles" in the paper. |
| C028 | H-M5c not supported; POST HOC: on F7_euclid_vis M5 is significantly worse than fix 3 when pooled but not consistent across seeds | `h_m5c`, `labels`, D-156 | PASS (post hoc) | +0.673 [0.643, 0.703], Holm-significant; seed changes +1.39, -0.41, -0.33, +0.68, +0.83 (3 of 5 positive). Labelled post hoc. |
| C029 | POST HOC, DESCRIPTIVE: M5 labelled fixes or helps on every covered rung; confident-error share near zero there; only helps on unseen families; loses accuracy on R0 | `diagnosis_v1.json`, `P6_diagnosis.md`, D-155 | PASS (post hoc, descriptive) | Own recomputation: every diagnosis number matches (largest difference 1e-16). Covered: 5 fixes, 5 helps. Unseen: 9 helps. Contrast-covered: 1 fixes, 2 helps. Covered confident-error shares are 0.000-0.035 (M0: 0.006-1.000). R0 accuracy is 0.984 for M0 and 0.819 for M5. In a paper, say beside it that the covered "helps" rows keep worst-class Brier 0.61-0.74 and that only the F3 family is fixed (row R3.2). |
| **R3** | **D-155 readings (post hoc)** | | | |
| R3.1 | Reading 1: the information is in the images (K1, K2); a training-coverage failure, not an information limit, on those rungs; K2 lens caveat | D-155, `stage2_checks_v1.json` | PASS | Supported for the five K1 rungs, and for F5 only with the stated lens caveat. "F3 shows that shortcut breaks once the lens varies" is a reading of M0's F3 collapse and K1-F3's recovery. K2 itself was never tested with a varying lens, so this is a plausible inference, not a measurement. |
| R3.2 | Reading 2: "M5 works where its training covered the shift" | D-155, `family_verdicts`, `diagnosis_v1.json` | **FAIL** | The detail after the heading is accurate. The heading overclaims. By the registered family rule, M5 fixes only F3 of the covered families: F1 and F2 are not fixed, and N2 is "helps". On 5 of the 10 covered rungs M5 stays above the 0.60 bar (worst-class Brier 0.61-0.74). Accuracy on F1_psf_0.45, F1_psf_0.6, F2_noise_x8 and N2 is 0.39-0.45, near chance. And M5 lost clean accuracy on R0, a condition its training did include. Accurate wording: it became far less overconfident on the covered shifts, and fixed the lens family. |
| R3.3 | Reading 3: what M5's training lacked "maps onto the remaining failures" | D-155, `P6_diagnosis.md` | UNCLEAR | Partly true by construction: the unseen families are defined as what M5's training lacked. So the mapping is a hypothesis about causes, not evidence for them, and it is not labelled as one. One fact does not fit the instrument story cleanly: on F7_euclid_vis the stage-1 fix-3 ensemble has worst-class Brier 0.763 against M5's 1.436 (`descriptive`). Fix 3 had no contrast randomisation, so the contrast axis may itself have hurt there. |
| R3.4 | Reading 4: why M5 lost clean accuracy | D-155, `configs/p6_m5_v1.yaml` | **FAIL** | The 0.0156 share (0.25³) is correct, but the reading has three problems. (a) "Conditions were drawn jointly at their extremes" is not what the config does: each condition is drawn independently, log-uniform over a wide range. (b) It omits that every M5 training image also had a widened lens population (mass, ellipticity and shear sigmas 0.3 / 0.3 / 0.12, with no keep probability), while R0's lens is fixed. (c) "Almost no training image was R0-like" counts only exact R0 values; the draws near R0's values are not counted. The causes are untested (no ablation), so they should be called candidate explanations. |
| R3.5 | D-155 "in plain words" | D-155 | UNCLEAR | "The networks fail because they were never shown these kinds of images, not because the images lack the information" goes further than reading 1. It is shown only for the five K1 rungs, plus F5 with the lens caveat. There is no in-domain reference for F6, F7, R4b or N1. "The retrained model already became honest on the conditions it was shown" is true for the confident-error share. It omits the loss of accuracy on R0 and on the strongest blur/noise rungs. |
| **R4** | **README** | | | |
| R4.1 | The generated section lists only claims whose register row is PASS | `README.md`, `docs/claims.md`, `tests/test_readme.py` | PASS | It lists C001-C020, C022 and C023-C027, and names C021, C028 and C029 as not verified. This is consistent with the register at 91278db, and the test passes. After this re-check: C021, C028 and C029 can move to PASS, and C023 to UNCLEAR. `make readme` must then be re-run, so that C023 leaves the generated list until it is reworded. |
| R4.2 | Hand-written README text has no overclaim | `README.md` | PASS | The project description, status table and P6 paragraph state no result. |

## Remaining FAIL and UNCLEAR items, and what would fix each

FAIL (2):
1. **R3.2, D-155 reading 2.** In a new dated entry (D-155 stays as written), replace "M5 works where its training covered the shift" with, for example: "on the covered shifts M5 is far less overconfident (confident-error share at most 0.035) and is labelled fixes on 5 of 10 rungs and helps on the rest; by the registered family rule it fixes only F3". Mention the near-chance accuracy at the strongest blur and noise.
2. **R3.4, D-155 reading 4.** State the draws correctly (independent, log-uniform, each kept at R0 with probability 0.25). Add that the lens population was widened for every M5 training image. Call these candidate explanations, since no run tested them.

UNCLEAR (3):
3. **C023.** Split the claim, or label the second sentence "POST HOC:". Optionally add that M1 already refuses about a third to a half of cdm images on R0. Then re-run `make readme`.
4. **R3.3, D-155 reading 3.** Call it a hypothesis. Note that the correspondence follows partly from how "unseen" was defined. Mention fix 3's lower worst-class Brier on F7_euclid_vis (0.763 vs 1.436).
5. **R3.5, D-155 plain words.** Limit "not because the images lack the information" to the rungs with an in-domain reference (K1 rungs; F5 with the lens caveat). Add that M5 lost accuracy on clean images.

Register updates supported by this re-check (for the author to make):
- C021: PASS (secondary, post hoc).
- C028: PASS (post hoc).
- C029: PASS (post hoc, descriptive).
- C023: UNCLEAR until reworded.
- C024-C027: stay PASS. Recommended: add "DESCRIPTIVE (point estimates)" to C024, and "for the frozen stage-1 ensembles" to C027.
