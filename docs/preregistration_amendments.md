# Amendments to the pre-registration (after `prereg-v1`)

The plan in `docs/preregistration.md` is fixed by the tag `prereg-v1` (commit `a173c27`). It is never edited. Any
change is recorded here, dated, with its reason, and fixed by its own git tag. By §11 every amendment is post hoc;
each entry says what existed when it was made, so a reader can judge whether it could have been influenced by data.

## A1 | 2026-11-21 | S1 resamples raised from 2,000 to 10,000 (tag `prereg-v1-a1`)

- **What the plan says (§5):** S1 = the change of each of five metrics from R0 on each of the 20 other rungs, for each
  of the 3 ensembles (60 tests per family), two-sided, 2,000 bootstrap resamples, Holm within the family at 0.05.
- **The defect:** a two-sided bootstrap p-value that agrees with the percentile interval (the rule of §6) is twice the
  smaller tail, so its smallest possible value with B resamples is 2 / (B + 1). With B = 2,000 that is above Holm's
  first level for 60 tests (0.05 / 60), so S1 could never reject anything, whatever the data. Found while writing
  the code for S1 (`tests/test_secondary.py::test_every_secondary_family_can_reach_significance` checks every
  secondary family this way; S2, S3, S4 and the confirmatory family pass).
- **The change:** S1 uses B = 10,000 (smallest two-sided p = 2 / 10,001, below 0.05 / 60). Everything else in S1 is
  unchanged: metrics, rungs, ensembles, resampling unit and strata, two-sided rule, Holm at 0.05.
- **What existed when it was made:** no final model had been trained, frozen or evaluated; no prediction on any
  sealed set existed. The information-limit runs on the sealed lenses (inputs to C2, P-3, P-6, not to S1) had started.
  S1 involves no information values. The change could not have been chosen to favour any outcome.
- **Reported:** S1 with B = 10,000, labelled "amendment A1"; the results file also records that the pre-registered
  B = 2,000 could not reject by construction.
- **Machine form:** `configs/p5_secondary_v1.yaml` (S1-S4 settings, all read from the plan text; `bootstrap_resamples`
  of S1 is the only amended value). Code: `src/lenser/secondary.py`, `scripts/p5_secondary.py` (D-095).

## A2 | 2026-11-21 | Direction of S3 and S4; two corrections to A1 (tag `prereg-v1-a2`)

- **Why:** an independent review of the secondary-family code (`docs/audits/QA_2026-11-21_D092_D096.md`, M-1) noted
  that §5 says, for the secondary families, "differences are two-sided", while the code runs S3 and S4 one-sided.
- **Decision (an interpretation of §5, recorded as an amendment because it is made after the tag):** S3 and S4 keep
  the one-sided direction of the confirmatory hypotheses they repeat. S3 re-runs P-3, P-6 and P-1 under changed
  conditions, and S4 re-runs C2 at other thresholds; each is a robustness check of a stated, directional prediction,
  and the confirmatory test it repeats is one-sided. "Two-sided" applies to the families of CHANGES with no predicted
  direction: S1 (each metric's change from R0) and S5 (each fix's change). P-1's intersection-union form has no
  two-sided version. Reachability is unchanged (S3: 1 / 2,001 < 0.05 / 12; S4: exact binomial).
- **S1 accuracy (no amendment, recorded for clarity):** the accuracy family of S1 uses the exact two-sided McNemar
  test, as §6 prescribes for accuracy ("Exact McNemar for accuracy"); the other four S1 metrics use the two-sided
  paired bootstrap with the A1 resamples.
- **Corrections to the text of A1:** (1) A1 says the reachability test also covers S4 and the confirmatory family;
  at the time of A1 it covered S1, S2 and S3 only. It now covers all of them
  (`tests/test_secondary.py::test_every_secondary_family_can_reach_significance`). (2) A1 says the information-limit
  runs "had started"; more precisely, run c was finished and committed and the others were running. Neither
  correction changes A1's content.
- **What existed when it was made:** the same as for A1 (no trained final model, no prediction on any sealed set).

## A3 | 2026-11-21 | The U11 real-image protocol in full (tag `prereg-v1-a3`)

- **What the plan says (§9; D-068):** an exploratory, label-free report on HST cutouts of known lenses (confidence and
  abstention distributions only), not part of any family, never called a validation.
- **Why an amendment:** the protocol below fixes the samples, exclusions, preprocessing and analyses in advance, and
  goes beyond §9 in three ways: a Euclid sample (D-068 named it, §9 did not), negative controls, and label-free
  analyses beyond confidence and abstention (symmetry consistency, out-of-distribution scores, disagreement). The
  research behind it: `docs/research/P5_real_data_options_2026-11-21.md`. Machine form: `configs/u11_protocol_v1.yaml`.
- **Samples:** SLACS grade A lenses in ACS F814W (primary) and WFC3/IR F160W; SLACS grade X targets (imaged by the
  same programme, not lenses) as negative controls; Euclid Q1 grade-A lenses (Strong Lensing Discovery Engine,
  `lens.zip`) with one off-lens patch per lens as a control, and a sub-analysis of those with an Einstein radius near
  the training value. BELLS and BELLS GALLERY are not included: no scripted source of their coordinates was available
  today; they can be added only by a later amendment made before the U11 inference.
- **Key reasoning, in plain words:** no real lens has a true substructure label, so accuracy cannot be measured. But a
  lens's class cannot change when its image is rotated or flipped; if a model's answer changes, at least one answer
  is wrong, which gives a lower bound on its errors without labels. If it changes its answer while confident every
  time, it does not know it is wrong. The same bound is computed on the sealed rungs, where the true error rate is
  known, so the reader can see how tight the bound is. Non-lens galaxies and empty sky have a known answer: any
  confident substructure call there is wrong.
- **What existed when it was made:** the real images were being downloaded (Euclid `lens.zip`, SLACS cutouts); no
  final model had finished training; no model of this project had seen any real lens image.

## A4 | 2026-11-21 | Syntax correction of A3's machine file (tag `prereg-v1-a4`)

- **What:** `configs/u11_protocol_v1.yaml` as tagged `prereg-v1-a3` was not valid YAML: several plain-text values
  contained a colon or brackets inside a brace mapping, so no program could read the file. Found by the end-to-end
  test of the U11 analysis script before anything was run on real data.
- **Change:** the free-text values are now quoted. Every word is unchanged: removing the added quotation marks
  reproduces the tagged file except for alignment spaces. The A3 text in this document was never affected.
- **Guard:** `tests/test_configs_parse.py` checks that every committed config parses.
- **What existed when it was made:** the same as for A3 (no frozen model; no model had seen a real lens image).

## A5 | 2026-11-23 | S5 resamples raised from 2,000 to 10,000; how the fix models are frozen (tag `prereg-v1-a5`)

- **What the plan says (§5, §8, §10):** S5 = for each fix and each rung it applies to, the change in NLL and in ECE
  relative to its uncorrected baseline, one family per fix, two-sided (A2), 2,000 resamples, Holm at 0.05. §10 orders
  the freeze of the 15 final models before any evaluation, but does not say how the models of fixes 3 and 4, which
  are trained only in P6, are frozen.
- **Defect 1 (the same as A1):** the smallest two-sided p with B resamples is 2 / (B + 1). The families of fixes 1, 2
  and 5 have 3 ensembles x 21 (or 17) rungs x 2 metrics = 126 (or 102) tests; 2 / 2,001 is above 0.05 / 126 and
  0.05 / 102, so they could never reject anything. **Change:** S5 uses B = 10,000 for every fix (2 / 10,001 is below
  0.05 / 126). Nothing else changes: metrics, rungs, baselines, resampling unit, two-sided rule, Holm.
- **Gap 2 (procedure only):** fixes 3 and 4 produce new models after `models-frozen-v1`. **Change:** they are trained
  from their registered settings (`configs/p6_fixes_v1.yaml`, unchanged), their weights hashed into
  `models/FIXES_MANIFEST.json`, committed, and tagged `fixes-frozen-v1` on a strictly later commit BEFORE any of them
  sees a sealed set; they are loaded only through a loader that re-hashes them against the manifest stored at that
  tag, as `frozen_model_path` does for the 15 final models. No fix model is retrained or re-selected after that tag.
- **What existed when it was made:** P5 was complete: the 15 frozen models had been evaluated on every sealed rung
  (confirmatory, S1-S4, descriptives; `results/p5/`), so the uncorrected NLL and ECE on every rung were known, and
  P-5 had used the R0-validation temperatures of fix 1. No fix had been evaluated as a fix: no S5 statistic existed,
  no model of fixes 3 or 4 had been trained, and no fix-5 temperature had been fitted. The two changes fix only
  whether a family CAN reject and the order of events; neither depends on any result, and neither could be chosen to
  favour an outcome.
- **Machine form:** `configs/p6_s5_v1.yaml` (S5 settings read from the plan, `bootstrap_resamples` the only amended
  value); `tests/test_secondary.py::test_s5_families_can_reach_significance`.
