# HANDOFF
Updated: 2026-11-24 16:49 IST | Account: A | Phase: P6 in progress (stage 2 being built; stage-1 fix 3 waits for the Kaggle GPU reset) | Last commit: see `git log -1`

## Done this session (23 Nov; P5 approved by Srijeet: "Approve, start P6"; GPU approved: "Okay, go ahead, use the GPU and keep continuing.")
- **Amendment A5** (tag `prereg-v1-a5`): S5 uses 10,000 resamples; fix-3/4 models frozen in `models/FIXES_MANIFEST.json` + tag `fixes-frozen-v1` before any sealed evaluation (D-117).
- **Fixes 1 and 2:** `results/p6/s5_fix1_fix2_v1.json` (clean). Not yet read into claims (P6 audit).
- **Fix 5:** `results/p6/val_shift_predict_v1.json`, `fix5_fit_v1.json`, `s5_fix5_v1.json` (all clean). Binding reading rules in D-122: it helps on F1/F2 and makes the ensembles worse on F3-F6 (T at R0 conditions is below 1).
- **Fix data:** DANN target and val_shift rendered on the Mac, every hash matches the record, DANN galaxies disjoint from all sealed galaxies (`results/p6/fix_data_render_v1.json`, D-119, D-121).
- **Fix-3/4 GPU code:** `lenser.dann`, `prepare_sim` extensions, configs `p6_fix3_aug_v1.yaml` / `p6_fix4_dann_v1.yaml`, jobs and launchers pinned to `8e7a8db` (D-120). Independent code review before launch: `docs/audits/P6_gpu_code_review.md` (no blockers; fixes applied).
- **Freeze/evaluation code for fixes 3-4 ready** (D-124): `scripts/p6_freeze_fixes.py`, `lenser.seal.require_fix_models / open_sealed_set_for_fixes / fix_model_path`, `scripts/p6_predict_fixes.py`, S5 for fixes 3-4 in `scripts/p6_s5.py` with same-seed baselines.
- `make test`: 646 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- **Mac:** `scripts/p6_stage2_methods.py --stage dev` on the v1 development ladder, writing `results/p6/stage2_dev_v1.json` (log `logs/p6_stage2_dev_v1.log`, about 2.5 h). Do NOT edit code dirs while it runs: its fingerprint check would mark it dirty.
- **Kaggle CPU** (no GPU quota), all pinned to 0897d0f:
  - `lenser-p6-stage2-render-k1` (K1 F4 and R4a sets);
  - `lenser-p6-stage2-render-k2` (K2 pyHalo sets);
  - `lenser-p6-ladder-v2-gen-a` and `-gen-b` (the v2 ladder).

  When they finish:
  1. `uvx --with six kaggle kernels output srijeetbanerjee/<kernel> -p data/cache/<kernel>/v1`.
  2. Commit the hash records (`stage2/*.json`) under `results/p6/`.
  3. Copy the sealed v2 sets to `data/sealed/p6_ladder_v2__*`, commit their SEAL.json files and the ladder results files, and verify the seals.
- Stage-2 code done so far: D-134 to D-138 (library, splits, configs, design numbers, data script, seal checks, methods script, CPU jobs).

## Next 3 steps (concrete commands)
1. After the dev run: commit `results/p6/stage2_dev_v1.json` (plan §9). Then write the power analysis (`results/p6/power_v2.json`), the stage-2 statistics script, and the GPU job configs:
   - M5: run_job with `sim.conditions` from `configs/p6_stage2_v1.yaml`, expected hashes `results/p6/stage2_data_mac_hashes_v1.json`;
   - K1 and K2: train from the CPU jobs' npz outputs, hash-checked.
2. Leakage check of all stage-2 sets against all stage-1 sets and the v2 ladder (content hash and galaxy id). Then a final draft and a second independent review. Then tag `prereg-v2` and push it.
3. After the GPU reset: stage-1 fix 3 (unchanged launcher, pinned 8e7a8db), then M5, K1 and K2. Then `models-frozen-v2` and `fixes-frozen-v1`, the evaluations, and the final P6 audit.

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
