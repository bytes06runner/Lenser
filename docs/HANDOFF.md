# HANDOFF
Updated: 2026-11-17 12:10 IST | Account: B | Phase: P4: WP1-WP5 built, checked and audited (D-053 to D-063); sealed ladder being generated; ONE open cost decision for Srijeet | Last commit: see `git log -1` (handoff commit follows the pin of the generation jobs)

## Done this session (overnight 16-17 Nov; standing permission: Mac at moderate load, Kaggle CPU allowed, no emails)
- **Line of sight (F6), R4 and the corrected estimator** (D-055 to D-058, D-062): line-of-sight haloes for every class; the yardstick counts them as unknown clutter; inflation t* + cross-fit bracket. F6 gate (half strength, Kaggle CPU): vortex converged; cdm narrowly NOT converged -> M = 128 on the sealed F6/R4b information runs.
- **Reproducibility:** 5,000-image pyHalo run reproduced on Kaggle (other Python/numpy/scipy), page section.
- **WP3 sealed ladder + WP5 confirmatory machinery** (D-059 to D-061): 21 rungs, strict sealing, leakage check, 16-test family, validated evaluation, robustness rule, dry run, corrected gap power, training/validation hashes recorded before the tag (`results/p4/final_data_hashes_v1.json`).
- **Committed results:** `results/p4/ladder_cost_v1.json`, `p4_design_los_v1/v2_half`, `p4_design_r4_v1`, `family_v1`, `power_gap_v1`, `final_data_hashes_v1`, `results/p3b/crosscheck_pyhalo_v3_mac_kaggle_v1.json` (all on `docs/generated/P3b_evidence.md`).
- **Independent audit of the whole P4 preparation** `docs/audits/P4_prep_audit.md` (D-063): core sound; three blockers fixed (clean-tree test, adequacy rule, lensing-blind config); corrections recorded; pre-registration amended.
- Discarded, never committed (code found flawed before): a first ladder estimate, a first gap-power table, a first family output.

## In progress (exact files/functions, what is half-finished)
- **Kaggle CPU, running since about 11:50 IST** (pinned `400fb19`): `lenser-p4-ladder-v1-gen-a` (R0, F1, F2, F3, F7) and `lenser-p4-ladder-v1-gen-b` (F5, F6) generate AND seal their rungs into `/kaggle/working/sealed/` + `results/`. If a session hits the 12-hour limit, push again with `kernel_sources: ["srijeetbanerjee/lenser-p4-ladder-v1-gen-<a|b>"]` in its kernel-metadata (job.py restores finished blocks; sealed rungs are skipped). When COMPLETE: download (`uvx --with six kaggle kernels output srijeetbanerjee/lenser-p4-ladder-v1-gen-<a|b> -p <dir>`, several GB), move `sealed/p4_ladder_v1__*` into `data/sealed/`, `results/*.json` into `results/p4/ladder/`, run `verify_seal` on each, commit every `SEAL.json` + the results files.
- **Kaggle CPU** `lenser-p4-design-los-v2-full` version 2 (resumed from 7 of 8 blocks) -> `results/p4/p4_design_los_v2_full.json`, then regenerate the page.
- **Mac** (4 workers, started about 12:00 IST): `p3_information.py configs/p4_design_prior_v1.yaml results/p4/p4_design_prior_v1.json`, then `p4_ladder.py generate|seal` for F4_cosmos_twin, F4_cosmos, R4a, R4b (they need the local COSMOS files). Log in the session scratchpad `mac_runs.log`. Do NOT edit code until it finishes.

## Next 3 steps (concrete commands)
1. Collect the three Kaggle outputs and the Mac run; commit results, SEAL.json files and page; then `p4_ladder.py disjoint configs/p4_ladder_v1.yaml --train-hashes results/p4/final_data_hashes_v1.json --out results/p4/disjoint_v1.json`; commit.
2. Write the final-model training config (§2 recipe as code; reproduce the digests of `final_data_hashes_v1.json`) and the P6 fix-data settings; decide the line-of-sight information subset (see Open questions); re-audit those pieces.
3. Ask Srijeet for the explicit yes for `prereg-v1` (never create it without that).

## Open questions for Srijeet
1. **Cost decision (rule 8, D-063):** the line-of-sight information limit on F6/R4b is far more expensive on Kaggle CPU than projected. Options: (a) smaller pre-stated subset on F6/R4b (e.g. 250 per class); (b) keep 1,000 per class and run for weeks on Kaggle CPU; (c) M = 64 with cdm labelled optimistic. No confirmatory test depends on it. Recommendation: (a).
2. Decisions D-052 to D-063 were taken under the delegation of 2026-11-16 and can be overturned before the tag.
3. Carried: D-019, second-mirror check, rotate the pasted Kaggle token; EMAIL-002 follow-up after 1-2 weeks if no reply; CERN openlab 2027 documents (outside the repo).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p4-ladder-v1-gen-a`, `lenser-p4-ladder-v1-gen-b`: RUNNING (CPU) -> `data/sealed/` + `results/p4/ladder/`.
- `lenser-p4-design-los-v2-full` v2: RUNNING (CPU) -> `results/p4/`.
- `lenser-p4-design-los-v2-half`: COMPLETE, committed. GPU quota reserved for training. Code bundle at `400fb19` (+ pin commit).

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/P4_prep_audit.md`: blockers F1-F3 fixed (D-063); UNCLEAR items listed there remain until the training config, fix-data settings and the cost decision are done.
- `make test`: 428 passed, 1 skipped on a clean tree.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Nothing confirmatory before `prereg-v1`; do NOT create the tag without Srijeet's explicit yes.
- No code edits in the main checkout while a local run writes results (use a git worktree).
- Heavy CPU work: Kaggle CPU or the Mac at moderate load (at most 4 of 10 cores); Kaggle GPU only for training.
- Sealed data (several GB) is gitignored; only SEAL.json files and results files are committed.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
for k in lenser-p4-ladder-v1-gen-a lenser-p4-ladder-v1-gen-b lenser-p4-design-los-v2-full; do uvx --with six kaggle kernels status srijeetbanerjee/$k; done
```
