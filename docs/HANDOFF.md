# HANDOFF
Updated: 2026-11-23 22:14 IST | Account: A | Phase: P6 in progress (fixes 1, 2, 5 complete; fix 4 training on Kaggle GPU; fix 3 waits for the weekly GPU quota reset) | Last commit: see `git log -1`

## Done this session (23 Nov; P5 approved by Srijeet: "Approve, start P6"; GPU approved: "Okay, go ahead, use the GPU and keep continuing.")
- **Amendment A5** (tag `prereg-v1-a5`): S5 uses 10,000 resamples; fix-3/4 models frozen in `models/FIXES_MANIFEST.json` + tag `fixes-frozen-v1` before any sealed evaluation (D-117).
- **Fixes 1 and 2:** `results/p6/s5_fix1_fix2_v1.json` (clean). Not yet read into claims (P6 audit).
- **Fix 5:** `results/p6/val_shift_predict_v1.json`, `fix5_fit_v1.json`, `s5_fix5_v1.json` (all clean). Binding reading rules in D-122: it helps on F1/F2 and makes the ensembles worse on F3-F6 (T at R0 conditions is below 1).
- **Fix data:** DANN target and val_shift rendered on the Mac, every hash matches the record, DANN galaxies disjoint from all sealed galaxies (`results/p6/fix_data_render_v1.json`, D-119, D-121).
- **Fix-3/4 GPU code:** `lenser.dann`, `prepare_sim` extensions, configs `p6_fix3_aug_v1.yaml` / `p6_fix4_dann_v1.yaml`, jobs and launchers pinned to `8e7a8db` (D-120). Independent code review before launch: `docs/audits/P6_gpu_code_review.md` (no blockers; fixes applied).
- **Freeze/evaluation code for fixes 3-4 ready** (D-124): `scripts/p6_freeze_fixes.py`, `lenser.seal.require_fix_models / open_sealed_set_for_fixes / fix_model_path`, `scripts/p6_predict_fixes.py`, S5 for fixes 3-4 in `scripts/p6_s5.py` with same-seed baselines.
- `make test`: 646 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- **Kaggle `srijeetbanerjee/lenser-p6-fix4-dann-v1-s1`** (GPU) RUNNING since 21:26 IST 23 Nov, from `8e7a8db`. Only about 6.5 h of weekly GPU quota were left at 22:05 (Srijeet's report), against about 7.5 h estimated: seeds 0 and 1 should finish (about 00:15 and 02:45 IST), seed 2 is likely cut off by the quota (D-123).
- **Fix 3:** its queued Kaggle kernel was deleted on Srijeet's yes (it would have halved the quota for both). Re-push `kaggle/jobs/p6_fix3_aug_v1_s1` after the quota resets.

## Next 3 steps (concrete commands)
1. When fix 4 stops: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p6-fix4-dann-v1-s1 -p data/cache/p6_fix4/v1` and inspect the checkpoints. If seed 2 is missing: zip the output folder into a private dataset (keep the folder), add it to the kernel's `dataset_sources` and push again after the reset. **Keep PINNED_COMMIT 8e7a8db** (the chunk stamp includes the commit, so a new commit would not restore the finished seeds).
2. After the reset: push `kaggle/jobs/p6_fix3_aug_v1_s1` (also pinned to 8e7a8db; the lenser-src bundle already contains it). Run at most 2 GPU sessions at once.
3. Then: copy each run's `models/` under `models/p6_fix3/` and `models/p6_fix4/`, run `scripts/p6_freeze_fixes.py --fix3 ... --fix4 ... --write`, commit, tag `fixes-frozen-v1` on a LATER commit and push it, run `scripts/p6_predict_fixes.py`, then `scripts/p6_s5.py --fixes fix3_augmentation fix4_dann --fix-predict ...`. Then the P6 audit, claims, learning note, glossary.

## Open questions for Srijeet
1. When does the Kaggle GPU quota reset (shown on the Kaggle quota page)?
2. Plain-language explanations in `docs/decisions.md` were drafted at your request, not in your own words; read them before defending the plan.
3. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p6-fix4-dann-v1-s1` (GPU): RUNNING (see above); attaches `srijeetbanerjee/lenser-src` and `srijeetbanerjee/lenser-p6-dann-target` (the DANN target, file SHA-256 in `results/p6/fix_data_render_v1.json`).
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
