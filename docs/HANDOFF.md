# HANDOFF
Updated: 2026-11-24 11:38 IST | Account: A | Phase: P6 in progress (fixes 1, 2, 5 complete and audited; fix 4 trained; fix 3 waits for the Kaggle weekly GPU reset, Srijeet's choice) | Last commit: see `git log -1`

## Done this session (23 Nov; P5 approved by Srijeet: "Approve, start P6"; GPU approved: "Okay, go ahead, use the GPU and keep continuing.")
- **Amendment A5** (tag `prereg-v1-a5`): S5 uses 10,000 resamples; fix-3/4 models frozen in `models/FIXES_MANIFEST.json` + tag `fixes-frozen-v1` before any sealed evaluation (D-117).
- **Fixes 1 and 2:** `results/p6/s5_fix1_fix2_v1.json` (clean). Not yet read into claims (P6 audit).
- **Fix 5:** `results/p6/val_shift_predict_v1.json`, `fix5_fit_v1.json`, `s5_fix5_v1.json` (all clean). Binding reading rules in D-122: it helps on F1/F2 and makes the ensembles worse on F3-F6 (T at R0 conditions is below 1).
- **Fix data:** DANN target and val_shift rendered on the Mac, every hash matches the record, DANN galaxies disjoint from all sealed galaxies (`results/p6/fix_data_render_v1.json`, D-119, D-121).
- **Fix-3/4 GPU code:** `lenser.dann`, `prepare_sim` extensions, configs `p6_fix3_aug_v1.yaml` / `p6_fix4_dann_v1.yaml`, jobs and launchers pinned to `8e7a8db` (D-120). Independent code review before launch: `docs/audits/P6_gpu_code_review.md` (no blockers; fixes applied).
- **Freeze/evaluation code for fixes 3-4 ready** (D-124): `scripts/p6_freeze_fixes.py`, `lenser.seal.require_fix_models / open_sealed_set_for_fixes / fix_model_path`, `scripts/p6_predict_fixes.py`, S5 for fixes 3-4 in `scripts/p6_s5.py` with same-seed baselines.
- `make test`: 646 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- Nothing running. **Fix 4 is trained** (3 seeds, clean): `results/kaggle/p6_fix4_dann_v1/v1/results.json`; weights in `models/p6_fix4/models/` (gitignored; full kernel output in `data/cache/p6_fix4/v1/`). Not frozen yet (A5 freezes fixes 3 and 4 together).
- **Fix 3 not trained:** Kaggle GPU quota is 0 until the weekly reset. Srijeet chose to wait for it (D-125, D-126). Colab and the Mac were ruled out (D-125).
- Partial P6 audit done: `docs/audits/P6_audit_partial.md` (no FAIL; corrections in D-126). Claims C019-C021 (fixes 1, 2, 5) PASS.

## Next 3 steps (concrete commands)
1. After the reset: `uvx --with six kaggle kernels push -p kaggle/jobs/p6_fix3_aug_v1_s1` (pinned to 8e7a8db, unchanged; the `lenser-src` bundle already contains it). It takes about 6 h on one T4. Then `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p6-fix3-aug-v1-s1 -p data/cache/p6_fix3/v1`, commit its `results.json` under `results/kaggle/p6_fix3_aug_v1/v1/`, and copy its `models/` to `models/p6_fix3/models/`.
2. `python scripts/p6_freeze_fixes.py --fix3 results/kaggle/p6_fix3_aug_v1/v1/results.json models/p6_fix3 --fix4 results/kaggle/p6_fix4_dann_v1/v1/results.json models/p6_fix4 --write`; commit `models/FIXES_MANIFEST.json`. Then, on a LATER commit, `git tag fixes-frozen-v1` and push it. Then `python scripts/p6_predict_fixes.py configs/p4_ladder_v1.yaml data/cache/p6_fix_logits results/p6/predict_fixes_v1.json`.
3. `python scripts/p6_s5.py --predict results/p5/predict_v1.json --training results/kaggle/p4_final_v1/v1/p4_final_models_v1/results.json --info <the six info files, as for fix 5> --fixes fix3_augmentation fix4_dann --fix-predict results/p6/predict_fixes_v1.json --out results/p6/s5_fix3_fix4_v1.json`. Then the final P6 audit, claims, `docs/learning/P6_explained.md`, and P6 approval. P7 starts only after that approval.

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
