# HANDOFF
Updated: 2026-11-16 02:52 IST | Account: B | Phase: P3 (finishing) + P3b/P3c built + P4 draft | Last commit: 28fb1ee (handoff commit follows)

## Done this session (overnight, Srijeet asleep; standing approval to run Kaggle GPU jobs and downloads)
- **Simulator baselines pulled and verified** (`results/kaggle/p3_baselines_sim/20261116-0235_18ba9ca/`; all 12 weight/logits files match their SHA-256; files kept in gitignored `models/p3/p3_baselines_sim_v1/`). ViT-Tiny comparison OUTSIDE TOLERANCE on the high side (D-040); every run peaked in its last epochs (under-training).
- **v4 literature search** for the information limit (D-037): sensitivity functions are established; Fisher degeneracy work exists (`adam2026`, `hezaveh2012`); our contribution is the use as a yardstick for classifier calibration/abstention. 85 bib entries verified online (one unverifiable entry dropped). Note: `docs/research/P3_information_limit_prior_work.md`.
- **U3 done (P3c):** `lenser.information` (linear projection + non-linear refit, toy-tested); simulator split into `draw`/`render` (bit-identical); results for the P3 test split, two variants (`results/p3/information_v1.json`, D-038).
- **Descriptive join** of information measures and test predictions (`results/p3/snr_join_v1.json`, figures `docs/generated/figures/`). Pattern: CDM confidence tracks the refit S/N; the vortex class is predicted near-perfectly exactly where its refit S/N is lowest (ring-size shortcut, H2). **Predictions P-1..P-5 committed before any shifted evaluation**: `docs/research/P3_predictions_before_P4.md`.
- **P3b:** U4 pyHalo CDM populations (D-039, extra `halo`, pyHalo 1.4.6), U5 instrument-derived settings (D-038), U6 real COSMOS galaxies with Sérsic twins and disjoint galaxy pools (D-042); licences scripted (`results/p3b/source_licences_v1.json`).
- **P4 prep:** sample sizes by script (`results/p4/power_v1.json`); **pre-registration DRAFT** `docs/preregistration.md` (NOT frozen, no tag; open items in its §10).
- Decisions D-037 to D-042. Tests: 300 passed, 2 skipped.

## In progress (exact files/functions, what is half-finished)
- Kaggle `lenser-p3-baselines-kaggle-v2` (post-hoc diagnostic, D-033): RUNNING since about 00:45 IST.
- Kaggle `lenser-p3b-information-pyhalo` (D-041; C2 premise; pinned `9731527`): RUNNING since about 02:44 IST; estimate 1-1.5 h.
- Kaggle `lenser-p4-design-severities` (pinned at the commit before `28fb1ee`; configs/p4_design_severities_v1.yaml): NOT yet started (2-session limit); a background loop on the Mac retries the push every 2 minutes. If it is not running, push it: `uvx --with six kaggle kernels push -p kaggle/jobs/p4_design_severities --accelerator NvidiaTeslaT4`.
- COSMOS 23.5 sample downloading into `data/raw/cosmos_real_galaxy/` (4.4 GB). After it arrives: extract into its own folder, write a manifest + selection counts with a committed script (like `scripts/p2_inventory.py`).
- `scripts/p3_report.py` already has sections for v2, oracle, information and join; it needs the v2 results before `docs/generated/P3_evidence.md` can be generated.

## Next 3 steps (concrete commands)
1. When v2 is COMPLETE: pull (`uvx --with six kaggle kernels output srijeetbanerjee/lenser-p3-baselines-kaggle-v2 -p <scratch>`), verify hashes, copy `results.json` to `results/kaggle/p3_baselines_kaggle_v2/<YYYYMMDD-HHMM>_e98efc9/p3_baselines_kaggle_v2/`, files to `models/p3/p3_baselines_kaggle_v2/`, commit; run `.venv/bin/python scripts/p3_report.py`; write the P3 gate verdict (v1 and simulator comparisons outside tolerance: explained or not); then the P3 audit.
2. Pull the pyHalo information job (copy `p3b_information_pyhalo_v1.json` to `results/p3b/`) and the design-severities job (to `results/p4/`); add both to a report page (script, not by hand).
3. Choose the U1 final training recipe from v2 and the under-training evidence; close the pre-registration's open items with Srijeet.

## Open questions for Srijeet
1. Review the pre-registration DRAFT (`docs/preregistration.md` §10: recipe, severities, test size, real-galaxy nuisance set, Holm family, U11).
2. D-019 (P1 approval); second-mirror check; EMAIL-001/002 timing; rotate the pasted Kaggle token (carried).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p3-baselines-sim`: COMPLETE, committed.
- `lenser-p3-baselines-kaggle-v2`: RUNNING → `results/kaggle/p3_baselines_kaggle_v2/<run_id>/`.
- `lenser-p3b-information-pyhalo`: RUNNING → `results/p3b/p3b_information_pyhalo_v1.json`.
- `lenser-p4-design-severities`: waiting for a slot → `results/p4/p4_design_severities_v1.json`.
- Code bundle `srijeetbanerjee/lenser-src`: main at `28fb1ee`. Limit: 2 GPU sessions; a third push is REJECTED, not queued.

## Verification status (last audit file, PASS/FAIL items outstanding)
- P2 closed. P3: no audit yet. Gate: Kaggle-copy v1 ResNet-18 outside tolerance (below; v2 pending); simulator ViT outside tolerance (above).
- `make test`: 300 passed, 2 skipped.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Nothing confirmatory before `prereg-v1`. Do NOT create the tag without Srijeet's approval of the draft.
- Results files refuse a dirty tree: commit before long local runs finish; never leave uncommitted edits while one runs.
- The MacBook Air throttles: the U3 run took about an hour locally; put runs of that size on Kaggle.
- pyHalo is pinned at 1.4.6 because newer releases need a newer lenstronomy than our pin (D-039).
- `lenser.information` refuses real-galaxy sources with the Sérsic nuisance set by design (D-042).

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3-baselines-kaggle-v2
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3b-information-pyhalo
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p4-design-severities
```
