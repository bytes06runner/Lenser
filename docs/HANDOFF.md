# HANDOFF
Updated: 2026-11-29 03:29 IST | Account: A | Phase: P6 in progress (stage-2 plan final and tagged `prereg-v2` on the commit that holds this file; next: GPU training) | Last commit: see `git log -1`

## Done this session (28-29 Nov)
- **v2 ladder complete:** all 25 rungs sealed and committed; every seal verifies. **Leakage:** `results/p6/stage2_leakage_v1.json` (clean; 22 groups pairwise disjoint; 21 v1 + 25 v2 seals verified).
- **Stage-2 data:** K2 (`results/p6/stage2_data_k2_v1.json`) and K1-real (`stage2_data_k1_real_v1.json`) rendered on the Mac, hash-verified. Uploaded as the private Kaggle datasets `srijeetbanerjee/lenser-p6-stage2-k2` (k2_train, k2_val; never k2_test) and `-k1-real` (k1_F4/R4a train/val), all files present at the right size.
- **Two independent reviews of the final plan** (`docs/audits/P6_prereg_v2_review.md`, `P6_prereg_v2_recheck.md`): every blocking item resolved (D-148, D-151). Plan final at `docs/preregistration_v2.md` (`docs/preregistration_v2_draft.md` is a pointer).
- **Development run (§9):** `results/p6/stage2_dev_v1.json` (clean, 41c9ef7; first attempt failed at the write, D-149). Statistics `results/p6/stage2_stats_dev_v2.json` (B = 20,000, all rules incl. D-151; holds the head-to-head pick read by `--pick`); `stage2_stats_dev_v1.json` (before D-151, same pick); power `results/p6/power_v2.json`; GPU projection `results/p6/gpu_estimate_v2.json` (approved, D-151).
- **Pre-flight (D-150):** stats/power run end to end on real-sized arrays (two write-time bugs fixed); the K1/K2 npz GPU path loaded the real files and trained 1 epoch on the Mac.
- `make test`: 752 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- Nothing half-finished in code. The fix-3/4 models are copied (hash-verified) into the run clone `~/Desktop/Lenser_runs/models/` for their sealed v1 evaluation, which may start now that `prereg-v2` exists.

## Next 3 steps (concrete commands)
1. GPU: set `PINNED_COMMIT` to the `prereg-v2` commit in `kaggle/jobs/p6_m5_v1_s1`, `p6_k1_v1_s1`, `p6_k2_v1_s1`; commit; rebuild the bundle (`git bundle create <dir>/lenser.bundle main --tags`, then `kaggle datasets version` of `srijeetbanerjee/lenser-src`, wait until the size matches); push M5 and K1 (`kaggle kernels push --accelerator NvidiaTeslaT4`), then K2 when one finishes (at most 2 at a time).
2. Mac (run clone, at the tag commit or later): `scripts/p6_predict_fixes.py configs/p4_ladder_v1.yaml data/cache/p6_fix_logits results/p6/predict_fixes_v1.json`, then `scripts/p6_s5.py --fixes fix3_augmentation fix4_dann ...` (same --predict/--training/--info args as the fix-1/2 run).
3. After training: `scripts/p6_freeze_v2.py --run <results> <models dir> ... --write`; commit; tag `models-frozen-v2` on a LATER commit. Then `scripts/p6_stage2_methods.py --ladder configs/p6_ladder_v2.yaml --stage confirm` (stage-1; `--models m5`; `--models fix3`), `scripts/p6_stage2_stats.py --methods ... --m5 ... --pick results/p6/stage2_stats_dev_v2.json --fix3 ... --out results/p6/stage2_stats_confirm_v1.json`, `scripts/p6_stage2_checks.py`; then the P6 audit.

## Open questions for Srijeet
1. Plain-language explanations in `docs/decisions.md` were drafted at your request, not in your own words; read them before defending the plan.
2. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p6-ladder-v2-gen-c/d/e` (CPU): COMPLETE; outputs in `data/cache/p6_ladder_v2_out/gen_*`, sealed sets moved to `data/sealed/`.
- `lenser-p6-fix3-aug-v1-s1` (GPU): COMPLETE 28 Nov; frozen (FIXES_MANIFEST, tag `fixes-frozen-v1`).
- Stage-2 GPU (`lenser-p6-m5-v1-s1`, `-k1-v1-s1`, `-k2-v1-s1`): not yet pushed; outputs to `results/kaggle/p6_<job>/` and `models/p6_stage2/<run name>/`.
- Code bundle `srijeetbanerjee/lenser-src`: must be refreshed to include `prereg-v2` before the GPU push.

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/P6_prereg_v2_recheck.md`: two blocking items, both fixed in D-151; nice-to-haves recorded there.
- P6 audit not yet run (end of phase).

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Never move or re-create any tag. `models-frozen-v2` goes on a commit strictly AFTER the one adding `models/FROZEN_MANIFEST_v2.json`, and after `prereg-v2`.
- No v2 image is shown to any method before `models-frozen-v2` (the seal API refuses).
- Do not edit code dirs in a folder while a run is in progress there (fingerprint check marks it dirty). Long Mac runs go in the clone `~/Desktop/Lenser_runs`.
- Kaggle: at most 2 GPU sessions; 12-hour limit; weekly quota (stage 2 needs about the projection in `gpu_estimate_v2.json`). Cut rule order: K1 first, then K2.
- Mac: at most 4 workers, caffeinate, on power with the lid open.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-m5-v1-s1
```
