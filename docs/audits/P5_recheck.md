# P5 re-check: post-hoc decompositions, D-115 and claims C015-C018

Date: 2026-11-23 (IST). Reviewer: the same independent sub-agent as `docs/audits/P5_audit.md`.
Reviewed: `038f4bd` and `f170a57` (`scripts/p5_posthoc.py`, `tests/test_p5_posthoc.py`), `4dcc41a`
(`results/p5/posthoc_v1.json`), `a96b470` (`docs/decisions.md` D-115, `docs/claims.md` C015-C018). The tree was clean at
`a96b470`; this file is the only file written in the repo. No network, no commits. One re-run of the post-hoc script
(output in the reviewer's scratch directory, about 3 minutes, one process) and `make test`.

## Claim table

| # | Claim | Evidence | Result | Note |
|---|---|---|---|---|
| 1 | The script uses the same checked inputs as the confirmatory run | `scripts/p5_posthoc.py:183-187` calls `p5_evaluate.prepare` | PASS | Same path as `p5_evaluate.py`: configs checked against `prereg-v1`, every rung opened with `open_sealed_set` (re-run log: 8 times "opened and verified"), logits hash-checked and tied to the frozen weights, labels and lens ids compared with the sealed rows, information runs checked against their tagged configs. |
| 2 | It uses the same sealed row order | `scripts/p5_posthoc.py:137-144` (added in `f170a57`) | PASS | Every rung's lens ids are compared with R0's, and probabilities and information values are unwrapped with `lenser.evaluate._unwrap`, which refuses rows that are not the sealed lenses in canonical order. This is the same check `run_family` makes. |
| 3 | `p6`: pooled AUCs of information and confidence, per-class AUCs, accuracy and median S/N, and the AUC of a class-only score | `scripts/p5_posthoc.py:56-75` | PASS | Rows are exactly the P-6 rows (cdm and vortex on F3-large, finite `snr_prior`). Pooled AUCs equal `confirmatory_v1.json` to 1e-15. The class-only score gives each row its class's accuracy. With two classes its AUC is that of the class indicator, oriented towards the more accurate class (see L2). |
| 4 | `p3`: per (rung, true class) accuracy and within-group AUCs of refit and oracle S/N, plus the pooled AUC of the group-accuracy score | `scripts/p5_posthoc.py:78-101` | PASS | The rows are the P-3 rows (26,000; pooled AUCs equal the confirmatory ones). Groups where everyone is right or everyone is wrong are stored as None. The group-accuracy score is computed from the same outcomes it is scored against (in-sample), so it is an upper bound for any score that uses only the group (L2). |
| 5 | `composition`: for each predicted class, the true classes, mean confidence, precision and gap; for each true class, the shares of each predicted class and mean confidence; on R0 and F5_pyhalo_0.025 | `scripts/p5_posthoc.py:104-121` | PASS | Matches the docstring. |
| 6 | `c2_context`: share below 3 and median of refit, prior-aware and oracle S/N on F5 cdm | `scripts/p5_posthoc.py:124-133,157-158` | PASS | Matches the docstring. |
| 7 | Known-answer tests cover each function | `tests/test_p5_posthoc.py` | PASS (Low gap) | 5 tests: between-class toy, within-class ranking with a missing value, composition, P-3 groups, information summary. Hand-checkable answers. `run()` and `main()` are not tested end to end (L1). |
| 8 | `posthoc_v1.json` has clean provenance and is labelled post hoc | provenance; `git merge-base` | PASS | `git_commit` f170a57, `git_dirty` false, entry point tracked and clean. f170a57 descends from `models-frozen-v1`. Created 17:09:43 IST, 3 s after the f170a57 commit. Config is `{name: p5_posthoc_v1, post_hoc: true, decision: D-115}` and `results.post_hoc` is true. The input SHA-256 values equal those of the confirmatory run. |
| 9 | Re-running the script reproduces the file | reviewer re-run at a96b470 (scratch output) | PASS | `results` identical (exact equality of the whole dict). Re-run provenance is clean. |
| 10 | P-6 numbers match the reviewer's scratch recomputation | scratch `recompute.json`, `boot_1000.json` | PASS | Per-class AUCs and accuracies equal (e.g. resnet18_scratch cdm 0.7875 / 0.6787, vortex 0.2703 / 0.3530). Class-only AUCs 0.79980 / 0.83281 / 0.94880 equal the reviewer's class-indicator AUCs. Medians 16.646 (cdm) and 9.100 (vortex) equal. |
| 11 | P-3 group numbers match | scratch `boot_1000.json` `per_rung_class_diff`, `auc_stratum_lookup` | PASS | All 42 group differences equal to the 3 decimals stored in scratch, the same groups are undefined, and the group-accuracy AUCs 0.92429 / 0.91304 / 0.95039 are equal. |
| 12 | Composition numbers match | reviewer's own composition on R0 and F5 for all 3 units | PASS | 0 mismatches over 18 predicted-class and 18 true-class entries (counts exact, means to 1e-12). On F5: every true cdm image is predicted no_sub (share 1.0). Mean confidence on them is 0.99999996 / 0.9999999 / 0.99999. The predicted-cdm set is 78 / 39 / 63 images = 1 no_sub plus 77 / 38 / 62 vortex, the same images that were already miscalled cdm on R0. The no_sub-prediction gap is 0.498 for all three. |
| 13 | C2 context matches | a2 JSON, reviewer's own medians | PASS | Refit median 0.2785 (share below 3: 0.9984); prior-aware median 12.88 and oracle median 13.51, none below 3 (prior-aware minimum 6.71; 6.6% of these images flagged non-linear). |
| 14 | C015 | `confirmatory_v1.json`; P5 audit | PASS (wording Low) | The counts and support are correct. "Supported and robust for all three model units" also attaches to C2, which has no model and is exempt from the robustness rule (plan §6). Suggest "C2 supported (no model); P-1, P-3 ... supported and robust for all three units" (L3). |
| 15 | C016 (post hoc): P-6 is a between-class effect; within cdm confidence beats S/N; within vortex neither beats chance; a class-only score beats both | `posthoc_v1.json` `p6` | PASS (post hoc), can move from UNCLEAR | Every part holds for all three units. Within vortex, the S/N AUC is 0.353 / 0.409 / 0.507 and the confidence AUC 0.270 / 0.179 / 0.187. "Neither beats chance" is true. Better: "confidence is worse than chance and the S/N at best equal to it" (L4). |
| 16 | C017 (descriptive): the blind floor is far above chance on R0 and "fails on the same rungs as the networks" | `descriptive_v1.json` | UNCLEAR (wording) | Far above chance on R0 (0.788): PASS. "The same rungs" is loose (M1). |
| 17 | C018 (post hoc): on F5 all three ensembles call every true cdm lens "no substructure" with near-certain confidence; the prior-aware and oracle S/N are high and only the refit S/N is low | `posthoc_v1.json` `composition`, `c2_context` | PASS (post hoc), can move from UNCLEAR | Every true cdm lens predicted no_sub by every ensemble, mean confidence 0.99999 or more. Prior-aware and oracle S/N have medians 12.9 and 13.5 with none below 3, refit median 0.28. Keep "approximate" beside the prior-aware value (linear-Gaussian; 6.6% non-linear) (L5). |
| 18 | D-115 bullets "Run", "Audit", reading rules 1-5, "Post hoc, labelled" | the result files, the P5 audit | PASS (with Low notes) | Each statement is supported and labelled. No result number is typed except design constants (1/10,001, "< 1e-300" as a printing rule). No banned word (rule 12) and no "first" or "outperforms" (rule 6). Small precisions: L3, L4, and rule 2's "unchanged vortex images" also includes one no_sub image. |
| 19 | D-115 "In plain words" paragraph | `posthoc_v1.json` `p6`; reviewer's F3-large confidences | FAIL (wording) | Two statements exceed the evidence (M2): "inside each kind the model's own confidence is as good or better" is false for vortex; "they collapse with full confidence" overstates. |
| 20 | `make test` | full suite at a96b470 | PASS | 600 passed, 1 skipped (network). Up from 595: the 5 new post-hoc tests. |

## Findings

### Medium

**M1. C017's "fails on the same rungs as the networks" is looser than the data.** `docs/claims.md` (C017);
`results/p5/descriptive_v1.json`.
- *Holds:* on F1 at 0.45-0.6″, F2 ×4 and ×8, F3, F7 and R4, the floor and the ensembles are both at or near chance.
- *Exceptions:*
  - **F2_noise_x2:** the floor is at chance (0.334) while the ensembles keep 0.65-0.72.
  - **F3_lens_small, F4_cosmos, F4_cosmos_twin:** the floor is above all three ensembles. **F3-medium, F3-large and F1_psf_0.2:** it is above at least one.
  - **F5 and F6:** the floor (0.55-0.57) is below the ensembles (0.58-0.66).
- My own audit (H3, "fail together") used the same loose wording.
- *Fix:* reword C017 to "far above chance on R0, and at or near the networks' accuracy on most shifted rungs; on F2 noise ×2 the networks keep more". Then mark it PASS (descriptive). The rung-by-rung table belongs beside every accuracy table, as D-115 rule 3 already says.

**M2. Two sentences of D-115's "In plain words" go beyond the evidence.** `docs/decisions.md`, D-115, last bullet.
- (a) "inside each kind the model's own confidence is as good or better":
  - True for cdm.
  - False for vortex. There the S/N AUC (0.35-0.51) is above the confidence AUC (0.18-0.27) for all three units; both are at or below chance, and confidence is markedly anti-informative.
  - Suggested: "inside the cdm class the model's own confidence is better; inside the vortex class neither works, and the model's confidence points the wrong way".
- (b) "they collapse with full confidence when the lens population changes":
  - On F3-large the mean confidence is 0.90 / 0.95 / 0.92, and 65-79% of images have confidence ≥ 0.95.
  - Suggested: "with high confidence".
- This paragraph is a learning aid, not a paper claim, but the repo's rule is that every statement is defensible.

### Low

**L1. No end-to-end test of `run()`/`main()`.** `tests/test_p5_posthoc.py`. The five tests cover the pure functions only. The joining of keys (unit, rung), the measure names and the class indices in `run()` are covered only by the real run. The reviewer's exact re-run and the independent recomputation confirm that run. *Fix:* a dry-run test like the other P5 scripts' (tiny family, `registered_inputs=False`).

**L2. The class-only and group-accuracy scores use the outcomes.** `scripts/p5_posthoc.py:46-53`. For P-6 this is harmless: with two classes the AUC equals the class indicator's, oriented to the more accurate class. For P-3 (14 groups) the ordering of the groups comes from the same correctness it is scored against, so 0.91-0.95 is an in-sample upper bound for "a score that knows only the group". The docstring's "knows the group and nothing about the image" is true, but say "upper bound" when quoting the P-3 number.

**L3. C015 attaches "robust for all three model units" to C2.** C2 has no model and the plan exempts it from the robustness rule. Reword.

**L4. "Within the vortex class neither does better than chance"** (D-115 rule 1, C016) is true, but it hides the stronger fact: confidence is well below chance (0.18-0.27). This is the most direct answer to the title question ("do they know when they are wrong?"), so state it.

**L5. The "high" prior-aware S/N in C018 and D-115** is a linear-Gaussian, noise-free expected value (plan §4). Write "approximate". 6.6% of these images exceed the non-linearity cut. The prior-aware minimum is 6.7, so "high" holds for every image under that approximation.

**L6. `p5_posthoc.py` does not check the code fingerprint during the run**, unlike `p5_evaluate.py:375-377`. The output is still clean and was reproduced exactly, so this is only a consistency point.

## Verdict on C016 and C018

- **C016:** can move from UNCLEAR to **PASS (post hoc)**. The script computes what it says from the checked inputs and row order; the file is clean and reproduces exactly; every part of the claim holds for all three units. L4 is a wording improvement, not a condition.
- **C018:** can move from UNCLEAR to **PASS (post hoc)**, provided "approximate" stays beside the prior-aware S/N (L5).
- **C017:** should go from PASS to UNCLEAR until reworded (M1).
- **C015:** stays PASS, with the small C2 wording fix (L3).
