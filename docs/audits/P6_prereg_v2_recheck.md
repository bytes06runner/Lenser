# P6 stage-2 pre-registration re-check (before `prereg-v2`)

Reviewer: independent reviewer agent, 2026-11-29. I was given the repo, the phase goal and a checklist, and nothing
else. HEAD is `5187dfb`. The only other change in the working tree is the untracked `AGENTS.md`, which I did not touch.

Scope:
- the 11 blocking items and the should-fix list of `docs/audits/P6_prereg_v2_review.md`, checked against
  `docs/preregistration_v2.md` (the plan), `configs/p6_stage2_v1.yaml`, `configs/p6_stage2_tests_v1.yaml`, the
  stage-2 scripts, `src/lenser/{stage2,stage2_stats,seal}.py`, the stage-2 Kaggle launchers and D-148 to D-150;
- the §6 step-1 preconditions.

What I ran (nothing heavy):
- `pytest tests/test_p6_*.py tests/test_stage2*.py tests/test_seal.py`: 146 passed;
- `lenser.seal.verify_seal` on the 25 `data/sealed/p6_ladder_v2__*` folders: 25 verified;
- SHA-256 of the 15 development member files;
- an independent recomputation of the head-to-head pick, a few M2 and M4 estimates, and M0's replication counts,
  from the development npz files with my own numpy code (no repo code).

No image was rendered, no model was loaded, and no method was evaluated on any sealed set. The only file I wrote is
this report.

## Table

| item | evidence (file:line) | result | note |
|---|---|---|---|
| B1 N2 is not unseen for M5 (6.1) | plan:76-78, 102-104; tests_v1.yaml:28-31; p6_stage2_stats.py:245, 295, 362-368; m5 config p6_m5_v1.yaml:18-19 | PASS | For M5 and M6, N is now N1 only; N2 is in neither M5's unseen nor its covered families and is reported per rung. Post-hoc methods keep N = {N1, N2}. The plan sentence is corrected. |
| B2 AUGRC ties (6.2, 1.14) | plan:129-133; stage2_stats.py:117-143; p6_stage2_stats.py:106-110; p6_stage2_methods.py:89; tests_v1.yaml:33; tests/test_p6_stage2_review.py:23 | PASS | The block-mean replacement is the exact expectation, because AUGRC is linear in the ordered error indicators. It is used for M1, M6, the softmax comparator, the member-level seed rule and the descriptive values. The saturation premise holds: shift_auroc is 1.0 or above 0.99999 on F1_psf_0.6, F2 x2-x8, F7 x2, R4a and R4b for all five resnet18_pt seeds (`results/p6/features_v1.json`). |
| B3 M1/M6 "fixes" criterion (1.13) | plan:179-182; tests_v1.yaml:35-39; p6_stage2_stats.py:122-145, 281-285; test_p6_stage2_review.py:37 | PASS | It needs coverage >= 0.10 and a one-sided bound on (selective risk minus error rate) below -0.05, at alpha/m. Resamples with nothing answered are dropped, so the bound is conditional, but with coverage >= 0.10 on 7,500 images an empty resample cannot happen. |
| B4a "Which kind" rule (1.10) | plan:190-192; tests_v1.yaml:45-48; p6_stage2_stats.py:198-212, 370-377; test_p6_stage2_review.py:108 | PASS | |
| B4b Control-family reading (1.15) | plan:198-201; tests_v1.yaml:50-54; p6_stage2_stats.py:332-349 | PASS | The C1/R0 and C2/F7 rows are paired by position only (see N7). That does not bias the test: with independent rows the paired bootstrap still estimates the variance of the difference. |
| B4c M0 replication of C022 (1.16) | plan:28-32; tests_v1.yaml:56-63; p6_stage2_stats.py:324-331; test_p6_stage2_review.py:119 | PASS | I recomputed the dev counts independently: resnet18_pt 19/20 and vit_tiny 18/20, equal to the file. |
| B5 Promised but not implemented (1.20, 1.21, 1.17 comparator) | plan:45-47, 57-60, 125-137; p6_stage2_stats.py:148-170, 311-323; tests_v1.yaml:65 | PASS (plan, code) / see N3 | M3, the plain-Mahalanobis comparator, the floor, matched-coverage risk, entropy/MI and APS are dropped. The kept secondary metrics are coded, including equal-mass ECE (`uncertainty.ece`, binning="equal_mass"). The never-edit config still carries `m3` (config:63-64) and `metrics.conformal` (config:74) with no code (N3). |
| B6 M6 definition and R0 inheritance (1.22, 6.4) | plan:79-81, 182; tests_v1.yaml:41-43; p6_stage2_methods.py:186-192, 224-229; p6_stage2_stats.py:282, 308-310, 367 | PASS | The reference and threshold come from M5's randomised validation split, and the Gaussians from M5's training split. The `ret` verdict reads M5's R0 result for both M5 and M6. |
| B7 Freeze config at the tag; `--pick` at the tag (2.6, 1.11) | p6_freeze_v2.py:41-50, 64-66; p6_stage2_stats.py:44-58, 415-421; tests: test_p6_stage2_h2h.py:176, test_p6_stage2_review.py:130 | PASS | Both use `git show refs/tags/prereg-v2:<path>` and compare full content (dict equality, or the bytes' SHA-256). Fix 3's results provenance config equals its YAML exactly, so the dict comparison works as intended. |
| B8 Plan file name and status (6.3) | plan:1-3; docs/preregistration_v2_draft.md (pointer); config:4 | PASS | The config pointer now leads to a moved-to note. Docstrings in seal.py:277, stage2_stats.py:1, p6_stage2_stats.py:2, p6_stage2_checks.py:2 and the job configs still cite the draft (cosmetic). |
| B9 §8 completeness (5.1 a-g) | plan:254-269 | PASS | Items 10-16 match (a)-(g); item 17 lists the D-148 rules. |
| B10 Design split 5 leakage (3.2) | plan:115-116 | PASS | The plan no longer promises a hash check, and gives the reason (no stored images, nothing trained or tested, seed-disjoint by the registry). |
| B11 Preconditions (3.5) | see the P rows below | PASS | Everything is committed and clean. One plan sentence about the dev statistics is wrong (N1). |
| S1 §8.9 enforced in code (2.4) | p6_predict_fixes.py:49-52; seal.py:256-260 | PASS (partial) | The only caller (`p6_predict_fixes.py`) refuses before `prereg-v2` exists. `open_sealed_set_for_fixes` itself is unchanged, and the script checks only that the tag exists, not that it is an ancestor of HEAD. Acceptable: no other caller exists today. |
| S2 Wording: 66 / 2.5e-4, one-sided R0, squared distances, Laplace name, M4 re-fit, within-class clusters, 2-rung families | plan:162-167, 168-170, 41, 52-53, 54-56, 156, 183-184 | PASS | The p arithmetic holds: 2/20,001 ≈ 1.0e-4 < 0.0167/66 ≈ 2.5e-4. |
| S3 Staged cut rule (1.24) | plan:226-231; p6_freeze_v2.py:72, 103-117, 126-137; p6_stage2_checks.py:68-85, 113-119; test_p6_stage2_review.py:155 | PASS | `k1` drops K1 families only; `k1+k2` also takes K2 to seed 0; checks reads the level from the manifest at `models-frozen-v2`; at 1 seed K2 is "inconclusive". |
| S4 k2_test protection (2.9) | plan:117-119; p6_stage2_checks.py:104-108; configs/p6_k2_v1.yaml:9-11 | PASS (stated) | It is not sealed, but its hashes are committed (`results/p6/stage2_data_k2_v1.json`, leakage group stage2_k2_test = 7,500). "Never uploaded" is procedural only: `k2_test.npz` sits in `data/cache/p6_stage2/` next to `k2_train.npz`, and nothing in code or HANDOFF lists the upload file set (nice-to-have). |
| S5 Stats guards: 5 vs 5, missing galaxy ids, lens ids, confirm ladder (1.6, 1.2, 6.5) | p6_stage2_stats.py:93-95, 234-240, 189-195, 402-403 | PASS (partial) | Only the stage-1 methods file's ladder is checked. The M5 and fix-3 files are not, and lens ids are positional, so they cannot catch it (N2). |
| S6 GPU projection from a script; power coverage stated (4.2, 4.4) | scripts/p6_gpu_estimate_v2.py; results/p6/gpu_estimate_v2.json; plan:223-225, 280-282 | PASS / UNCLEAR (approval) | The projection is 16.7 T4-hours in total, of which M5 is 6.3. Rule 9 asks for Srijeet's approval of this estimate before any full run. I found no recorded approval of the stage-2 estimate: HANDOFF:4 records only the general GPU approval of 23 Nov. This is needed before §6 step 3, not before the tag. |
| S7 Stage-1 gate refuses a v2 set; generator draws (2.2, 6.6) | test_p6_stage2_review.py:145; p6_stage2_stats.py:113-119 | PASS | |
| P1 25 v2 SEAL.json committed | `git ls-files` (25); no change since 6024ac7; `verify_seal` 25/25 today; results/p6/ladder_v2/*.json all `git_dirty: false` | PASS | Render commits: 0897d0f; 5595dfe for F4 x2 and R4a; 1586efd for R4b. |
| P2 results/p6/stage2_leakage_v1.json | `ladder_sets_verified`: p4_ladder_v1 21, p6_ladder_v2 25; 22 groups disjoint; clean, entry SHA = HEAD's script | PASS | Group sizes are consistent: v2 has 172,500 = 25 x 7,500 - 15,000, because the F5 rungs re-render R0's no_sub and axion images by design. Note: leakage provenance records commit 6024ac7, but the file was committed in 10b7c63, so 6024ac7 is the code state that produced it (clean). |
| P3 results/p6/stage2_dev_v1.json | stage dev, ladder configs/p4_ladder_v1.yaml, clean at 41c9ef7; 15 member npz files: SHA-256 all match | PASS | No code that the dev run uses changed between 41c9ef7 and HEAD; only `p6_stage2_stats.py` changed. |
| P4 results/p6/stage2_stats_dev_v1.json | stage dev, `bootstrap_resamples` 20000 (results and provenance config), `head_to_head_pick` present; clean at 4311118; entry SHA = HEAD's | PASS | |
| P4b Head-to-head pick recomputed | dev npz files, resnet18_pt, pooled 5 members, 20 shifted rungs | PASS | My recomputation: M2 1.857171387, M4 1.857611446, so the pick is M2. The file has M2 1.8571713871514106, M4 1.8576114482586246, pick M2 (equal to about 1e-10). The margin is 4.4e-4 (N5). |
| P5 results/p6/power_v2.json | clean at 4311118; family size 60 for M1, M2 and M4 | PASS | As plan §9 states, it does not cover M5, M6, the head-to-head or H-M5c. |
| P6 results/p6/gpu_estimate_v2.json | clean at 283fc1f; entry SHA = HEAD's | PASS | Approval: see S6. |
| P7 Stage-2 data records | stage2_data_{mac_hashes,val_shift,k2,k1_real}_v1.json, stage2_design_v1.json: all tracked and clean | PASS | Every set appears in the leakage groups. |
| R1 No hand-typed result numbers in the plan | plan (every numeral is a setting or a derived threshold) | PASS (minor) | The one development result quoted by hand is "shift AUROC 1.0" (plan:267), and it is true in `features_v1.json`. A_hi and C2's rms appear only in configs (tested against the design file). |
| R2 Order-of-events guards | seal.py:302-343; p6_stage2_methods.py:172-192, 182-183, 298-300; launchers p6_{m5,k1,k2}_v1_s1/launch.py:47-51; p6_freeze_v2.py:67-71, 133-134; p6_stage2_checks.py:101 | PASS | `prereg-v2` sits strictly after `models-frozen-v1`, and `models-frozen-v2` strictly after `prereg-v2`; both are ancestors of HEAD, and the manifest is read at the tag. Dev runs use the stage-1 gate, which cannot open v2 (tested). Launchers require pinned descent from `prereg-v2`. Neither tag exists yet. |
| N1 Plan §9 says dev statistics use B = 2,000 | plan:278 vs stage2_stats_dev_v1.json (20000) and D-150 | FAIL (wording) | The plan that will be tagged describes a precondition file wrongly. Change it to "B = 20,000 (the registered value; D-150)". |
| N2 Confirm-ladder guard covers only one of three methods files | plan:216-217 ("refuse a methods file not on configs/p6_ladder_v2.yaml"); p6_stage2_stats.py:402-403, 422-430; evaluate.py:156 (lens = class x 1e9 + index); seal.py:327-330 | FAIL (plan vs code) | `open_sealed_set_stage2` also opens v1 sets, because their SEAL.json is in the `prereg-v2` commit. So `p6_stage2_methods.py --stage confirm --models m5 --ladder configs/p4_ladder_v1.yaml` runs. The stats then check the ladder of the stage-1 file only. Labels and positional lens ids are identical across ladders, so `_same_images` cannot catch a mismatch. Fix: check `d5` and `d3` `results.ladder == CONFIRM_LADDER` at confirm (2 lines plus a test), or make the methods script refuse a non-v2 ladder at `--stage confirm`. |
| N3 Never-edit config keeps keys the plan dropped | config:1-2 ("every value here is the one the plan states"), 63-64 (`m3`), 74 (`metrics.conformal`), 92 (`m5_unseen` with N = N1+N2) | UNCLEAR | The code ignores `m3` and `conformal`, and the tests config overrides N. But no text says which file wins or that these keys are void, so a later "descriptive" APS or M3 run could cite the config as registered. One sentence in plan §1 or the tests config would close it. |
| N4 "Helps" has no minimum effect size | plan:176-177; stage2_stats.py:154-160; stage2_stats_dev_v1.json `families` | UNCLEAR (design) | On dev, M2 is labelled "helps" on 56 of 60 rungs and M4 on 58 of 60. That includes changes of the order of 1e-5 on rungs whose worst-class Brier is near the 2.0 ceiling, e.g. M2 resnet18_pt F1_psf_0.6: estimate -3.9e-05, p = 1.0e-4. Deterministic post-hoc changes move every image the same way, so p reaches its floor. The abstract's "helps but does not fix" would then be nearly automatic for M2 and M4. Either register a minimum practical effect (it would be informed by dev, so list it in §8), or register that every "helps" is reported with its effect size and interval. |
| N5 Head-to-head pick margin | stage2_stats_dev_v1.json `head_to_head_pick` | note | The two means differ by 4.4e-4. Most of that comes from rungs at or near the ceiling, where M4 sits at 2.0 and M2 slightly below. The pick is registered and reproducible, but it carries almost no information on which post-hoc method is better; say so when reporting the head-to-head. |
| N6 K2 bootstrap with 3 seeds | p6_stage2_checks.py:51-54 | note | 10 seed multisets, the same critique the plan uses against a 5-seed bootstrap (1.23, not addressed). Worth one sentence. |
| N7 Cross-rung pairing (controls) is positional | evaluate.py:147-156; p6_stage2_stats.py:337-338 | note | Lens ids are (class, index), so "lens ids checked equal" (plan:157) proves equal ordering, not the same physical lens. For the method-vs-method tests this is trivially true (same rung, same images). |
| N8 Handoff and hygiene | docs/HANDOFF.md:2 (updated 2026-11-28 15:41, "last stage-2 renders running"); untracked AGENTS.md | note | HANDOFF is stale against HEAD. Settle AGENTS.md (untracked) before the tag so the tag commit's tree is deliberate, and check it with `tests/test_repo_hygiene.py` if it is ever committed. |

## Blocking before the tag

1. **N1:** correct plan §9 (plan:278). The dev statistics were run at B = 20,000, not 2,000 (D-150). The tagged plan
   must describe its own preconditions correctly.
2. **N2:** make the confirm-ladder guard match plan §6 step 4. Refuse an M5 or fix-3 methods file (or any
   `--stage confirm` methods run) whose ladder is not `configs/p6_ladder_v2.yaml`, and add a test. This is small, but
   the plan currently claims a refusal that the code applies to only one of the three input files.

## Nice to have

- **N3:** one sentence, in the plan or `configs/p6_stage2_tests_v1.yaml`, saying that `m3` and `metrics.conformal`
  in the never-edit config are void (dropped, D-148), and that `m5_family_rungs` overrides `families.m5_unseen`'s N.
- **N4:** decide before the tag whether "helps" needs a minimum practical effect. Or register that each "helps" is
  reported with its effect size and interval, and that the abstract does not use "helps" for changes below a stated
  size. If a threshold is added, list it in §8 as informed by the dev statistics.
- **N5:** a sentence in the reporting plan that the head-to-head pick margin was negligible on dev.
- **S6:** record Srijeet's approval of `results/p6/gpu_estimate_v2.json` (16.7 T4-hours) before §6 step 3 (rule 9).
- **S1:** move the `prereg-v2` check into `lenser.seal.open_sealed_set_for_fixes`, with the ancestor check, so no
  future caller can bypass it.
- **S4:** write down the exact file list of the Kaggle K2 dataset upload (k2_train and k2_val only).
- **N6:** note the 3-seed K2 multiset limit.
- **N8:** refresh HANDOFF; update the docstrings that still cite `docs/preregistration_v2_draft.md`; settle the
  untracked AGENTS.md.
- The leakage and power scripts still do not re-check the code fingerprint after their run (minor; both ran clean).
