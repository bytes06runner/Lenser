# HANDOFF
Updated: 2026-11-16 23:20 IST | Account: B | Phase: P4: WP1-WP5 built and independently checked (D-053 to D-061); line-of-sight design re-run on Kaggle CPU; ladder cost estimate finishing | Last commit: see `git log -1` (handoff commit follows the D-061 merge)

## Done this session (Srijeet asleep from about 21:00; standing permission: Mac at moderate load, Kaggle CPU allowed, no emails)
- **Line of sight (F6) and combined rungs (R4) designed and measured** (D-055 to D-058): line-of-sight haloes for every class from their own stream; the yardstick treats them as unknown clutter. Design runs committed (`results/p4/p4_design_los_v1.json`, `p4_design_r4_v1.json`); the first convergence rule failed honestly; corrected estimator (random-matrix inflation t*, cross-fit bracket) built, independently checked, fixed (D-057, D-058).
- **Reproducibility:** the 5,000-image pyHalo run reproduced on Kaggle with other Python/numpy/scipy to within 2e-7 (`results/p3b/crosscheck_pyhalo_v3_mac_kaggle_v1.json`, page section).
- **WP3 sealed ladder** (D-059, D-060, D-061): `configs/p4_ladder_v1.yaml` (21 rungs, 2,500 per class), registered splits for the final models and the ladder, `scripts/p4_ladder.py` (estimate / generate / seal / disjoint), strict sealing (refuses edited, stray, dirty, mixed or uncommitted), leakage check by content hash after verifying the seals.
- **WP5** (D-060, D-061): `configs/prereg_family_v1.yaml` (16 tests), `lenser.evaluate` (input validation, canonical sealed loader, only genuinely undefined statistics count as not supported, robustness rule), `scripts/p4_family.py`, `scripts/p4_power_gap.py` (corrected), `scripts/p4_training_hashes.py` (+ `configs/p4_final_data_v1.yaml`), full dry run test (seal -> tags -> freeze -> gatekeeper -> all 16 tests).
- Every package went research -> code -> independent check -> fixes. Discarded and NOT committed (flawed code at the time): a first ladder estimate, a first gap-power table, a first family check output (copies in the session scratchpad only).
- Pre-registration draft v2 amended throughout (still not frozen). Learning note `docs/learning/P4_explained.md` extended.

## In progress (exact files/functions, what is half-finished)
- **Kaggle CPU** `lenser-p4-design-los-v2-half` and `-full` (configs `p4_design_los_v2_*`, pinned `a547574`, started 22:33 IST, expected a few hours each). When COMPLETE: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p4-design-los-v2-<half|full> -p <scratch>`; copy `p4_design_los_v2_<half|full>.json` to `results/p4/`; check `git_dirty` false; add both files to `DESIGN_CANDIDATES`/`STATUS` in `scripts/p3b_report.py`; regenerate the page; read the D-058 convergence rule result (`los_convergence_corrected`). This is the F6 gate of pre-registration §3.
- **Mac:** `scripts/p4_ladder.py estimate configs/p4_ladder_v1.yaml results/p4/ladder_cost_v1.json` (single process, started about 23:00 at the D-060 code). The D-061 fixes changed scripts/p4_ladder.py after it started, so it is re-run at the merged code before any estimate is committed.
- A known intermittent test failure: 1 of 4 full runs tonight failed once under load (name not captured); `make test` prints a summary (`-ra`): capture it next time.

## Next 3 steps (concrete commands)
1. After the estimate: `.venv/bin/python scripts/p4_family.py configs/prereg_family_v1.yaml results/p4/family_v1.json`, `.venv/bin/python scripts/p4_power_gap.py configs/p4_power_gap_v1.yaml results/p4/power_gap_v1.json`, `.venv/bin/python scripts/p4_training_hashes.py configs/p4_final_data_v1.yaml results/p4/final_data_hashes_v1.json` (about 15 min, 2 workers), the estimate at the merged code; commit; add their sections to the P3b/P4 page.
2. When the Kaggle line-of-sight runs pass the convergence gate: generate the sealed ladder on Kaggle CPU (one kernel per few rungs; `generate` then `seal`, which needs the committed config; then `disjoint --train-hashes results/p4/final_data_hashes_v1.json --out results/p4/disjoint_v1.json`), commit every `data/sealed/p4_ladder_v1__*/SEAL.json`.
3. Independent audit of D-046 to D-061 as a set, then ask Srijeet for the one explicit yes for `prereg-v1` (never create it without that).

## Open questions for Srijeet
1. Nothing blocking. Decisions D-052 to D-061 were taken under the delegation of 2026-11-16 and can be overturned before the tag.
2. The `prereg-v1` tag needs one explicit yes once the sealed sets exist.
3. CERN openlab 2027 (deadline 21 Jan 2027): answers saved outside the repo (in Srijeet's Documents folder); needs the bonafide certificate, grade cards and a reference letter.
4. Carried: D-019, second-mirror check, rotate the pasted Kaggle token; EMAIL-002 sent (follow up after 1-2 weeks if no reply).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p4-design-los-v2-half`, `lenser-p4-design-los-v2-full`: RUNNING (CPU, no GPU) -> `results/p4/`.
- `lenser-p3b-information-pyhalo`: COMPLETE, filed as the reproduction (`results/kaggle/p3b_information_pyhalo_v3/`).
- GPU quota: reserved for final training. Code bundle `srijeetbanerjee/lenser-src` at `561ff5f`.

## Verification status (last audit file, PASS/FAIL items outstanding)
- Every work package of P4 so far had an independent code check and its findings fixed (D-054, D-056, D-058, D-060, D-061). Not yet audited AS A SET: D-046 to D-061 (planned before the tag).
- `make test`: 427 passed, 1 skipped (one unexplained intermittent failure under load, see above).

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Nothing confirmatory before `prereg-v1`; do NOT create the tag without Srijeet's explicit yes.
- No code edits in the main checkout while a local run writes results (use a git worktree, as tonight).
- Heavy CPU work: Kaggle CPU or the Mac at moderate load (at most 4 of 10 cores); Kaggle GPU only for training.
- Never commit outputs of code later found flawed; discard and say so in the decision entry.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p4-design-los-v2-half
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p4-design-los-v2-full
```
