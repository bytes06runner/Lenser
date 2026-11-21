# P4 preparation re-audit: decisions D-064 to D-079, sealed ladder, leakage checks, post-tag configs

- Date: 2026-11-21
- Reviewer: independent reviewer sub-agent (given only the repo path, the P4 goal and the checklist)
- Audited commit: `cad4e0d68fb366db24cf27d8d80a5d94326249ad` (`git rev-parse HEAD` at the start of the audit; tree
  clean). **HEAD moved during the audit** to `2902cf6` (two commits, D-080: render-reproduction probe), and the
  working tree then held uncommitted edits (`docs/decisions.md` with a D-081 entry, `src/lenser/baselines.py`,
  `kaggle/jobs/p3_job_common.py`, `tests/test_p3.py`) and untracked files (`kaggle/jobs/p4_final_v1*`,
  `results/p4/render_probe_kaggle_cpu_v1.json`). None of that is audited here; every check below was made against
  `cad4e0d` (clean clone or `git show cad4e0d:...`) or against files that commit does not touch.
- Interpreter: `.venv/bin/python`. Nothing committed, pushed, tagged or launched; scratch work only under
  `/tmp/p4reaudit/`. Network use: `scripts/verify_bib.py --online` only (arXiv / Crossref look-ups).

## 1. What I ran

| Check | Result |
|---|---|
| `make test` (working tree, start of audit) | 447 passed, 1 skipped (network test), 0 failed |
| Full suite on a clean clone of `cad4e0d` (`PYTHONPATH` set to the clone's `src`) | 447 passed, 1 skipped, 0 failed |
| `scripts/p4_family.py` re-run into scratch | identical to `results/p4/family_v1.json`: 16 tests, smallest Holm level 0.003125, 1/(B+1) = 9.999e-5 |
| `scripts/p3b_report.py --check` | page up to date |
| Every `SEAL.json` (21) vs `configs/p4_ladder_v1.yaml` and `results/p4/ladder/*.json` | all tracked; each added in exactly one commit and never modified; set names = `p4_ladder_v1__<rung>` for the 21 rungs of the config; 60 files each = the planned block files; seal file list equals the generation results file list; stamp `sealed_sha256` equals the current config's sealed settings for every rung; 2,500 images per class, all distinct; every generation results file clean, from `scripts/p4_ladder.py` tracked and clean |
| Rendering-code fingerprint across rungs | identical for all 21 rungs (Kaggle group at `400fb19`/`7982844`, Mac group at `9ad9297`) |
| Local independent leakage recomputation | 16 rungs have their block sidecars locally: each sidecar's SHA-256 equals its seal entry; 120,000 sealed image hashes vs 269,291 distinct training-side hashes (final train/val + all fix data): **0 shared**. The other 5 rungs (F5 x3, F6 x2) have no local sidecars; for F5 the no_sub and axion blocks are byte-identical to R0's (same array SHA-256 in the seals), so only F5 cdm (7,500) and F6 (15,000) rest solely on `disjoint_v2.json` |
| Same hash space for sealed and training images | re-rendered R0 test images (split 4) through the TRAINING code path (`lenser.data._make_block`): hashes equal the sealed sidecar hashes; re-rendered first images of final train/val, `aug_train`, `val_shift` (F1 0.2, F2 x8), `dann_target` and sealed `F7_euclid_vis` cdm[0] on the Mac: every hash equals the recorded one |
| Training-side hash files | per-set digests and counts recomputed from the hash lists (12 sets) match; the only overlaps between training-side sets are `train`/`aug_train` (22,440, all at the same index) and `val`/`aug_val` (2,269, same index); every other pair, including any train-side vs validation-side pair, is disjoint |
| COSMOS galaxies | every source galaxy of the four sealed real-galaxy rungs is in hash bucket 9 (test pool), 1,372 distinct galaxies, the same galaxy per image on all four rungs; a sample of 120 DANN-target renders uses buckets 0-7 only |
| Seed streams | registry: final train/val/dann_target/val_shift = split ids 0/1/2/3 of base seed 20261201, sealed = split 4, timing = 5; image seed = `SeedSequence(base_seed, (split_id, class, index))`, component streams append one key, line-of-sight streams two; the augmentation stream (component 7) belongs to the training split's own seeds. No training-side seed key can equal a sealed one |
| Provenance of every in-scope results file | all `git_dirty: false`; each config existed at the recorded commit and is unchanged since; stored config equals today's YAML; the hash files read by `disjoint_v1/v2` are byte-identical at the pinned commits and today |
| Information configs (`p4_info_sealed_v1_*`) | mutation test in scratch: changing subset size, M, a severity, a nuisance set, `refit_max_nfev` or the split id each makes `tests/test_info_sealed_configs.py` fail (7 of 7 caught) |
| Confirmatory statistics on synthetic data | calibrated model gap about 0; planted gap growth recovered (p = 5e-4 at B = 2,000); no change gives p = 1; McNemar direction correct; exact binomial tail equals scipy; Holm adjustment correct |
| `scripts/verify_bib.py paper/refs.bib --online` | did not finish inside the 9-minute cap of this audit (108 entries with a 3 s pause and retries; it reports only at the end), stopped, no verdict |

## 2. Claims and checks

| # | Claim / check | Evidence file | Result | Note |
|---|---|---|---|---|
| 1 | Test suite passes on a clean tree (HANDOFF: 447 passed, 1 skipped) | clean clone of `cad4e0d` | PASS | reproduced exactly |
| 2 | All 21 rungs sealed; every `SEAL.json` committed before the tag (D-064, D-066, D-071, D-072, D-074) | `data/sealed/*/SEAL.json`, `results/p4/ladder/*.json` | PASS | names, sizes and file lists match the ladder config; no seal edited after its first commit; no tag exists |
| 3 | Ladder config matches §3 (21 rungs, severities, 2,500 per class, R0 grid 150 x 150 at 0.05") | `configs/p4_ladder_v1.yaml`, R0 generation results | PASS | F1 0.2/0.45/0.6; F2 0.02/0.04/0.08 (R0 0.01); F3 = design v3 values; F5 0.025/0.05/0.1; F6 0.5/1 on F5-fiducial; R4a/R4b as stated |
| 4 | Classes a factor does not change are bit-identical to R0 (§3) | seals | PASS | F5 no_sub and axion arrays byte-identical to R0; every other rung changes all classes, as expected |
| 5 | Real-galaxy rungs use the test pool only and the same galaxies on all four rungs (D-064) | local sidecars | PASS | bucket 9 only; identical per image |
| 6 | Leakage check v1: all 21 seals verified, no sealed image equals a final train/val image (D-077) | `results/p4/disjoint_v1.json` | PASS | 157,500 sealed hashes = 21 x 3 x 2,500; clean, pinned `c613944`; recomputed locally for 16 rungs |
| 7 | Leakage check v2 covers every rung and every training-side set (D-079) | `results/p4/disjoint_v2.json` | PASS | 21 rungs; 12 training-side sets (train, val, aug_train, aug_val, dann_target, 7 val_shift); clean, pinned `43a7687`, which contains both hash files |
| 8 | Sealed and training hashes are in the same hash space (the check is not vacuous) | `lenser.ladder.render_block`, `lenser.data._make_block` | PASS | both hash the float32 noisy image before scaling, on the R0 grid; verified by re-rendering (section 1) |
| 9 | No sealed image can share a seed stream with training data (rule 4) | `configs/split_registry.yaml`, `lenser.sim.deeplense_like` | PASS | distinct split ids under one base seed; registry refuses shared seeds except test pairings |
| 10 | Galaxy-ID disjointness of the DANN target and the sealed sets | `configs/p4_fix_data_v1.yaml`, `scripts/p4_ladder.py` | PASS with note | holds by bucket construction (verified on samples); no ID-level check is recorded, and the `disjoint` docstring still says training data use Sersic sources only (defect L1) |
| 11 | `disjoint` now checks sealed vs EACH training-side set; train/val disjointness checked where data are built (D-079) | `scripts/p4_ladder.py:277-283`, `lenser.baselines.prepare_sim` | PASS with note | true for final training (`prepare_sim` asserts it); for the fix data no committed result records train-vs-validation disjointness, though the hash file shows it (defect L2) |
| 12 | Fix data hashed: counts, digests, all distinct; about a quarter of augmented training images equal plain ones (D-079) | `results/p4/fix_data_hashes_v1.json` | PASS | recomputed: 22,440 / 90,000 = 0.249 and 2,269 / 9,000 = 0.252 |
| 13 | Fix settings of D-078 equal the fix-data config and the draw code | `configs/p4_fix_data_v1.yaml`, `draw_conditions` | PASS | keep 1/2 else log-uniform [0.087, 0.6]" and [0.01, 0.08]; DANN target R4a-like, buckets 0-7, 11,000 per class; val_shift 3,000 per class at 7 conditions |
| 14 | Fix settings complete before the tag (phase goal) | D-078, `configs/` | UNCLEAR | the data are fixed in a config; the training settings of fixes 3 and 4 (DANN head, gradient-reversal schedule, batch composition, checkpoint rule) exist only as prose in D-078, with no config or test to hold the later P6 job to them (defect L3) |
| 15 | Information configs match the ladder and §4 (subsets, M = 128, nuisance sets) (D-074, D-065) | `configs/p4_info_sealed_v1_*.yaml`, test | PASS | every rung exactly once; all of R0/F3; all cdm of F5; 1,000 per class elsewhere; 250 per class and M = 128 on F6/R4b; mutation test catches errors |
| 16 | Final-model config equals §2 (D-076) | `configs/p4_final_models_v1.yaml`, P3 configs, `lenser.models` | PASS | recipes equal the P3 configs they copy, 50 epochs, 5 seeds, no test split, `expected_hashes`; `resnet18` is built without ImageNet weights whatever `pretrained` says; the time budget only stops between runs, never truncates one |
| 17 | GPU estimate about 22.75 T4 GPU-hours; each of four sessions under 7 hours (D-076) | `results/p4/gpu_estimate_v1.json` | PASS with note | 6.509 + 6.112 + 10.129 recomputed from the formula; vit_tiny 3 seeds about 6.1 h. "About 18 minutes of image generation per session" is not in any results file (defect L4) |
| 18 | Information cost about 83 Mac CPU-hours, about two thirds line of sight, about 21 h at 4 workers (D-074) | `results/p4/ladder_cost_v1.json` | FAIL (low) | not printed by a script (rule 1). Recomputed with the new subsets and line-of-sight cost doubled for M = 128: 82.7 CPU-h and 20.7 h, but then the line-of-sight share is 0.80, not two thirds (two thirds is the share before doubling) (defect L4) |
| 19 | Kaggle about 9 times slower per worker; F5_pyhalo_0.1 needs about 11 hours (D-071, D-074) | none | UNCLEAR (low) | operational estimates typed by hand, not in a results file (rule 1); no result depends on them |
| 20 | Full-strength F6 design run: both classes pass the D-058 rule at M = 64; M = 128 kept (D-070) | `results/p4/p4_design_los_v2_full.json` | PASS | recomputed: t* finite for all; signed change +0.0056 (axion), -0.0088 (cdm); medians ordered. Half strength cdm -0.023 (fails), as D-062 says |
| 21 | Prior-aware design run: vortex signal collapses with any lens spread, cdm falls much less (D-064) | `results/p4/p4_design_prior_v1.json`, page | PASS | medians R0 -> F3 small -> large: axion 36.6 -> 10.1 -> 8.8, cdm 35.2 -> 19.9 -> 16.9; page quantiles recomputed and equal |
| 22 | Family file has the tests of §5; 16 tests, Holm at 0.05, B = 10,000 | `configs/prereg_family_v1.yaml`, `results/p4/family_v1.json` | PASS | C2 (1) + P-1..P-5 x 3 model units; rungs, classes and measures as §5 |
| 23 | One-sided tests and Holm implemented as stated (§5, §6) | `src/lenser/confirmatory.py`, `src/lenser/evaluate.py`, `src/lenser/stats.py` | PASS | exact one-sided McNemar, intersection-union = max p, gap on PREDICTED class, percentile p = (1 + not shown + undefined)/(B + 1), lens-clustered stratified bootstrap for P-3, exact binomial for C2, Holm step-down over all 16 |
| 24 | Robust rule and undefined-statistic handling match §6 | `src/lenser/evaluate.py:195-246` | PASS | 0.8 share (4 of 5, 3 of 3); P-1 needs both parts per seed; C2 exempt; only `UndefinedStatistic` gives p = 1 |
| 25 | P-3 rows are fully specified before the tag | §5, `evaluate.py:176-191` | UNCLEAR (low) | information exists for all R0/F3 lenses but only the first 1,000 per class on F2, so lenses 1,000-2,499 enter with 4 rungs and the rest with 7; the code drops rows without values and counts them as "missing". The intended row set is implied, not written (defect L5) |
| 26 | Secondary analyses: "Holm within their own family" | §4, §5 | UNCLEAR (medium) | no secondary family is defined (which tests form each family); the calibration claim rule of §4 depends on it (defect M1, carried from the previous audit) |
| 27 | Nothing confirmatory computed before the tag (rule 2) | `results/`, `models/` | PASS | no sealed-set information results, no P4 model, no caller of `open_sealed_set`/`run_family` outside the package and tests |
| 28 | Information runs on sealed lenses happen only after the tag (D-074) | `scripts/p3_information.py` | PASS with note | true today, but enforced by convention only: the runner re-renders the sealed lenses from seeds and never touches the seal machinery, and has no tag guard (defect M2) |
| 29 | Sealed images are stored durably (previous audit, last item) | HANDOFF, D-066, D-075 | UNCLEAR (medium) | F6 (both) and F5_pyhalo_0.1 exist only in single Kaggle kernel outputs; pyHalo rungs are not guaranteed to re-render byte-identically, so a lost or overwritten output could not be rebuilt to match its seal; F5_pyhalo_0.025 is needed by P-4 (defect M3) |
| 30 | References added in the phase resolve (D-067: 108 entries) | `paper/refs.bib`, `results/p1/lit_search_v5.json` | UNCLEAR | the online check could not be completed within this audit's run-time cap; re-run `make verify-bib-online` once (about 10 minutes) and record the output. No P4 document cites a paper, so nothing pre-registered depends on it |
| 31 | Decisions do not silently change the pre-registration | D-064..D-079 vs `docs/preregistration.md` | PASS | D-065 (250 per class) and D-074 (configs) are written into §4; D-078 is referenced from §8; D-079 changes only the leakage check's logic, which §10 does not fix. §4 does not yet mention the full-strength result of D-070 (defect L6) |
| 32 | Wording vs code | `confirmatory.py:15`, D-078 | FAIL (low) | module docstring still defines the gap over the TRUE class (the code and §4 use the predicted class); D-078 says on F3-F6 the condition-aware temperature "equals a refitted scalar temperature", but it is exp(a) of the pooled 3-parameter fit, not a scalar refit on R0 data (defect L7) |
| 33 | F7 HST rung realism | `configs/p4_ladder_v1.yaml`, lenstronomy `HST.py` | PASS with note | PSF FWHM 0.08" is lenstronomy's drizzled-PSF preset; its own comment gives about 0.15" for the undrizzled PSF. Must be described as the preset, not as the HST F160W PSF (defect L8) |
| 34 | Abstention and ECE estimators as §4 | `src/lenser/uncertainty.py` | PASS with note | `ece` still defaults to equal-width bins (§4 says equal-mass); `summary` reports selective accuracy at the rung's own 80% coverage, not at the frozen R0-validation threshold (defect L9) |
| 35 | Handoff current | `docs/HANDOFF.md` at `cad4e0d` | PASS with note | content matches the repo; stamped 10:35 IST but committed 10:30 IST; "D-052 to D-077" should read D-079 |
| 36 | Commit identities, trailers, product names, secrets (rule 14) | `git log`, `git grep` | PASS | 185 commits by `bytes06runner <cybrobasics@gmail.com>` as author and committer; the only other is the github.com initial commit; no trailers; tracked files name only the file CLAUDE.md; no keys or tokens found |
| 37 | Srijeet's explanations of D-052 to D-079 | `docs/decisions.md` | UNCLEAR | every entry still reads _to fill_; required before the tag |
| 38 | The commit that will be tagged is the audited one | git | UNCLEAR | HEAD moved to `2902cf6` during the audit and uncommitted D-081 work plus an untracked results file are present; that delta is not audited |

## 3. Defects found

Severity: high = would make a confirmatory result invalid; medium = should be fixed before the tag because the tag
freezes it or a loss would block the plan; low = wording, documentation or traceability.

- **M1 (medium)** `docs/preregistration.md:70-73, 160-163`. Secondary results are "Holm within their own family" and
  a miscalibration is claimed only if it "passes the Holm step of its family", but no family is defined (no list,
  no config). Scenario: after P5, the analyst groups secondary tests into families of convenient size; the number
  of tests per family changes which calibration claims survive. Fix: define the secondary families (for example one
  per metric across rungs and architectures) in the text or a `prereg_secondary_v1.yaml` before the tag.
- **M2 (medium)** `scripts/p3_information.py` (no tag guard). The sealed-set information configs can be run at any
  time; the runner re-renders the sealed lenses from seeds, bypassing `open_sealed_set`. Scenario: a run of config
  a2 before the tag yields C2's test statistic on the sealed lenses before the plan is locked, contrary to D-074 and
  rule 2, with nothing in code to stop it. Fix: refuse configs registered as pairings of a sealed test split unless
  `prereg-v1` exists (as the D-081 training launchers do).
- **M3 (medium)** `docs/HANDOFF.md:28` (storage). F6_los_0.5, F6_los_1 and F5_pyhalo_0.1 exist only as single Kaggle
  kernel outputs (no local sidecars, no second copy); F5_pyhalo_0.025/0.05 have one kernel output that cannot be
  attached plus one dataset. Scenario: a new kernel version is pushed by mistake or the output expires; pyHalo images
  re-rendered on another environment differ in the last bits (cross-machine differences up to about 1e-7 were measured
  in P3b), so the set can no longer match its committed seal and P-4 (F5_pyhalo_0.025) cannot be evaluated. Fix:
  a second durable copy of every sealed set (for example a zipped private dataset per kernel output, or local
  disk), verified against the seals, recorded in a decision.
- **L1 (low)** `scripts/p4_ladder.py:261-262`. Docstring says the final training data use Sersic sources only, so no
  COSMOS galaxy can be shared; since D-078 the DANN target uses COSMOS galaxies (buckets 0-7). Disjointness still
  holds by construction, but rule 4 asks for an ID check. Fix: record the DANN target's galaxy IDs with its hashes
  and assert them disjoint from the sealed rungs' `source_galaxy` values; correct the docstring.
- **L2 (low)** `scripts/p4_ladder.py:277-283`, D-079. After the change, no committed result records that the fix
  data's training and validation sets are disjoint (for example `aug_train` vs `aug_val`, `dann_target` vs `val`).
  I verified it from the hash file, but the P6 jobs that will build these sets do not exist yet. Fix: a small check
  that prints the intended and unintended overlaps into a results file, or the same `assert_disjoint` in the P6 jobs.
- **L3 (low)** `docs/decisions.md:595-596` (D-078). Training settings of fixes 3 and 4 are prose only. Scenario: the
  P6 DANN job chooses the domain-head learning rate, the epoch definition when source and target sizes differ, or the
  head's optimiser, none of which is stated. Fix: a `configs/p6_fixes_v1.yaml` with every setting and a test that
  ties it to D-078, before the tag.
- **L4 (low)** `docs/decisions.md:548, 572, 585` (D-071, D-074, D-076). Hand-typed cost figures (about 9 times,
  about 11 hours, about 83 CPU-hours, two thirds, about 18 minutes) are not printed from a results file (rule 1); the
  83 CPU-hours and "two thirds" are mutually inconsistent (0.80 when the line-of-sight cost is doubled for M = 128).
  Fix: print the projection with a script, or add a correction note.
- **L5 (low)** `docs/preregistration.md:142-145` (P-3). State that the F2 rows exist only for the first 1,000 lenses
  per class, so P-3 pools R0 and F3 for all lenses and F2 for those; say how rows with a missing value (for example a
  failed refit) are handled, for P-3 and for C2 (`evaluate.py:153-158` drops non-finite values and reports the count).
- **L6 (low)** `docs/preregistration.md:104-106`. §4 explains M = 128 by the half-strength result only; add that the
  full-strength run converged at M = 64 and M = 128 was kept (D-070), as the previous audit's U1 asked.
- **L7 (low)** `src/lenser/confirmatory.py:15` (gap described over the true class) and `docs/decisions.md:597`
  ("equals a refitted scalar temperature"; it is exp(a) from the pooled fit). Wording only.
- **L8 (low)** `configs/p4_ladder_v1.yaml:44` (F7_hst_f160w). The 0.08" PSF is lenstronomy's drizzled preset, about
  half the undrizzled width; the paper and §3 should describe the rung as that preset.
- **L9 (low, carried)** `src/lenser/uncertainty.py:64` (`ece` defaults to equal-width) and `:235-249` (`summary`
  uses per-rung 80% coverage). The P5 code must pass `binning="equal_mass"` and use the frozen threshold.
- **L10 (low)** traceability of the leakage results: `disjoint_v1/v2.json` record the hash files by path only (their
  content was verifiable through the pinned commit) and do not record which attached copy of each set was used.
  Sealed per-image hashes are the generator's records of the pre-scaling image; they cannot be recomputed from the
  stored float16 arrays, so the content-hash check rests on the committed generator code (the seed registry is the
  real guarantee).

No high-severity defect was found.

## 4. Verdict

**Ready for the `prereg-v1` tag from the evidence side: yes after fixes.** The seals, the leakage checks (both
versions, recomputed independently for 16 of 21 rungs and confirmed to compare like with like), the registry, the
configs for post-tag runs, the family file and the confirmatory statistics are consistent with the pre-registration;
every results file is clean, from committed and unchanged configs, and nothing confirmatory has been computed. No
FAIL affects a confirmatory test. Before the tag:

1. Define the secondary families (M1) and close the small text gaps the tag would freeze (L3, L5, L6; L4 as a
   correction note).
2. Add a tag guard to the information runner for the sealed-set configs (M2).
3. Make and verify a second durable copy of the pyHalo sealed sets, at least F5_pyhalo_0.025 and both F6 rungs (M3).
4. Srijeet's explanations of D-052 to D-079 and his explicit yes (rows 37).
5. Commit or remove the work that appeared during this audit (D-080 at `2902cf6`, uncommitted D-081 edits, the
   untracked render-probe results file) and have that delta checked, so the tagged commit is a reviewed one (row 38).
