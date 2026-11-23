# Audit: P4 freeze, P5 predictions, U11 real-image inference and analysis

Date: 2026-11-23 (IST). Reviewer: independent sub-agent, given only the repo path, the goal and the checklist.
Repo state reviewed: `main` at `0e7bb73`, clean tree (this file is the only file written).
Scope: (a) freeze of the 15 final models (D-109, tag `models-frozen-v1`); (b) `scripts/p5_predict.py` ->
`results/p5/predict_v1.json`; (c) U11 (amendments A3/A4, `configs/u11_protocol_v1.yaml`): `scripts/u11_infer.py` ->
`results/u11/infer_v1.json`, `scripts/u11_analyse.py` -> `results/u11/analysis_v1.json`, fix D-111 (`dd13758`).

Method: local re-computation only (no Kaggle, at most 4 workers). One read-only `git ls-remote --tags origin` was run
to confirm that the tags are on the remote; nothing else touched the network. Scratch outputs were written outside the
repo (session scratchpad).

## Claim table

| # | Claim | Evidence file | Result | Note |
|---|---|---|---|---|
| 1 | Tags `prereg-v1`, `prereg-v1-a1` to `-a4` and `models-frozen-v1` exist and are on origin | `git tag`, `git ls-remote --tags origin` | PASS | Local and remote tag objects and peeled commits identical (`prereg-v1` -> `a173c27`, `-a4` -> `3c55584`, `models-frozen-v1` -> `9b66269`). |
| 2 | `models-frozen-v1` sits on a strictly later descendant of `prereg-v1` and of every amendment tag | `git merge-base --is-ancestor` | PASS | All five pre-registration tags are ancestors; `9b66269` is 23 commits after `-a4`, never equal. |
| 3 | Every evaluation output was computed at a commit descending from `models-frozen-v1`, clean tree, tracked entry point whose hash matches the script at that commit | `results/p5/predict_v1.json`, `results/u11/infer_v1.json`, `results/u11/analysis_v1.json` (provenance) | PASS | predict at `9b66269` (the tag commit), infer at `6528058`, analysis at `dd13758`; all `git_dirty: false`; `entry_point.sha256` equals SHA-256 of `git show <commit>:<script>` for all three (and for `u11_prepare.py`, `kaggle/jobs/p4_final_v1/job.py`). |
| 4 | No shifted/sealed evaluation output predates the freeze tag | `git log -- results/p5 results/u11` | PASS | Only `fetch_euclid_q1_v1.json`, `fetch_hst_slacs_v1.json`, `prepared_v1.json` (21 Nov, data download/preparation, no model) predate the tag; `prepared_v1.json` was made at `f21b30a`, after `prereg-v1-a4`. All model outputs are from 22-23 Nov after the tag. |
| 5 | D-109: SHA-256 of every file in `models/p4_final_v1/models/` equals `models/FROZEN_MANIFEST.json` at the tag and the per-chunk hashes in the training results | `git show models-frozen-v1:models/FROZEN_MANIFEST.json`, `results/kaggle/p4_final_v1/v1/p4_final_models_v1/results.json` | PASS | 15/15 match (disk = working-tree manifest = tag manifest = `chunks[*].files.model.sha256`); the Kaggle copy under `results/kaggle/p4_final_v1/v1/p4_final_models_v1/models/` also matches. `scripts/p4_freeze_models.py` dry run: "15 model files verified". |
| 6 | Chunk set equals `configs/p4_final_models_v1.yaml` | same | PASS | {resnet18, resnet18_pt, vit_tiny} x seeds 0-4 = 15 chunks, no extras. |
| 7 | Training run re-rendered data matched the hashes recorded before the tag | `results/.../results.json` `results.data`, `results/p4/final_data_hashes_v1.json` | PASS | `matches_recorded_hashes` holds the recorded path (`check_recorded_hashes` exits otherwise, `src/lenser/baselines.py:106-119`); recomputed overall digest from the recorded per-image hashes = `7e85c35e...` = `image_hash_digest` in the training results; recorded file committed at `b54d97c` (17 Nov), an ancestor of `prereg-v1`, unchanged since. Training at `a173c27`, clean. Train/val content overlap 0. |
| 8 | D-109: best validation epochs 46-49 (ResNets) and 39-41 (ViTs) | training results `chunks[*].best_epoch` | PASS | resnet18 49,47,48,48,46; resnet18_pt 46,47,48,48,49; vit_tiny 39,41,39,40,41. |
| 9 | D-109: a copy of the weights stays in Kaggle kernel outputs | (not checkable offline) | UNCLEAR | Local copy verified; Kaggle not accessed by instruction. |
| 10 | Every one of the 21 sealed rungs verifies against its SEAL.json and SEAL.json against the copy at `prereg-v1` | `data/sealed/*/SEAL.json`, `lenser.seal.open_sealed_set` | PASS | `open_sealed_set` succeeded on all 21 rungs (60 files each), which also re-checks the frozen manifest at the tag. |
| 11 | predict_v1 lists all 315 logits files with hashes that match the files | `results/p5/predict_v1.json`, `results/p5/logits/` | PASS | 315 listed, 315 on disk, 0 mismatches, 0 unlisted; 21 rungs x 15 models; every `model_sha256` equals the manifest; one `images_sha256` per rung; n = 7500 each. |
| 12 | Labels and lens ids in logits files follow the sealed rung row order | logits files vs `lenser.evaluate.load_sealed_rung` | PASS | Checked on R0, F2_noise_x8, F6_los_1, R4b, F7_euclid_vis (all 15 files each): labels, lens ids and `images_sha256` equal; logits finite, shape (7500, 3). |
| 13 | Logits are what the frozen models produce | independent CPU recomputation; cross-check with U11 | PASS | CPU re-run of 300 images: vit_tiny s2 on F2_noise_x4 max abs diff 1.0e-5, resnet18_pt s3 on R4b 2.6e-4, argmax agreement 1.0. U11 view-0 logits on the six shared rungs are bit-identical to the P5 logits (90 files). |
| 14 | Train/val/test disjointness checked and clean | `results/p4/disjoint_v1.json`, `results/p4/disjoint_v2.json` | PASS | Both clean, tracked entry point, committed 18 Nov (before `prereg-v1`). Recomputed: 157,500 sealed content hashes vs final train (90,000), val (9,000) and all fix-data sets: overlap 0. Note: 15,000 sealed hashes repeat across rungs (F5_pyhalo_* share their no_sub and axion images with R0), by design (pre-registration, D-059). |
| 15 | Every U11 prepared input hash matches its file | `results/u11/prepared_v1.json`, `data/u11/prepared/` | PASS | H1 (70), H0 (41), H1n (19), E1 (185), E0 (193): 5/5 match. |
| 16 | infer_v1 lists files whose hashes match; it records its input | `results/u11/infer_v1.json`, `data/u11/infer/` | PASS | 330 files (15 models x (15 sample/variant + 6 rungs + r0val)), 0 mismatches; `results.prepared.sha256` matches `prepared_v1.json`. |
| 17 | U11 protocol file used = file at tag `prereg-v1-a4` | `configs/u11_protocol_v1.yaml`, provenance `config` | PASS | Parsed config at HEAD = at `prereg-v1-a4` = provenance config of prepared/infer/analysis. |
| 18 | Frozen R0-validation thresholds are the frozen models' thresholds | `results/u11/analysis_v1.json` `thresholds` vs training-run validation logits | PASS (note) | Recomputed from the Kaggle validation logits: equal to about 2e-8 (MPS vs CUDA logits differ by up to 5e-4). Not bit-identical to what a script using the training logits would get; see L-3. |
| 19 | Re-running `scripts/u11_analyse.py` reproduces `analysis_v1.json` | scratch re-run at `0e7bb73` (7.0 min) | PASS | 2,652 numeric leaves compared, 0 differences; only `git_commit` and `created_utc` differ. |
| 20 | The analysis computes no tests or p-values, nothing A3 forbids (no accuracy/ECE on real images) | `scripts/u11_analyse.py`, `src/lenser/u11.py`, analysis output | PASS | No test, p-value, accuracy or calibration on real samples; `true_error_over_views` only on sealed rungs (allowed by A3). Bootstrap intervals contain their means everywhere. |
| 21 | The analysis computes everything A3 lists | `configs/u11_protocol_v1.yaml:10,32,40` vs `scripts/u11_analyse.py` | FAIL | Not computed: the E1m sub-analysis (ids exist in `prepared_v1.json` `E1m_ids`, never used); per-member summaries (A3: "for each model unit ... and each member"); abstention "on every rung" (only the 6 `also_on` rungs). See M-1. |
| 22 | `results.undefined` lists only genuinely undefined values (kappa 0/0) | analysis output vs recomputed ensemble predictions | PASS | 33 entries, all `/kappa/...`; for each, both units give the same single class to every image; no other value is listed, and every non-listed kappa matches its recomputation. |
| 23 | D-111: crash cause was Cohen's kappa 0/0 on some real samples and comparison rungs | analysis output | PASS | Undefined kappas on real samples and on `rung/F7_euclid_vis`, `rung/F7_hst_f160w`. |
| 24 | D-111: fix changes reporting only, "no number changes" | diff of `dd13758`, re-run | PASS | The transform only replaces non-finite floats; re-run is identical. |
| 25 | D-111: the failed run took 04:35-05:25 IST | (no log committed) | UNCLEAR | Not verifiable; the re-run took 7 min (committed run: provenance 05:33:40 IST, commit 05:41). Operational detail only. |
| 26 | D-110: a2 v2 timed out after 8 more blocks (22 of 30); F5_pyhalo_0.1 blocks about 2 h, F5_pyhalo_0.05 about 1 h | `data/cache/a2_v2_timeout/` (gitignored) | PASS | 22 block files; log shows about 3,800 s per 0.05 block and 7,100-7,200 s per 0.1 block; 6 + 2 = 8 new blocks. Evidence is local and gitignored (operational, not a paper number). |
| 27 | HANDOFF: predict ran 82 min on MPS; 315 files; committed `d8f044d`, clean, at `9b66269` | `results/p5/predict_v1.json` | PASS | `seconds` = 4928 (82.1 min), device `mps`. |
| 28 | HANDOFF: `make test` 595 passed, 1 skipped | `make test` at `0e7bb73` | PASS | 595 passed, 1 skipped (network), 109 s. |
| 29 | HANDOFF / HANDOFF_LOG describe the current state | `docs/HANDOFF.md`, `docs/HANDOFF_LOG.md` | FAIL (minor) | Last written 22 Nov 23:40 IST: says run d is running and U11 not done, although run d (`49febd7`), U11 inference (`36af54b`), D-111 and the analysis (`0e7bb73`) are committed; no 23 Nov log entry. See L-1. |
| 30 | Commit messages (`c7f25a1`, `9b66269`, `d8f044d`, `36af54b`, `dd13758`, `0e7bb73`) | git log, provenance | PASS | "clean", "at models-frozen-v1", "at dd13758", "data hashes match the record" all confirmed. Author/committer `bytes06runner`. |
| 31 | No result number typed by hand into docs (hard rule 1) | `git diff c7f25a1~1 HEAD -- docs paper README.md` | PASS | Only operational figures (timings, counts, epochs, test counts), each traced above; no U11 or P5 result value appears in any doc; `docs/claims.md` has no U11/P5 rows yet. |
| 32 | `analysis_v1.json` records which inference file it summarised | `results/u11/analysis_v1.json` | FAIL | Neither path nor SHA-256 of `infer_v1.json` is stored (0 occurrences); provenance holds only the protocol. See M-2. |

## Findings

### High
None. The freeze, seals, leakage checks, ordering of tags and outputs, and reproducibility of every number checked hold.

### Medium
- **M-1 (FAIL #21): the U11 analysis does not cover all of A3.**
  `configs/u11_protocol_v1.yaml:10` (E1m sub-analysis), `:32` ("for each model unit ... and each member"), `:40`
  (abstention "beside the same share on every rung") vs `scripts/u11_analyse.py:87-110`, which summarises units only,
  never reads `E1m_ids` (written by `scripts/u11_prepare.py:155`), and uses only the 6 `also_on` rungs. The docstring
  (`scripts/u11_analyse.py:2`) calls the output "the descriptive summaries of amendment A3", which is more than it is.
  Fix: add an E1m entry (subset the E1 arrays by `prepared_v1.json` `E1m_ids`) and per-member summaries, and take
  the every-rung abstention shares from `results/p5/predict_v1.json` logits (or point to where `p5_descriptive.py`
  reports them); write `results/u11/analysis_v2.json` (never overwrite v1) and record the gap and fix in a dated
  decision. Until then, any text must say the E1m and per-member parts are not yet computed.
- **M-2 (FAIL #32): the analysis output does not identify its input.** `scripts/u11_analyse.py:77,141`: provenance
  holds only the protocol, and `results` lack the inference file's path and hash, unlike `u11_infer.py`, which records
  `prepared` (`scripts/u11_infer.py:164-165`). Fix: add `"infer": {"path": args.infer, "sha256": _sha(Path(args.infer))}`
  to `res` before writing (rule 7 traceability); include it in v2.

### Low
- **L-1 (FAIL #29): handoff files are stale.** `docs/HANDOFF.md:2,9,13,19` still say run d is running and U11 is
  next; `docs/HANDOFF_LOG.md:185` is the last entry (22 Nov 23:40). Fix: at session end, overwrite HANDOFF (run d
  committed; U11 infer/analysis done; D-111) and append a 23 Nov log entry, per the session protocol.
- **L-2: D-111 converts every non-finite value, not only 0/0.** `scripts/u11_analyse.py:56-58` also turns +/-inf
  (e.g. an overflowing energy or a singular Mahalanobis fit) into None, which would hide a bug as "undefined". Today
  only kappa is listed (#22). Also `src/lenser/u11.py:256` (`bootstrap_mean`) silently drops non-finite per-image
  values without listing them. Fix: convert only NaN produced by `cohen_kappa` (return None there,
  `src/lenser/u11.py:232`) and make the final pass raise on any other non-finite value; in `bootstrap_mean` raise, or
  report the number dropped.
- **L-3: undefined paths are ambiguous.** Keys already contain "/" (`H1n/primary`, `rung/R0`), so a path like
  `/kappa/H1n/primary/resnet18_pt|resnet18_scratch` (`scripts/u11_analyse.py:53`) cannot be split back. Fix: store
  each entry as a list of keys, or escape "/" in keys as JSON Pointer does (`~1`).
- **L-4: U11 thresholds come from re-rendered validation logits on MPS** (`scripts/u11_analyse.py:89-91`, inputs
  from `scripts/u11_infer.py:81-98`), not from the frozen training-run logits that P5 scripts use; they agree to about
  2e-8 (#18). Harmless, but the "frozen threshold" is two slightly different numbers. Fix: either compute the
  thresholds from the Kaggle validation logits in the training results, or say in the write-up that U11 recomputes
  them, with the difference.
- **L-5: absolute paths in U11 records.** `scripts/u11_infer.py:182` and the prepare step store absolute
  `/Users/.../data/u11/...` paths, so `u11_analyse.py:41` only works on this machine; account B on another clone could
  not re-run it even with the data. Fix: store paths relative to the repo root (as `p5_predict.py` does) and resolve
  against `--repo`.
- **L-6: interpretation risk for kappa.** Many kappas are 0.0 although the units agree on 99%+ of images (one unit
  constant, the other nearly so; e.g. `E0/clip resnet18_pt|vit_tiny`: 193/0 vs 192/1). Fix: report raw agreement and
  class shares next to kappa in any text; never call 0.0 here "chance-level agreement".
- **L-7: process.** No P4 end-of-phase audit existed before P5 predictions started (the CLAUDE.md verification
  protocol asks for one per phase; approvals are under the recorded standing delegation, D-089). This audit covers the
  freeze retroactively; record that in `docs/claims.md` and the handoff.

### Informational
- Information runs a1-e (pre-freeze, at `a173c27`/`b159d61`) read sealed rungs under `require_prereg_tag_for_sealed`
  only. They are model-free and pre-registered, so not an evaluation of frozen models; out of this audit's scope.
- All real-image predictions are almost entirely class `cdm` for every unit and variant (from recomputed argmax counts).
  Under A3 this may only be described as label-free behaviour, never as detecting substructure.
