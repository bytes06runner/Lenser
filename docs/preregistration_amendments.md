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
