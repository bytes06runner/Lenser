# HANDOFF
Updated: 2026-11-16 07:52 IST | Account: B | Phase: P3 done and audited (gate verdict for Srijeet, D-043) + P3b/P3c built + P4 DRAFT | Last commit: 7b6cdc9 (handoff commit follows)

## Done this session (overnight, Srijeet asleep; standing approval for Kaggle GPU jobs and downloads)
- **P3 complete:** simulator baselines and the v2 diagnostic pulled and verified; `docs/generated/P3_evidence.md` generated from all committed results. Gate (D-043): Kaggle-copy v1 ResNet-18 outside tolerance, explained post hoc by v2 (within tolerance); simulator ViT-Tiny outside tolerance on the HIGH side, not explained by a test. **Srijeet decides** whether to accept.
- **Independent P3 audit** `docs/audits/P3_audit.md`: 41 PASS / 8 FAIL / 6 UNCLEAR; every P3 number reproduced. All defects fixed or recorded (D-044), incl. **H1 (high): pyHalo host mass** now tied to the lens; affected runs superseded and re-queued as v2.
- **Information limit (U2/U3):** oracle, linearised and non-linear refit S/N for the P3 test split (`results/p3/information_v1.json`); descriptive join with the trained models (`results/p3/snr_join_v1.json`, figures). Pattern: vortex predictions are near-perfect where the robust signal is weakest (ring-size shortcut, H2). **Predictions P-1..P-5 committed before any shifted evaluation** (`docs/research/P3_predictions_before_P4.md`). Prior work positioned (D-037): sensitivity functions exist; our use as a classifier yardstick is the gap.
- **P3b:** U4 pyHalo populations (D-039, D-044), U5 instrument settings + resampling to the R0 grid, U6 COSMOS sources (downloaded, MD5-verified, inventoried, disjoint galaxy pools, measured smooth twins; D-042, D-044), licences scripted.
- **P4 prep:** sample sizes per class and pooled (`results/p4/power_v2.json`), GPU estimate for the proposed final run (`results/p4/gpu_estimate_v1.json`: close to one week of quota), **pre-registration DRAFT** `docs/preregistration.md` (not frozen; open items §10).
- Docs: decisions D-037 to D-044, learning note `docs/learning/P3_information_limit_explained.md`, glossary, claims C011-C014, data cards, README and master-plan statuses. Tests: 314 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- **Focused re-check** `docs/audits/P3_recheck.md` (24/2/3) → fixes in **D-046**. Most important: D-044's pyHalo host-mass fix was itself wrong; the host is now the SIS M200 of each lens (`sis_host_log_m200`). Every pyHalo result made before commit `0a6b553` is superseded.
- Kaggle `lenser-p3b-information-pyhalo` **version 3** (config `p3b_information_pyhalo_v3`, the corrected run, pinned `0a6b553`): RUNNING since 07:49 IST. Version 2 took about 3.2 hours of computing; v3 has more subhaloes per lens, so expect roughly 4-6 hours (no checkpointing: the result is written at the end; the Kaggle session limit is 12 hours). Superseded v2 result committed for the record (labelled).
- Kaggle `lenser-p4-design-severities-v3` (R0/F1/F2/F3 valid, F5 superseded): RUNNING since 06:02 IST. When it ends, its output must be saved and `kaggle/jobs/p4_design_severities_v4` pushed (kernel `lenser-p4-design-severities-v4`, pinned `0a6b553`). A Mac loop in Account B's session does this automatically while that session is open; if the session is closed, do it by hand: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p4-design-severities-v3 -p <scratch>` then `uvx --with six kaggle kernels push -p kaggle/jobs/p4_design_severities_v4 --accelerator NvidiaTeslaT4`.

## Next 3 steps (concrete commands)
1. Pull results when COMPLETE (`uvx --with six kaggle kernels output srijeetbanerjee/<kernel> -p <scratch>`) and commit with clean provenance: design v3 → `results/p4/p4_design_severities_v3.json` (labelled partly superseded by the report), pyHalo v3 → `results/p3b/p3b_information_pyhalo_v3.json`, design v4 → `results/p4/p4_design_severities_v4.json`. The v2 pyHalo output may be committed for the record (the report labels it superseded). Then `.venv/bin/python scripts/p3b_report.py` and commit.
2. Close the pre-registration's §10 items with Srijeet (recipe, severities from the design results, test size, real-galaxy nuisance set, Holm family, U11, GPU budget), then: generate sealed test sets → commit SEAL.json → tag `prereg-v1` → train final models → `models-frozen-v1` (rules 2, 3).
3. Short focused re-check of the D-044 fixes (H1, M1-M3) by an independent reviewer before the tag.

## Open questions for Srijeet
1. P3 gate (D-043): accept the explanation for the simulator ViT comparison, require a further check, or amend the comparison?
2. Pre-registration draft §10 (six items) and the GPU budget for the final models (about one week of quota).
3. Carried: D-019 (P1 approval), second-mirror check, EMAIL-001/002 timing, rotate the pasted Kaggle token.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p3-baselines-sim`, `lenser-p3-baselines-kaggle-v2`: COMPLETE, committed.
- `lenser-p3b-information-pyhalo`: v1 RUNNING (superseded); v2 to replace it → `results/p3b/`.
- `lenser-p4-design-severities`: RUNNING → `results/p4/`; `lenser-p4-design-severities-v2`: queued by the Mac loop.
- Code bundle `srijeetbanerjee/lenser-src`: refreshed at the v2 pin commit.

## Verification status (last audit file, PASS/FAIL items outstanding)
- P3: `docs/audits/P3_audit.md` (commit `80f1654`); fixes in D-044, not yet re-audited.
- `make test`: 327 passed, 1 skipped. Re-check: `docs/audits/P3_recheck.md`; its fixes (D-046) not yet re-audited.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Nothing confirmatory before `prereg-v1`; do NOT create the tag without Srijeet's approval.
- Results refuse a dirty tree: never leave uncommitted edits while a local run is writing results.
- pyHalo pinned at 1.4.6 (D-039); host mass now defaults to the lens (D-044) — any pyHalo result made before that commit is superseded.
- The MacBook Air throttles under long parallel runs; heavy work goes to Kaggle.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3b-information-pyhalo
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p4-design-severities
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p4-design-severities-v2
```
