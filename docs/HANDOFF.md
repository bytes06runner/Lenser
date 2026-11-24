# HANDOFF
Updated: 2026-11-24 15:46 IST | Account: A | Phase: P6 in progress (stage-1 fixes 1, 2, 5 done and re-read post hoc; fix 4 trained; fix 3 waits for the Kaggle GPU reset; stage 2 decided, draft v0.2 reviewed, not tagged) | Last commit: see `git log -1`

## Done this session (23 Nov; P5 approved by Srijeet: "Approve, start P6"; GPU approved: "Okay, go ahead, use the GPU and keep continuing.")
- **Amendment A5** (tag `prereg-v1-a5`): S5 uses 10,000 resamples; fix-3/4 models frozen in `models/FIXES_MANIFEST.json` + tag `fixes-frozen-v1` before any sealed evaluation (D-117).
- **Fixes 1 and 2:** `results/p6/s5_fix1_fix2_v1.json` (clean). Not yet read into claims (P6 audit).
- **Fix 5:** `results/p6/val_shift_predict_v1.json`, `fix5_fit_v1.json`, `s5_fix5_v1.json` (all clean). Binding reading rules in D-122: it helps on F1/F2 and makes the ensembles worse on F3-F6 (T at R0 conditions is below 1).
- **Fix data:** DANN target and val_shift rendered on the Mac, every hash matches the record, DANN galaxies disjoint from all sealed galaxies (`results/p6/fix_data_render_v1.json`, D-119, D-121).
- **Fix-3/4 GPU code:** `lenser.dann`, `prepare_sim` extensions, configs `p6_fix3_aug_v1.yaml` / `p6_fix4_dann_v1.yaml`, jobs and launchers pinned to `8e7a8db` (D-120). Independent code review before launch: `docs/audits/P6_gpu_code_review.md` (no blockers; fixes applied).
- **Freeze/evaluation code for fixes 3-4 ready** (D-124): `scripts/p6_freeze_fixes.py`, `lenser.seal.require_fix_models / open_sealed_set_for_fixes / fix_model_path`, `scripts/p6_predict_fixes.py`, S5 for fixes 3-4 in `scripts/p6_s5.py` with same-seed baselines.
- `make test`: 646 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- Nothing running. Since the last handoff (24 Nov):
  - D-127: research on the fixes; stage 2 decided.
  - D-128: stage-1 post-hoc re-reading (`results/p6/posthoc_v1.json`). Headline (C022): the ensembles' Brier is at or above a uniform guess on nearly every shifted rung.
  - D-129/D-130: feature-space and pixel diagnostics (`results/p6/features_v1.json`). Realistic-CDM images lie nearest the no_sub class; the ResNets' relative Mahalanobis score flags their errors; the instrument rungs show a contrast mismatch.
  - D-131/D-132: the DANN probe (`results/p6/dann_probe_v1.json`). DANN fooled its own head, but its features stay fully separable.
  - D-133: an independent review of the stage-2 draft, and draft v0.2 (`docs/preregistration_v2_draft.md`).
- Claims C019-C022 are UNCLEAR until the final P6 audit re-checks `results/p6/posthoc_v1.json`.

## Next 3 steps (concrete commands)
1. **Stage-2 code**, each piece with tests:
   - M1 (Mahalanobis abstention), M2 (last-layer Laplace), M4 (calibrate then pool), M3 (descriptive);
   - the source-amplitude condition key in `lenser.sim.deeplense_like` (`CONDITION_KEYS`, `with_conditions`);
   - the novel rungs N1/N2 and the control rungs C1/C2 (design-split scripts);
   - the v2 seal API (`prereg-v2`, `models-frozen-v2`);
   - `results/p6/power_v2.json`;
   - the development results of M1-M4 on v1 (§9).

   Then a second independent review of the final draft.
2. **Data:** register the stage-2 splits (base seed 20261301) and render and hash the M5/K1/K2/val_shift training sets and the v2 ladder (CPU: Mac or Kaggle CPU). Seal v2 and run the leakage checks. Then tag `prereg-v2`.
3. **GPU, after the reset:** stage-1 fix 3 (`kaggle/jobs/p6_fix3_aug_v1_s1`, pinned 8e7a8db, unchanged), then M5, K1 and K2. Then freeze (`fixes-frozen-v1` for fixes 3-4; `models-frozen-v2` for stage 2) and evaluate. The commands for fix 3 are in git history of this file (handoff 633f627).

## Open questions for Srijeet
1. When does the Kaggle GPU quota reset (shown on the Kaggle quota page)? Fix 3 starts then.
2. Plain-language explanations in `docs/decisions.md` were drafted at your request, not in your own words; read them before defending the plan.
3. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p6-fix4-dann-v1-s1` (GPU): COMPLETE 24 Nov, all 3 seeds; output downloaded to `data/cache/p6_fix4/v1/`; attaches `srijeetbanerjee/lenser-src` and `srijeetbanerjee/lenser-p6-dann-target` (the DANN target, file SHA-256 in `results/p6/fix_data_render_v1.json`).
- `lenser-p6-fix3-aug-v1-s1` (GPU): deleted while queued, never ran; to be pushed again after the reset.
- Code bundle `srijeetbanerjee/lenser-src`: main at `0104192` with all tags (contains the pinned `8e7a8db`).
- Earlier jobs (P4/P5): all complete; see git history of this file.

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/P6_gpu_code_review.md`: no blockers; S1, S2 and nits fixed (N6 accepted, N7 noted).
- `docs/audits/P5_audit.md` + `P5_recheck.md`: closed. P6 audit not yet run (end of phase).

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Never move or re-create any tag. Commit `models/FIXES_MANIFEST.json` first, then put `fixes-frozen-v1` on a LATER commit (A5; `require_fix_models` checks it is strictly after `models-frozen-v1`).
- No sealed set may be shown to a fix-3/4 model before `fixes-frozen-v1` exists (A5).
- Do not edit code dirs while a Mac run is in progress (its fingerprint check marks it dirty).
- Kaggle: at most 2 GPU sessions; 12-hour limit; GPU quota is weekly and was nearly used up on 23 Nov.
- Mac: at most 4 workers, caffeinate, on power with the lid open.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-fix4-dann-v1-s1
```
