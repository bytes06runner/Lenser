# P4 preparation audit: pre-registration draft v2, sealed ladder, yardsticks, confirmatory statistics

- Date: 2026-11-17 (11:41 IST)
- Reviewer: independent reviewer, given only the repo path, the phase goal and the CLAUDE.md verification checklist.
- Audited commit: `b54d97c` (main checkout, tree clean at start and end apart from this file). No tags exist
  locally (`git tag -l` empty).
- Interpreter: `.venv/bin/python`. Nothing edited, deleted or committed; re-runs wrote only to a scratch directory
  outside the repo. No network use beyond `make test` (network tests are disabled there).

## 1. What I ran

| Check | Result |
|---|---|
| `make test` at `b54d97c`, clean tree | **1 failed**, 426 passed, 1 skipped; exit 2. Failure: `tests/test_ladder.py::test_seal_refuses_incomplete_or_mixed_sets` (see F1). Re-run alone: fails again (deterministic). |
| Same test, scratch copy with the generation results file forced to `git_dirty: true` before the expected refusal | passes: every later step (stray file, edited sealed settings, harmless information/budget edits, mixed block stamps, no mixing on re-generation) behaves as claimed |
| `scripts/p4_family.py configs/prereg_family_v1.yaml <scratch>` | results identical to `results/p4/family_v1.json` (16 tests; Holm levels 0.05/16 ... 0.05 recomputed independently; 1/(B+1) = 9.999e-5) |
| `scripts/p4_power_gap.py configs/p4_power_gap_v1.yaml <scratch>` | results identical to `results/p4/power_gap_v1.json`; power of the gap part recomputed by hand for one cell (Phi(0.009294/0.002447 - 2.7344) = 0.856) |
| `scripts/p3b_report.py --check` | page up to date |
| `results/p4/ladder_cost_v1.json`: sums over `per_rung` | generation 14.54 CPU-h, information 148.51 CPU-h, disk 7.09 GB: equal to the stored totals and the page |
| `results/p4/p4_design_los_v2_half.json`: quantiles, shares below 1/3/5, D-058 rule recomputed from `per_image` | all match the page; axion: t* finite 1.00, signed change -0.0076, medians cf/infl/plug-in 16.74/18.01/18.42 (converged); cdm: t* finite 1.00, signed change -0.0235, medians 5.02/5.43/5.57 (not converged) |
| `results/p3b/crosscheck_pyhalo_v3_mac_kaggle_v1.json` recomputed from both raw results files | 5,000 images; identical counts 247/1/1; max relative difference 4.1e-8 / 1.1e-7 / 1.7e-7 (oracle/linear/refit): equal to the page |
| `results/p4/final_data_hashes_v1.json` | train 90,000 hashes, 90,000 distinct; val 9,000, 9,000 distinct; train and val share 0 hashes; both digests recomputed with `lenser.data.digest` and match |
| Cross-machine bit-identity of R0 rendering (needed for the training job to reproduce the digests) | re-rendered the 900-image Kaggle smoke split (`p3_smoke_sim_v1`, base seed 20261117) on the Mac: image digest equals the one Kaggle recorded (`46640d26...`) |
| Provenance of every `results/p4/*.json` and `results/p3b/*.json` | all `git_dirty: false`, entry points tracked and clean; the stored config of every P4 result equals the committed YAML today (no config edited after its result) |
| `git diff 7773ed0 HEAD` on the ladder script and `src/lenser` | after the estimate's commit only seal/disjoint/stamp code, `confirmatory.py` and `evaluate.py` changed; the `estimate` path is untouched |
| Registry (`configs/split_registry.yaml`) | final train/val/DANN-target/val-shift are split ids 0/1/2/3 of base seed 20261201; sealed R0 is split 4 and all 20 other rungs are test pairings of it; timing split 5; image seeds are `SeedSequence(base_seed, (split_id, class, index))`, so distinct by construction |
| `.gitignore` | `data/sealed/*/SEAL.json` is committable, data and sidecars ignored |
| Sealed sets and models | `data/sealed/` holds only `.gitkeep`; no ladder set exists; no script outside tests calls `open_sealed_set` or `run_family`; no P4 model exists |

## 2. Claims and evidence

| Claim | Evidence file | Result | Note |
|---|---|---|---|
| Pre-registration is not frozen; no `prereg-v1` tag | `git tag -l`; banner of `docs/preregistration.md` | PASS | no tags at all |
| No model has been evaluated on any shifted test set | `results/`, `data/sealed/`, `models/` | PASS | only P3 in-distribution models exist; design runs are information-only |
| Every results file used is clean and from committed code | provenance of `results/p4/*`, `results/p3b/*` | PASS | all clean; configs unchanged since their runs |
| `make test` passes (HANDOFF: 427 passed, 1 skipped, one intermittent failure) | `tests/test_ladder.py` | **FAIL** | deterministic failure on a clean tree (F1); the "intermittent" failure is this test whenever the tree happens to be clean |
| Sealing refuses incomplete, stray, edited, dirty and mixed sets (D-060, D-061) | `scripts/p4_ladder.py` `seal`; scratch variant of the test | PASS (code) / FAIL (test) | logic correct by reading and by the scratch run; the committed test stops at the dirty-run step on a clean tree, so the later refusals are not exercised (F1) |
| `open_sealed_set` / `frozen_model_path` enforce rule 3 | `src/lenser/seal.py`; `tests/test_dry_run.py` | PASS | prereg tag, strictly later freeze tag, ancestry, manifest hashes, on-disk seal, seal identical to the tag's copy |
| Ladder = 21 rungs of §3 with the stated severities | `configs/p4_ladder_v1.yaml`, `src/lenser/sim/deeplense_like.py` | PASS | F2 x2/x4/x8 of R0's `background_rms` 0.01; F3 values equal design v3; R4a/R4b as §3 |
| Unchanged classes re-rendered bit-identically; pairing holds | `tests/test_ladder.py::test_generate_resume_pairing_seal_and_tamper` | PASS | passes |
| Final train/val/test disjoint by construction and by hash | registry; `final_data_hashes_v1.json`; `lenser.hashing` | PASS | hash check against the sealed sets is pending (no sets yet); `disjoint` verifies seals first |
| Training job can reproduce the recorded digests | Kaggle smoke digest re-rendered on the Mac | PASS | R0 rendering is bit-identical across the two machines |
| DANN target and fix-validation splits are leakage-checked | `configs/p4_final_data_v1.yaml` | UNCLEAR | only train and val are hashed; splits 2 and 3 (and any augmentation draws) are not in the planned `disjoint` check (U6) |
| Holm levels, family size 16, bootstrap resolution | `family_v1.json`, `prereg_family_v1.yaml` | PASS | recomputed |
| Family file matches pre-registration §5 | `tests/test_dry_run.py::test_family_file_matches_the_preregistration_and_ladder` | PASS | |
| Statistics implement §5/§6 (gap on predicted class, exact McNemar, intersection-union, lens-clustered AUC bootstrap, percentile p with undefined resamples counted against, Holm, robustness rule) | `src/lenser/confirmatory.py`, `src/lenser/evaluate.py` | PASS | read line by line; matches the text |
| Gap-test power at 2,500 per class is high | `power_gap_v1.json` | PASS with note | reproduced; McNemar share from only 3 replicates; P-1 power taken as the smaller of two powers is an upper bound, not an approximation (U7); no power for P-2, P-3, P-5 |
| Sample size 2,500 justified under Holm | `power_v2.json` | PASS with note | uses Holm first step 0.0025 (20-test family) not 0.003125; conservative |
| Adequacy check of §2 detects under-training | `docs/preregistration.md` §2 | **FAIL** | vacuous: the selected epoch is the best validation NLL over all 50 epochs, so its NLL can never exceed the NLL at epoch 40 (F2) |
| Lensing-blind feature list committed before the tag (§7) | `configs/` | **FAIL** (open) | no config exists; `peak_flux` is constant after per-image min-max scaling (F3) |
| F6 gate: half strength passes for vortex, fails narrowly for cdm; M = 128 for F6/R4b information runs (D-062) | `p4_design_los_v2_half.json` | PASS | numbers recomputed; full strength (normalisation 1, used by F6_los_1 and R4b) not yet committed; §4 still says M = 64 (U1) |
| Ladder cost estimate made at `4df9090` (D-062) | `ladder_cost_v1.json` provenance | **FAIL** (low) | file records `7773ed0` (D-060 code), the run HANDOFF said would be re-run; substance holds (estimate code unchanged, checked) (F4) |
| Ladder information cost within budget; M = 128 still within budget (D-062) | `ladder_cost_v1.json`; `p4_design_los_v2_half.json` `seconds` | UNCLEAR (high) | the Mac estimate gives 57 CPU-s per F6_0.5 image; the committed Kaggle run of the same computation took 27,833 s for 200 images on 4 workers (about 557 core-s per image, ~10x). Budget is defined as Kaggle sessions; the M = 128 claim is not printed by any script (U2) |
| Mac/Kaggle reproduction within the D-056 tolerance (D-057) | `crosscheck_pyhalo_v3_mac_kaggle_v1.json` | **FAIL** (low) | D-056 states about 1e-8 relative; measured maximum is 1.7e-7 (medians ~1e-9). Page wording (small relative tolerance) is fine (F5) |
| Prior-aware limit is close to but below the oracle when the lens is fixed | `p4_design_los_v1.json`, `p4_design_los_v2_half.json` | PASS | cdm 12.6 vs 13.3, axion 36.2 vs 36.4 (F5/F6 lenses) |
| Prior-aware limit falls with F3 severity (D-052, build plan WP1 "Then") | none | UNCLEAR | the planned design re-run of R0 and F3 with `prior_aware: true` was never run or recorded as dropped; only unit tests show monotonicity in Sigma (U3) |
| P-4: cdm images on F5 carry no marginalised signal | §5 P-4; design data | UNCLEAR | true for the flat-prior refit (median 0.3) but the pre-registration's own yardstick for a population-aware observer gives median S/N about 12.6 on F5 cdm; wording and C2's role need stating (U4) |
| C2 is a confirmatory test | `p3b_information_pyhalo_v3.json`, `p4_design_severities_v4.json` | UNCLEAR | its outcome is already known (share of refit S/N below 3: 0.9998 on 5,000 images, 1.00 on 200); it should be described as a pre-registered replication on fresh lenses (U4) |
| Fixes (§8) fully specified | §8 | UNCLEAR | DANN target domain (which rung settings, which galaxy pool), augmentation draw distribution and training hyperparameters of the final models are not fixed in a committed config (U5) |
| Secondary metrics as stated (top-label ECE with 15 equal-mass bins) | `src/lenser/uncertainty.py` | PASS with note | `ece` defaults to equal width; the P5 caller must pass `binning="equal_mass"`; no machine-readable secondary family yet |
| No unverified literature in P4 documents | `docs/preregistration.md`, `docs/P4_build_plan.md`, D-046..D-062, `docs/learning/P4_explained.md` | PASS with note | no paper is cited. Methods named without a bib entry: Holm, McNemar, consistency resampling, the random-matrix covariance inflation, DANN, pyHalo, lenstronomy (in bib: temperature scaling `guo2017`, AUGRC `traub2024`, class-wise ECE `kull2019`, ensembles `lakshminarayanan2016`). D-057's estimator rationale rests on a scratchpad note outside the repo (U8) |
| DeepLenseSim Model II uses source magnitude 20 (D-055) | docstring of `instrument_rung_settings` | UNCLEAR (low) | no pinned upstream path/commit given as evidence |
| Toy numbers for the estimator (+0.2% to +19%, within 0.5% / 1%) (D-057, learning note) | none committed | UNCLEAR (low) | rule 1: not printed from a committed results file |
| Learning note and glossary current | `docs/learning/P4_explained.md`, `docs/glossary.md` | **FAIL** (low) | glossary still says the prior-aware limit "equals the oracle" for a fixed population (D-054 corrected this); learning note §2b gives the superseded 5% rule without marking it; no glossary entries for line of sight, t*, cross-fit, plug-in, Holm, McNemar, robustness rule (F6) |
| Handoff files current (session protocol) | `docs/HANDOFF.md`, `docs/HANDOFF_LOG.md` | **FAIL** (low) | HANDOFF (written in `4dec0cc`, stamped 23:20 IST 16 Nov) lists as running/next the jobs and scripts already committed; HANDOFF_LOG has no entry after 16:15 IST 16 Nov (F7) |
| Decisions D-046..D-062 explained by Srijeet | `docs/decisions.md` | UNCLEAR | every entry still reads _to fill_; the tag needs his explicit yes |
| Committed results from later-flawed code are labelled | page, D-046, D-057 | PASS | superseded F5 variants labelled; `p4_design_los_v1`/`r4_v1` plug-in values labelled optimistic and D-057 marks the corrected estimator post hoc for them |

## 3. FAILs and what would fix them

- **F1 (blocker).** `test_seal_refuses_incomplete_or_mixed_sets` assumes a dirty working tree: `generate(..., allow_dirty=True)` writes `git_dirty: false` on a clean tree, so the expected refusal never happens. Fix: set `git_dirty: true` explicitly in the results file before that assertion (a `_mark_dirty` twin of `_mark_clean`), then confirm `make test` and `make clean-clone-test` pass on a clean clone. Correct the HANDOFF test count.
- **F2 (blocker).** §2 adequacy check is vacuous. Restate it before the tag, for example: the best validation NLL over the last 20% of epochs must not improve on the best over the first 80% by more than a pre-stated amount (otherwise "still improving, possibly under-trained"), and write it in the training config.
- **F3 (blocker, already required by §7).** Commit the lensing-blind feature spec (names, options, quantile levels, bins, L2 strength) before the tag; drop or replace `peak_flux`, which is 1 for every min-max-scaled image (`total_flux` is also scale-dependent).
- **F4.** D-062: correct the commit to `7773ed0` (D-060 code) and state why the D-060 run is kept despite HANDOFF's plan to re-run.
- **F5.** D-057: replace "within the D-056 tolerance" with the measured cross-machine maxima (up to 1.7e-7 relative).
- **F6.** Update the glossary entry (lens parameters only), mark §2b's 5% rule as superseded, add the missing P4 terms.
- **F7.** Rewrite `docs/HANDOFF.md` and append the missing HANDOFF_LOG entries.

## 4. UNCLEARs and what would settle them

- **U1.** Amend §4 (and the information configs to come) with D-062's outcome: M = 128 for F6 and R4b, and the result of the full-strength design run once it is committed. Decide what happens if M = 128 still fails.
- **U2 (high).** Re-estimate the line-of-sight information cost on the platform that will run it (Kaggle throughput observed ~10x below the Mac estimate per core), including M = 128, with a script and a results file; if Kaggle is the platform and the projection exceeds 480 CPU-h, stop and report (rule 8) or plan the Mac runs explicitly.
- **U3.** Run (or record as dropped, with the reason) the WP1 design re-run of R0 and F3 with the prior-aware limit before using it as the F3 yardstick.
- **U4.** In §5, say that C2 and P-4's "no marginalised signal" refer to the flat-prior refit yardstick, report the prior-aware value beside it, and describe C2 as a pre-registered replication whose design value is already known.
- **U5.** Commit before the tag: final training configs (all hyperparameters), the DANN target split definition (rung settings, galaxy pool, size), the augmentation draw distribution; add splits 2 and 3 to the training-hash file so `disjoint` covers them.
- **U6.** Same as U5 for leakage: hash every split that touches training.
- **U7.** Call the P-1 power an upper bound; raise `reps` for the McNemar share; add power for P-2, P-3 and P-5 or state why not.
- **U8.** Move the line-of-sight estimator research note into `docs/research/` (marked not citable) and run its references through the scripted search before the paper cites them; same for Holm, McNemar, consistency resampling, DANN, pyHalo and lenstronomy. Give a pinned upstream path for the Model II magnitude-20 convention. Put the estimator toy into a committed test or results file.
- Plan the durable storage of the sealed data files: pyHalo rungs do not reproduce bit for bit, so a lost set cannot be regenerated to match its committed `SEAL.json`.

## 5. Verdict

The machinery is sound: the seal and gatekeeper, the registry, the confirmatory statistics, Holm and the family file
all match the pre-registration, every committed number I recomputed matches its results file, all results are clean
and from committed configs, and nothing has been evaluated on a shifted set. **The pre-registration is not yet ready
to freeze, even once the sealed sets exist.** Before the tag: fix F1 (the test suite must pass on a clean clone),
F2 (vacuous adequacy check), F3 (feature list), U1 (record M = 128 and the full-strength F6 result in §4), U2 (cost
re-estimate on the real platform) and U5 (commit training/fix configs and hash all training-side splits). F4-F7 and
U3, U4, U7, U8 are wording, documentation and transparency fixes that should also land before the tag, because the
tag freezes the text.
