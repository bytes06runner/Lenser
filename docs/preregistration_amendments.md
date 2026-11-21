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
