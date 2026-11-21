# P4 pre-tag focused re-check, 2026-11-21 (D-080 to D-084)

- Date: 2026-11-21
- Reviewer: independent reviewer sub-agent, focused re-check
- Audited commit: `cfd98e1e0b26d48a3394b54d6fe7b20effd40d8f` (`git rev-parse HEAD` at the end of the check). The check
  started at `522330c`. While it ran, HEAD moved by three commits: `58d6133` and `f1f7549` (handoff files and
  `scripts/p4_fetch_sealed_copies.sh`) and `cfd98e1` (`results/p4/sealed_copies_v1.json`, D-084 M3). All three are
  covered below.
- Scope: `git diff cad4e0d HEAD` (everything after the commit the two earlier reviews audited:
  `docs/audits/QA_2026-11-21_code.md`, `docs/audits/P4_prep_reaudit.md`).
- Working tree at the end: uncommitted edits by another session (`Makefile`, `configs/p1_screening.yaml`,
  `docs/generated/P1_evidence.md`, `paper/refs.bib`, `scripts/make_bib.py`, `scripts/p1_report.py`,
  `tests/test_p1_docs.py`, `tests/test_p1_scripts.py`) and the untracked `results/p1/lit_search_v6.json`. I did not
  audit them. They are not part of `cfd98e1`.
- Rules kept: I changed nothing except this file. No commit, push, tag, Kaggle job or contact with anyone. Scratch
  scripts are in `/tmp/recheck21/` (`break/attack.py`, `break/ties.py`, `break/assemble_exit.py`, `bt/` for the
  bundle test, `guard/`).

## Results

| # | Item | Result | Note |
|---|---|---|---|
| 1 | D-080: the probe indexes the recorded hashes correctly | PASS | `scripts/p4_render_probe.py:31-43` compares `recorded[c*N + i]` with `probed[c*n + i]`. Both `generate_sim_split` (`src/lenser/data.py:114-131`) and `scripts/p4_training_hashes.py:20-37` order images as whole class blocks (class 0 indices 0..N-1, then class 1, ...), and the image seed depends on (split, class, index) only, so image i of a 100-image render is image i of the 30,000-image split. The probe's source config (`p4_final_models_v1.yaml` sim block) has the same preset, overrides, base seed and split ids as the config that recorded the hashes (`p4_final_data_v1.yaml`). The script also refuses if split id or size disagree. The unit test covers the block indexing. |
| 2 | D-080: the conclusion "Kaggle reproduces the training images" | PASS with note | `results/p4/render_probe_kaggle_cpu_v1.json`: clean, pinned `86a1af7` (an ancestor of HEAD; the probe script, its config, `data.py` and `sim/` are unchanged since), Python 3.13.18, numpy 2.1.3, scipy 1.16.3, astropy 8.0.3, lenstronomy 1.14.3, `all_match: true`, 100/100 for each class of train and val (600 images). What this supports: Kaggle's default CPU image reproduces the first 100 images per class (0.6% of the 99,000). It does not test the GPU image the training sessions will use, and numpy and Python are not pinned there. D-080's "every session runs the tested environment" is too strong (defect L-A). The training job checks every digest before it trains (`baselines.check_recorded_hashes`), so a mismatch would cost about 15 minutes of a GPU session and nothing else. |
| 3 | D-081: a partial session cannot write a results file | PASS | `src/lenser/baselines.py:336-339`: if any chunk of the config is still missing, `run_job` returns before it writes `results.json`. The time-budget branch (`:328-330`) also returns `None`. The end-to-end test (`tests/test_p3.py`) shows no `results.json` after session 1, then a complete file after sessions 2 and 3. |
| 4 | D-081: restored chunks from another commit or config cannot be mixed in | PASS with note | `_restore` (`baselines.py:260-263`) copies a chunk only if its stamp equals the current stamp. The stamp holds the config SHA-256, git commit, worktree fingerprint and dataset version. The dataset version contains the digest of the re-rendered image hashes, which have already been checked against the recorded ones. A chunk with a different stamp in the output folder itself raises `StaleCheckpointError`. Not in the stamp: package versions (torch, timm) and device. Also, `results.json` takes its `device` and `provenance.packages` from the session that assembles it. Under D-081 that is the CPU job, so the file would record `cpu` and the CPU torch build even though no model was trained there (defect L-B). |
| 5 | D-081: the assembly session fails when it could not assemble | FAIL (low) | `kaggle/jobs/p3_job_common.py:30,36-39`: with `--only ""`, `only = []` and `set() <= done` is always true, so the exit status is 0 even when `run_job` returned `None` (for example when a restored chunk had another stamp and was skipped). Reproduced in `/tmp/recheck21/break/assemble_exit.py`: `--only ""` gave exit 0 and `--only resnet18__s0` gave exit 3. Kaggle would show the assembly kernel as COMPLETE with no results file (defect L-C). It cannot produce wrong science. It only hides the problem until someone looks for the file. |
| 6 | D-081: the launchers refuse to run without `prereg-v1`, and a bundle made with `git bundle create X main prereg-v1` carries the tag | PASS with note | All five launchers have the same guard (`git tag --list prereg-v1` in the clone, else exit). The test checks one commit and one set of pins across them. Throwaway repo in `/tmp/recheck21/bt` (git 2.54.0): cloning a bundle made with `main prereg-v1` gives `git tag --list prereg-v1` = `prereg-v1`, and the tag survives `git checkout <sha>`. An annotated tag is carried as well. A bundle made with `main` only gives an empty list, so the guard refuses. The clone checks out `main` even though the bundle has no HEAD ref. Note: the guard checks that the tag exists, not that `PINNED_COMMIT` descends from it (defect L-D). |
| 7 | D-081: each session fits 39,600 s by the committed estimate plus data generation | PASS | `results/p4/gpu_estimate_v1.json` (clean, `b66ead4`): resnet18 6.509 h for 5 seeds, resnet18_pt 6.112 h for 5, vit_tiny 10.129 h for 5 (2.026 h per seed). Data generation: the committed P3 Kaggle T4 run `results/kaggle/p3_baselines_sim/20261116-0235_18ba9ca/.../results.json` took `seconds_to_generate` 1,049.8 s for 114,000 images, about 912 s (0.25 h) for the 99,000 images here. Sessions: s1 about 6.8 h, s2 about 6.4 h, s3 (3 seeds) about 6.3 h, s4 (2 seeds) about 4.3 h. All are well under 11 h (39,600 s). Even the last chunk of each session ends below 11 h, so the budget check, which runs only before a chunk starts, cannot push a session into Kaggle's 12-hour stop. This also backs D-076's hand-typed "about 18 minutes" (re-audit L4). |
| 8 | D-082 Q1: `load_sealed_rung` needs the opened seal | PASS with note | Scratch fixture (`attack.py`): loading folder B with A's handle is refused, a dict without `seal`/`frozen_models` is refused, and a tampered image file is refused. The correct handle is accepted. A handle the caller builds by hand from the folder's own `SEAL.json` is also accepted. This guards against mistakes, not against deliberate misuse, which is fine for its purpose. |
| 9 | D-082 Q2: rows carry lens ids | PASS with note | A plain array is refused, and `Rows` with permuted ids is refused. A permuted probability array wrapped by `rows_from_rung` is accepted, because that function attaches the rung's ids by position. That is exactly the shuffled-data-loader case from the QA report. The information `Rows` get synthetic ids (`lens_ids(n)`), so for information values the check cannot fail. The real protection is the P5 script predicting on `rung["images"]` in the order they are stored (defect L-E). |
| 10 | D-082 Q3: `information_vectors` and the rule for reusing R0's values | PASS with note | Fixture: on an F5-like rung, cdm (different seal hash) stays NaN and axion (identical hash) takes R0's values. A seal without the class's image keys does not reuse. Duplicate (rung, class), wrong base seed or split id, and a config `n_per_class` above the rung's size are all refused. Two gaps: a `per_image` list longer than the run's declared `n_per_class` is written without a length check and spills into the next class's rows (`evaluate.py:216-218`); in the fixture it was then overwritten. A variant name that is not in `rungs` is ignored silently, and the rung shows as "missing" (defect L-F). Neither can happen with the committed configs, whose variant names and sizes `tests/test_info_sealed_configs.py` ties to the ladder. |
| 11 | D-082 Q4-Q9 | PASS | Q4: per-seed `run_test(..., 0)` uses point estimates, and `_bootstrap` returns the estimate when `n_boot=0`. Q5: `n_boot` below the registered number is refused without the flag (checked in the fixture). Q6: `confirmatory.py:173` raises. Q7: `metrics.py:20` refuses negative or non-finite probabilities. Q8: docstring corrected (`scripts/p4_ladder.py:258-262`). Q9: `test_prepare_sim_enforces_the_recorded_hashes` exists and passes. |
| 12 | D-083 P-6: statistically sound as a one-sided test of "information predicts correctness better than confidence" | PASS with note | `evaluate.py:291-303` reuses `auc_difference_test`. The AUC is Mann-Whitney with mid-ranks, so ties count one half (QA checked it against scikit-learn). Rows with non-finite S/N are dropped and counted, and confidence is always finite after validation. There is one row per lens, so the lens-cluster bootstrap is a stratified row bootstrap, which is correct here. p = (1 + resamples with estimate at or below 0, including undefined ones) / (B + 1), one-sided. The per-seed rule uses the point estimate. Two caveats for how results are read (defect L-G): (a) ties in confidence: float32 softmax saturates at exactly 1.0, and ties lower the AUC of confidence. In a simulation (`ties.py`, 33% of images at confidence 1.0) the bias was small (0.874 against 0.876) but it always favours P-6. (b) The statistic pools cdm and vortex images, so part of a positive difference can come from the classes differing in both S/N and accuracy. |
| 13 | Family count 19 and Holm levels | PASS with note | `results/p4/family_v2.json` (clean, `879d46d`, `scripts/p4_family.py`): 19 tests (C2 plus P-1 to P-6 times 3 model units). The stored config equals today's `configs/prereg_family_v1.yaml` (same SHA-256). The Holm levels recompute exactly as 0.05/(19-k). The smallest is 0.0026316, and 1/10,001 = 1.0e-4 is below it. Note: the config used by the committed `results/p4/family_v1.json` (16 tests) was edited in place. Its own header allows edits until the tag, but CLAUDE.md says a config a committed result used is never edited, and no decision says that `family_v1.json` is superseded (defect L-H). |
| 14 | §5 P-6 text describes what the code does | PASS | Rung F3_lens_large, true cdm and vortex images, `snr_prior`, maximum predicted probability of the ensemble, correctness = argmax equals the true class, non-finite rows dropped and counted, lens bootstrap stratified by true class, one-sided, kind `information_vs_confidence`. All of these match `configs/prereg_family_v1.yaml` and `evaluate.py`. Config `p4_info_sealed_v1_a1` computes `snr_prior` on all 2,500 images per class of F3_lens_large. |
| 15 | §4 wording on the yardstick: internal consistency and overclaims | FAIL (low) | `docs/preregistration.md:121-123` says every S/N "is an upper bound on what any observer can extract from that image". That holds for the oracle and, in the sense of §4 item 3, for the refit. But §4 itself calls the flat-prior and prior-aware values linear and Gaussian, "hence approximate", labelled approximate where non-linear (`:93-97`). A linear or Gaussian approximation is not guaranteed to be an upper bound. Wording only (defect L-I). The mapping to the Fisher/Asimov statistic and to the thresholds in the literature is reasonable as written; its references still have to pass the scripted literature check (D-083). |
| 16 | Secondary families S1-S5 | PASS with note | Counts are consistent: S1 is 20 rungs times 3 = 60 per metric; S2 is 21 times 3 = 63; S3 is 3 + 3 + 6 = 12; S4 is 2. Two gaps the tag would freeze: S3's "P-6 excluding non-linear images" has no threshold for "non-linear" (`prior_nonlinearity_max` has no pre-stated cut anywhere in the repo), so the analyst would choose it after seeing data. S5 measures fix 2 (the deep ensemble) "relative to the uncorrected ensemble", which is the fix itself (defect M-A). |
| 17 | P-3 row set and the missing-value rule (re-audit L5) | PASS | §5 matches the code (`evaluate.py:304-319`) and the information configs: a1 covers R0 and F3 with 2,500 per class, b covers F2 with the first 1,000 per class, rows with non-finite values are dropped and counted, and C2 and P-6 follow the same rule. |
| 18 | D-084 M2: tag guard in `scripts/p3_information.py` | FAIL (low) | The guard (`:257-272`) only looks at the `pairs_with` text. A copy of `p4_info_sealed_v1_a1.yaml` with `pairs_with` changed (`p3_baselines_sim_v1/test`, a leading space, or `P4_...`) passes the guard, the registry check (which matches name, split, base seed and split id, not `pairs_with`) and `validate_config`. Shown in-process, without running the job. It would then re-render the sealed lenses (base seed 20261201, split 4) before the tag (defect M-B). An edited or untracked config marks the result dirty, so this takes a committed, mislabelled config. |
| 19 | `configs/p6_fixes_v1.yaml` against D-078 and `configs/p4_fix_data_v1.yaml` | PASS | Fix 1: temperature on R0 validation after pooling. Fix 3: resnet18_pt, seeds 0-4, recipe unchanged, aug_train/aug_val, F1/F2 labelled covered. Fix 4: seeds 0-2, target indices 0-9,999, diagnostic 10,000-10,999, head 512-1024-1024-1 with ReLU and BCE, Ganin lambda with gamma 10, 128 + 128 per step, checkpoint = lowest R0-validation NLL at p >= 0.5, R4a matched. Fix 5: log T form with references 0.087"/0.01, val_shift at 7 conditions times 3,000 per class, applied on the 17 R0-grid rungs and not on F7/R4a/R4b (17 + 4 = 21). All equal D-078 and the fix-data config. The settings D-078 left open are written down (D-084 L3). |
| 20 | `scripts/p4_sealed_copies.py` logic and result | PASS with note | Each file of the committed seal must exist with the same SHA-256, and the copy's own `SEAL.json` must equal the committed one. The committed `SEAL.json` is never written. Install copies only verified files and does not overwrite, and the local set is checked again after install. `results/p4/sealed_copies_v1.json` (clean, `f1f7549`): all 21 local sets verified. I re-hashed F5_pyhalo_0.025, F6_los_1 and R4b myself: 60/60 files match each seal. The Kaggle-held sets now have a second copy. F4_cosmos, F4_cosmos_twin, R4a and R4b exist only on the Mac (`n_verified_copies_found` = 1), and R4b contains pyHalo haloes (defect M-C). None of these four is in the confirmatory family. |
| 21 | `make test` (once, at `522330c`) | UNCLEAR | 465 passed, 1 skipped (network), 1 failed: `tests/test_parallel.py::test_parallel_pyhalo_workers_start_with_an_empty_cache` (colossus "Loading table for diemer19 concentration model failed" in a worker). It passed 3 out of 3 times when re-run alone. Neither `data.py` nor `parallel.py` has changed since `cad4e0d`, so this looks like a flaky pre-existing race, made worse by machine load from the background download. Not caused by today's changes (defect L-J). |
| 22 | Hygiene (rule 14) | PASS | Every commit in `cad4e0d..cfd98e1` is authored and committed by `bytes06runner <cybrobasics@gmail.com>`. No trailers. A case-insensitive search of commit messages and tracked files for vendor and product names finds only the allowed file name `CLAUDE.md`. `tests/test_repo_hygiene.py` passed in the suite. |

## Defects found

Severity: high = would make a confirmatory result invalid; medium = should be fixed before the tag because the tag
freezes it or a loss would block part of the plan; low = wording, traceability or operational.

- **M-A (medium, pre-registration text)** `docs/preregistration.md:195-199`. (1) S3 tests "P-6 excluding non-linear
  images", but no threshold on `prior_nonlinearity_max` is stated anywhere (not in §4, not in a config, not in code).
  If the cut is chosen after the results, it is a forking path inside a pre-registered family. Fix: state the cut
  (for example `prior_nonlinearity_max > 0.5`, or "above the 90th percentile of R0") before the tag. (2) S5 measures
  fix 2 "relative to the uncorrected ensemble", but the ensemble is fix 2 itself. Say that the comparison for fix 2
  is against the single members (mean over seeds), or drop fix 2 from S5.
- **M-B (medium, rule 2 guard)** `scripts/p3_information.py:257-272`. The tag guard looks only at the `pairs_with`
  text. Scenario: a committed config with the sealed base seed and split id (20261201, split 4) and any other
  `pairs_with` (even a typo or a leading space) passes the guard, the registry check and `validate_config`, and
  re-renders sealed lenses before the tag. Fix: refuse whenever (base_seed, split_id) equals the split of a
  registry entry whose dataset starts with `p4_ladder_`, or whenever the config's name is registered on that split.
  Add a test with a changed `pairs_with`.
- **M-C (medium, durability; carried from re-audit M3)** `results/p4/sealed_copies_v1.json`. F4_cosmos,
  F4_cosmos_twin, R4a and R4b exist only on the Mac's disk. R4b contains pyHalo images, which may not re-render bit
  for bit elsewhere. If the laptop is lost, those rungs (all secondary) can no longer be evaluated against their
  seals. Fix: upload them as a private zipped dataset or copy them to an external disk, then re-run the script with
  that source. This does not block the tag (the tag freezes `SEAL.json`, not the images), but it should be done
  before P5.
- **L-A (low, wording)** `docs/decisions.md` D-080 outcome. "Every session runs the tested environment" is too
  strong. The probe ran on Kaggle's CPU image with numpy and Python unpinned. The GPU sessions use another image,
  and only astropy and scipy are pinned. The per-split digest check in the training job is the real guarantee. Say
  so, or run the probe once in a GPU session image.
- **L-B (low, provenance, rule 7)** `src/lenser/baselines.py:341-353` together with the D-081 split. Neither the
  `results.json` written by the assembly session nor the chunk payloads record the device, GPU name or
  torch/timm versions of the sessions that trained the models. `device` and `provenance.packages` describe the CPU
  assembly session. Scenario: the frozen-model results file says `cpu` and the CPU torch build for models trained
  on a T4. Fix (post-tag code is allowed): add device, platform and package versions to each chunk payload in
  `run_one`, and list the training sessions' environments in `results.json`.
- **L-C (low, operational)** `kaggle/jobs/p3_job_common.py:36-39`. The assembly session (`--only ""`) exits 0 when
  `run_job` wrote no results file. Scenario: a training kernel was re-run at another commit, so its chunks are
  skipped as stale, and Kaggle shows the assembly as COMPLETE without `results.json`. Fix: when `only == []`, a
  `None` result must give a non-zero status.
- **L-D (low)** `kaggle/jobs/p4_final_v1_*/launch.py:38-40`. The guard checks that `prereg-v1` is in the bundle,
  not that `PINNED_COMMIT` contains it (`git merge-base --is-ancestor prereg-v1 PINNED_COMMIT`). Training at a
  pre-tag commit would not break the seals, but it would weaken the documented order (§10 step 5).
- **L-E (low, for the P5 script)** `src/lenser/evaluate.py:52-57`. `rows_from_rung` attaches lens ids by position,
  so predictions made with a shuffled loader are accepted, and the information `Rows` ids are synthetic. The Q2
  protection depends on the P5 script running inference on `rung["images"]` in the order they are stored, with no
  shuffling. Add a P5-script test (for example, predict on a permuted copy and check that the result is refused or
  un-permuted).
- **L-F (low)** `src/lenser/evaluate.py:192-218`. No check that `len(per_image[m])` equals the run's `n_per_class`
  (a longer list spills into the next class's rows), and variant names not in `rungs` are ignored silently. Fix: a
  length assertion, and refuse unknown variant names.
- **L-G (low, reading of P-6)** §5 P-6. (a) Confidence ties caused by float32 saturation always favour P-6. State
  that confidence is computed in float64 from the members' log-probabilities (or tie-broken by mean log-probability).
  (b) Add a descriptive per-class split (AUC difference within cdm and within vortex), so that a supported P-6 is
  not driven only by class composition. Comparing within the TRUE class for ranking errors does not have the D-053
  problem, which concerned calibration gaps.
- **L-H (low, traceability)** `configs/prereg_family_v1.yaml`. Edited from 16 to 19 tests after the committed
  `results/p4/family_v1.json` used it, against CLAUDE.md ("never edit a config a committed result used"). Add a
  correction note saying that `family_v1.json` describes the superseded 16-test family and `family_v2.json` is the
  current one.
- **L-I (low, wording)** `docs/preregistration.md:121-123`. "Upper bound on what any observer can extract" should
  be limited to the oracle (and the refit as defined in §4 item 3). The linear and prior-aware values are
  approximations, as §4 itself says.
- **L-J (low, test)** `tests/test_parallel.py::test_parallel_pyhalo_workers_start_with_an_empty_cache` failed once in
  `make test` and passed 3 out of 3 times alone. It looks like a race in colossus cache loading. Record it, and make
  sure the suite is green on the commit that gets tagged.

No high-severity defect was found.

## Verdict

**Any FAIL left before the `prereg-v1` tag: yes, three FAILs, all low (rows 5, 15, 18).** None makes a confirmatory
result invalid. Rows 15 and 18 should be fixed before the tag: row 15 is pre-registration wording the tag would
freeze, and row 18 is the rule-2 guard D-084 claims to provide (defect M-B). Row 5 (defect L-C) is post-tag
training code and can be fixed any time before the assembly job runs. Also fix before the tag, because the tag
freezes the text: M-A (the threshold for "non-linear" in S3, and the comparison for fix 2 in S5). The rest (M-C
before P5; L-A, L-B, L-D to L-H, L-J) can be fixed at any time, though L-A and L-H are one-line correction notes and
easy to make now.

The rest of today's work checks out:
- The render probe compares the right hashes, and its file supports reproduction on Kaggle CPU for the probed
  images.
- The split training cannot write a partial results file or mix chunks across commits or configs.
- A bundle made with the tag carries it, as shown in a throwaway repo.
- All four sessions fit 39,600 s by the committed estimate plus the recorded data-generation time.
- Q1 to Q9 behave as D-082 says, with the residual limits of rows 8 to 10.
- P-6 is a valid one-sided lens-bootstrap test that the text describes exactly.
- The 19-test family and its Holm levels recompute exactly.
- `p6_fixes_v1.yaml` matches D-078.
- The sealed-copy check is sound and its result reproduces for three sets I re-hashed.

The commit that gets tagged must also have a clean working tree. At the end of this check, uncommitted P1 edits by
another session were present.
