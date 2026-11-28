# P6 stage-2 pre-registration review (before `prereg-v2`)

Reviewer: independent reviewer agent, 2026-11-28. Given: the repo, the phase goal and a checklist only.
Scope: `docs/preregistration_v2_draft.md` (plan), `configs/p6_stage2_v1.yaml`, `configs/p6_stage2_tests_v1.yaml`,
`scripts/p6_stage2_{methods,stats,leakage,checks}.py`, `scripts/p6_power_v2.py`, `scripts/p6_freeze_v2.py`,
`src/lenser/{seal,stage2,stage2_stats,baselines}.py`, `kaggle/jobs/p6_{m5,k1,k2}_v1*`, D-127 to D-147.
Nothing heavy was run. Targeted tests: `pytest tests/test_p6_*.py` (71 passed), `tests/test_seal.py`,
`test_stage2*.py`, `test_p6_stage2_*.py` (89 passed). Data read: committed records, `results/p6/features_v1.json`
(development set), the metadata in the v2 sealed block sidecars (galaxy ids and label order only; no images, no
model). No repo file other than this report was changed.

## Table

| # | item | evidence (file:line) | result | note |
|---|---|---|---|---|
| 1.1 | Two-sided paired bootstrap, stratified by class, B = 20,000 | stage2_stats.py:57-71; p6_stage2_v1.yaml:76; p6_stage2_stats.py:252-255 | PASS | doubled smaller tail; `--n-boot` refused for confirm |
| 1.2 | Galaxy-clustered resampling on F4/R4 | p6_stage2_v1.yaml:78; stage2_stats.py:23-49; p6_stage2_stats.py:128 | UNCLEAR | Clusters are formed WITHIN each class. In v2, 799 of 1,402 bucket-8 galaxies appear in all three classes, so the dependence between classes is dropped. The plan does not say "within class". If the cluster array is missing, `.get` silently returns None and the run goes unclustered (stats:128). |
| 1.3 | Holm alpha 0.05/3 for M1, M2, M4; 0.05/3 for M5, M6, H2H; 0.05 for controls and H-M5c | p6_stage2_v1.yaml:80; tests_v1.yaml:13,22; p6_stage2_stats.py:135,140,142,146,155,199 | PASS | |
| 1.4 | Family sizes | plan:143-148; config:84-87 | FAIL (wording) | The code gives 66 (M1, M2, M4) and 22 (M5, M6, H2H) tests. The plan says "60 ... 20 ... N added" and "0.0167/62". 62 is wrong; it should be 66, 2.5e-4. The conclusion (attainable p < first Holm step) still holds. |
| 1.5 | "Fixes" bound: one-sided upper at alpha/m < 0.60 | plan:158-159; p6_stage2_stats.py:74-76,157,167; stage2_stats.py:74-76 | PASS | m = units x rungs; H-M5c gives 0.05/2 |
| 1.6 | 4-of-5 seed rule, member i vs member i | plan:139-141; stage2_stats.py:130-144; p6_stage2_stats.py:72-73,80 | PASS (fragile) | Pairing comes from `zip` over sorted keys, with no check of 5 vs 5 (`zip` truncates silently). `of: 5` in the config is never read. |
| 1.7 | R0 non-inferiority (+0.01 worst-class Brier, 1 pp accuracy) | plan:149-150; config:81; p6_stage2_stats.py:180-188; stage2_stats.py:156-161 | UNCLEAR | The code uses a ONE-sided 95% upper bound. The plan's "upper 95% bound" could mean the 97.5% end of a two-sided interval. State it. |
| 1.8 | Family verdict: majority of severities fixed | plan:162; stage2_stats.py:147-153 | PASS | strict majority, so 2-rung families need both rungs; state this in the plan |
| 1.9 | Verdict counts: post hoc 5 on resnet18_pt and 3 on each other unit; retraining 3 of 5 unseen | plan:165-168; config:96-97; p6_stage2_stats.py:202-220 | PASS (code) / FAIL (design) | See 6.1 (N2 is not unseen for M5) and 6.4 (M6 skips the R0 rule). |
| 1.10 | "Which kind: decided by the head-to-head" | plan:169; p6_stage2_stats.py:221-224 | FAIL | No registered decision rule. The code only counts better and worse rungs. |
| 1.11 | Head-to-head pick: lower mean worst-class Brier, resnet18_pt, dev shifted rungs, ties go to M4 | plan:126-131; tests_v1.yaml:6-13; p6_stage2_stats.py:101-114,143-146,263-267 | PASS (logic) / UNCLEAR (binding) | `--pick` checks only "clean, stage dev". It does not check that the file is the one committed at `prereg-v2` (same path and SHA). A later dev re-run could change the pick. |
| 1.12 | H-M5c: 2 rungs, Holm 0.05, fix bound at 0.05/2, both rungs "fixes" | plan:133-136,171-174; tests_v1.yaml:15-23; p6_stage2_stats.py:147-155,225-227 | PASS | the seed rule applies (via `label_row`) |
| 1.13 | M1 "fixes": selective risk at the R0 80% threshold < overall error - 0.05 | plan:159-161; p6_stage2_stats.py:92-98 | FAIL (design) | A point estimate with no bound and no minimum coverage. `ans.any()` means one answered correct image is enough. On rungs where M1 abstains on almost everything, "fixes" is close to free. |
| 1.14 | M1/M6 AUGRC against softmax max-probability | plan:114-117; p6_stage2_stats.py:77-82; uncertainty.py:135-147 | FAIL | Ties are broken by input order (stable sort), and the input is class-blocked (sealed order axion, cdm, no_sub; the Resampler concatenates by class). See 6.2. |
| 1.15 | Control family: C1 vs R0, C2 vs F7_euclid_vis, 3 units, Holm 0.05 | plan:147; config:95; p6_stage2_stats.py:190-201 | PASS (test) / FAIL (reading) | The plan says the mechanism "is read from the control family" (plan:174) but registers no reading rule. The pairing of C2 with F7 lens by lens is assumed, not checked (only labels are compared). |
| 1.16 | M0 "registered REPLICATION" of C022 | plan:26-27 | FAIL | No operational rule ("most rungs" = how many? which test?) and no code computes it. |
| 1.17 | M1 settings (tied cov, background, ridge, min over classes, mean of ranks, 80%) | plan:31-41; stage2.py:108-155; methods:206-229 | PASS / UNCLEAR | The code uses SQUARED Mahalanobis distances. The plan says "distance", and the relative score's ranking differs between the two. The plain-Mahalanobis descriptive comparator (plan:40) is not computed. |
| 1.18 | M2 (last-layer GGN, 41-point grid, probit, per member then pool) | plan:42-47; config:61-62; stage2.py:167-226; methods:199,215-216,243 | PASS / FAIL (wording) | Plan:46-47 says the library and version are "pinned in the stage-2 config". The config names no implementation. It should name the in-repo `lenser.stage2.LastLayerLaplace`. |
| 1.19 | M4 uses "the stage-1 fix-1 temperatures" | plan:48-49; methods:217 | UNCLEAR | The code re-fits T on re-rendered validation features; it does not load the stage-1 values. Change the wording or check equality. |
| 1.20 | M3 dev run (descriptive) before the tag | plan:50-57,221-222; config:63-64 | FAIL | No script runs M3: `fit_guarded_temperature` is used only in `stage2.py`. §9 promises its dev results before the tag. |
| 1.21 | Secondary and descriptive metrics | plan:111-119 | FAIL | Not implemented: 15-bin equal-mass ECE with the collapsed-member share, NLL with the stage-1 floor, the lensing-blind floor Brier (v2 has no information run: p6_ladder_v2.yaml:17-23), selective risk at matched coverage, APS conformal sets. Implement them or drop them before the tag; otherwise they become post hoc forks. |
| 1.22 | M6: Gaussians on M5's training split; "R0-validation" reference and threshold | plan:75,115-116,159; methods:186-192,224-229 | FAIL (ambiguity) | The code takes M6's reference ranks and 80% threshold from M5's randomised validation split, not R0 validation. The plan text implies R0. |
| 1.23 | K2 reading (lower > 0.65, upper < 0.55, seed-and-image bootstrap) | plan:82-85; config:82; p6_stage2_checks.py:39-65 | PASS | Only 3 seeds, so the seed resampling has 10 multisets (the critique the plan used against a 5-seed bootstrap). Note it. |
| 1.24 | GPU cut rule: K1 shrinks first, THEN K2 to 1 seed (K2 then "inconclusive") | plan:192-194; config:98; p6_freeze_v2.py:59,88-90; p6_stage2_checks.py:93-102 | FAIL | `--cut` applies both cuts at once. `p6_stage2_checks.py` exits under any cut (expects 5 K1 models and 3 K2 models) and does not implement "1 seed means inconclusive". |
| 2.1 | Stage-2 API refuses before `prereg-v2` and `models-frozen-v2` (strictly later, ancestors of HEAD, manifests re-hashed, SEAL at `prereg-v2`) | seal.py:302-343; tests/test_seal.py:299-330 | PASS | |
| 2.2 | The stage-1 API cannot open v2 sets | seal.py:130-143,190-200 | PASS (by construction) | v2 SEAL.json files are absent at `prereg-v1`. There is no test for it. |
| 2.3 | Confirm/M5/fix-3 paths need the stage-2 gate | methods:172-192,298-301; stats:258-262; checks:81 | PASS | |
| 2.4 | "No fix-3/fix-4 model is shown any sealed set before `prereg-v2`" (plan §8.9, D-146) | seal.py:221-260; scripts/p6_predict_fixes.py:51-57 | FAIL (not enforced) | `open_sealed_set_for_fixes` opens v1 sets today: `fixes-frozen-v1` exists and there is no `prereg-v2` check. The promise is procedural only. |
| 2.5 | Freeze: clean, complete, descends from `prereg-v2`, weight hashes | p6_freeze_v2.py:46-73,113-118 | PASS | |
| 2.6 | Freeze: "from its registered config" | p6_freeze_v2.py:51-53 | FAIL | It compares against the config in the WORKING TREE at freeze time, not the copy at `prereg-v2`. A config edited after the tag and trained from a descendant commit would pass. |
| 2.7 | GPU launchers refuse without `prereg-v2` | kaggle/jobs/p6_*_v1_s1/launch.py:47-51; tests/test_stage2_jobs.py:77 | PASS | The docstring still says "descends from prereg-v1" only; cosmetic. |
| 2.8 | Training data equal the pre-tag records | p6_m5_v1.yaml:22-23; baselines.py:158-206 | PASS | Records are read from the working tree, not from the tag. Acceptable because they are committed, but a check at the tag would be stronger. |
| 2.9 | K2 test set protection (hard rule 3: test sets sealed) | p6_k2_v1.yaml:2-4; p6_stage2_checks.py:84-88; data/cache/p6_stage2/k2_test.npz | FAIL (minor) | k2_test is not sealed (no SEAL.json). It is protected only by the record hash and `require_stage2` in one script. It sits in the same folder and render job that are to be uploaded for K2 training. |
| 3.1 | Leakage covers M5 train/val, val_shift, K1 x 5 train/val, K2 train/val/test, v2 ladder, stage-1 final/fix/v1 ladder | p6_stage2_leakage.py:28-31,53-89 | PASS | |
| 3.2 | Leakage covers the "design sets" (plan:104-105, §6 step 1) | p6_stage2_leakage.py:28-31; results/p6/stage2_design_v1.json (no hashes) | FAIL | Design split 5 has no hash record and is not in the check. |
| 3.3 | Content hash and galaxy id | p6_stage2_leakage.py:89,91-104 | PASS | v2 test galaxies vs all training/validation and v1 test; v1 test vs training (K1 included) |
| 3.4 | Lens/seed id disjointness (rule 4 "by ID") | tests/test_stage2_config.py:27-41 | PASS (elsewhere) | The leakage script does no lens-id check. Seed disjointness comes from the split registry test. Say so in the leakage results file. |
| 3.5 | Leakage results, power, dev results committed | results/p6/ (absent: stage2_leakage_v1, power_v2, stage2_dev_v1, stage2_stats_dev_v1) | PENDING | Preconditions of §6 step 1. F5_pyhalo_0.1 is not yet sealed (24 of 25). |
| 4.1 | Plan numbers come from committed results | config:21 = stage2_design_v1.json (tested); ladder:51 = design (tested) | PASS | |
| 4.2 | §7 GPU projections (6.5 / 6 / 3.6 / 22 h) | plan:191-192; results/p6/gpu_estimate_v1.json (stage-1 fixes only) | FAIL (minor) | The stage-2 numbers are hand-typed; no script produced them (rules 1 and 9). Only "fix 3 about 6.3" matches a file (6.28). |
| 4.3 | Provenance on every stage-2 result | methods:294-308; stats:280-291; leakage:122-125; power:69-72; checks:133-142 | PASS | Leakage and power have no code-fingerprint re-check (minor). |
| 4.4 | Power covers every confirmatory family | p6_power_v2.py:30-47 | UNCLEAR | Dev has only M1, M2 and M4, with m = 60 rather than the confirm 66. Nothing for M5, M6, H2H or H-M5c. State this in the plan. |
| 5.1 | §8 completeness | plan:198-217; D-127..D-147 | FAIL | Missing: (a) the 0.60 "fixes" bar (D-133 item 2, chosen from F5/F6 dev behaviour); (b) the R0 margins (after fix 1's R0 backfire, D-128); (c) the relative rather than plain Mahalanobis score (D-134 cites D-130); (d) M2 and M5 themselves and M5's covered/unseen split (D-127); (e) the head-to-head pick (a dev result by design; §4 says so, §8 should list it); (f) the N2 severities and M1's 0.05 / 80% criterion (origin not stated); (g) D-135's change of C1 and of the source of a_hi. |
| 6.1 | N2 is "a combination present in no fit or training set" and is counted UNSEEN for M5 | plan:96,74; config:92; p6_m5_v1.yaml:18-19; p6_fix3_aug_v1.yaml:20-22 | FAIL | psf 0.3 lies in [0.06, 0.8] and rms 0.03 in [0.005, 0.16], drawn independently per image. So N2 is inside M5's training distribution, and inside fix 3's ([0.087, 0.6] x [0.01, 0.08]). Counting it as unseen inflates "Yes, by retraining". |
| 6.2 | M1 rank-score ties | stage2.py:136-142; uncertainty.py:144; features_v1.json shift_auroc = 1.0 on F1_psf_0.6, F2 x2-x8, F7, R4a, R4b (all resnet18_pt seeds) | FAIL | Where every rung score exceeds every R0-validation score, every member's rank is 1.0, so the ensemble score is a constant. M1's AUGRC is then set by class-block order, not by the method. This affects about 10 of 22 rungs per ResNet unit in the M1 and M6 families, and the member-level seed rule too. A tie rule is needed (expected AUGRC under random tie order, or ordering by a non-saturating score, e.g. the mean of member z-scores). The softmax comparator can tie at 1.0 as well (float32). |
| 6.3 | Plan file name | config:4 (`plan: docs/preregistration_v2_draft.md`, "never edit"); tests_v1.yaml:1 and freeze:2 (`docs/preregistration_v2.md`); HANDOFF step 2 ("rename it") | FAIL | Renaming breaks the pointer in the never-edit config, and keeping the name contradicts the other two. Pick one before the tag. The status line still says "DRAFT v0.2, 2026-11-24" (plan:1-3). |
| 6.4 | M6 has no R0 rule, yet uses M5's probabilities | p6_stage2_stats.py:215-219 | FAIL (design) | M6 can return "Yes, by retraining" while M5 fails R0. M6 should inherit M5's R0 result. |
| 6.5 | Pairing across methods files | stats:137-138,152-153 | UNCLEAR | Only label sequences are compared, and they are class-blocked, so equal labels do not prove the same lenses. Compare the `lens` arrays (the fix3 file stores none). Stats does not check that the confirm methods file's ladder is `configs/p6_ladder_v2.yaml`; `--stage confirm` would also open v1 sets. |
| 6.6 | Memory and reproducibility of the bootstrap | p6_stage2_stats.py:74,85-89,182 | nice-to-have | `_draws` builds 20,000 index arrays (about 1.2 GB per test at n = 7,500). That is risky on the MacBook Air; use a generator. |

## Required before the `prereg-v2` tag (blocking)

1. **N2 / M5 unseen set (6.1):** move N2 to "covered" for M5, or count M5's N family as N1 only, or redefine N2 outside the M5 and fix-3 ranges. Correct the sentence at plan:96.
2. **AUGRC ties (6.2, 1.14):** register and implement a tie rule for M1, M6 and the softmax comparator, or a non-saturating ensemble score. Add a test with a saturated rung.
3. **M1/M6 "fixes" criterion (1.13):** add a minimum realised coverage and/or a one-sided bound on the selective-risk gap.
4. **Missing decision rules (1.10, 1.15, 1.16):** "which kind" from the head-to-head, the control-family reading, and the M0 replication rule. Each needs a stated rule and code, or a "descriptive" label.
5. **Promised but not implemented (1.20, 1.21, 1.17 comparator):** implement M3's dev run and the secondary metrics, or delete them from the plan.
6. **M6 definition (1.22, 6.4):** state which validation split sets M6's reference and threshold, and make M6 inherit M5's R0 rule (or justify why not).
7. **Freeze config check (2.6):** compare `prov["config"]` with `git show prereg-v2:<config>`. Do the same for `--pick` (1.11): the file must exist at `prereg-v2` with the same SHA-256.
8. **Plan file name and status (6.3):** settle one path consistent with `configs/p6_stage2_v1.yaml:4`. Final version and date.
9. **§8 completeness (5.1):** add items (a) to (g).
10. **Leakage of the design split (3.2):** hash-record design split 5 and include it, or remove "design sets" from plan:104-105 and §6.
11. **Preconditions (3.5):** seal F5_pyhalo_0.1, then commit the leakage, dev methods, dev statistics (with the pick) and power files, all clean.

## Should fix (cheap; not strictly blocking)

- Enforce §8.9 in code: `open_sealed_set_for_fixes` should require `prereg-v2` (2.4); record the change as a decision.
- Plan wording: 66 tests and 2.5e-4 (1.4); one-sided 95% for R0 (1.7); squared Mahalanobis (1.17); the Laplace implementation name (1.18); the M4 temperatures (1.19); within-class galaxy clusters (1.2); 2-rung families need both rungs (1.8).
- Cut rule: apply the K1 and K2 cuts separately, and make `p6_stage2_checks.py` handle them, including "1 seed means inconclusive" (1.24).
- Seal k2_test, or keep it out of the Kaggle upload (2.9).
- Stats: assert 5 vs 5 members; fail when cluster ids are missing on cluster rungs; compare `lens` arrays; check the confirm ladder path (1.6, 1.2, 6.5).
- Produce the stage-2 GPU estimate with a script and get Srijeet's approval (4.2). State the power coverage, m = 60 vs 66 (4.4).
- Add a test that the stage-1 `open_sealed_set` refuses a v2 set (2.2). Use a generator for the bootstrap draws (6.6).
