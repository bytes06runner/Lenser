# HANDOFF
Updated: 2026-11-28 11:38 IST | Account: A | Phase: P6 in progress (fix 3 on Kaggle GPU; last stage-2 renders running; all stage-2 analysis code committed) | Last commit: see `git log -1`

## Done this session (23 Nov; P5 approved by Srijeet: "Approve, start P6"; GPU approved: "Okay, go ahead, use the GPU and keep continuing.")
- **Amendment A5** (tag `prereg-v1-a5`): S5 uses 10,000 resamples; fix-3/4 models frozen in `models/FIXES_MANIFEST.json` + tag `fixes-frozen-v1` before any sealed evaluation (D-117).
- **Fixes 1 and 2:** `results/p6/s5_fix1_fix2_v1.json` (clean). Not yet read into claims (P6 audit).
- **Fix 5:** `results/p6/val_shift_predict_v1.json`, `fix5_fit_v1.json`, `s5_fix5_v1.json` (all clean). Binding reading rules in D-122: it helps on F1/F2 and makes the ensembles worse on F3-F6 (T at R0 conditions is below 1).
- **Fix data:** DANN target and val_shift rendered on the Mac, every hash matches the record, DANN galaxies disjoint from all sealed galaxies (`results/p6/fix_data_render_v1.json`, D-119, D-121).
- **Fix-3/4 GPU code:** `lenser.dann`, `prepare_sim` extensions, configs `p6_fix3_aug_v1.yaml` / `p6_fix4_dann_v1.yaml`, jobs and launchers pinned to `8e7a8db` (D-120). Independent code review before launch: `docs/audits/P6_gpu_code_review.md` (no blockers; fixes applied).
- **Freeze/evaluation code for fixes 3-4 ready** (D-124): `scripts/p6_freeze_fixes.py`, `lenser.seal.require_fix_models / open_sealed_set_for_fixes / fix_model_path`, `scripts/p6_predict_fixes.py`, S5 for fixes 3-4 in `scripts/p6_s5.py` with same-seed baselines.
- `make test`: 646 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- **Kaggle GPU:** `lenser-p6-fix3-aug-v1-s1` (stage-1 fix 3, pinned 8e7a8db), started 28 Nov, about 6 h. When it is COMPLETE:
  1. Download its output, commit `results.json` under `results/kaggle/p6_fix3_aug_v1/v1/`, and copy `models/` to `models/p6_fix3/models/`.
  2. `scripts/p6_freeze_fixes.py --fix3 ... models/p6_fix3 --fix4 results/kaggle/p6_fix4_dann_v1/v1/results.json models/p6_fix4 --write`. Commit, then tag `fixes-frozen-v1` on a LATER commit and push it.
  3. ONLY AFTER `prereg-v2` exists (D-146): `scripts/p6_predict_fixes.py`, then `scripts/p6_s5.py --fixes fix3_augmentation fix4_dann --fix-predict ...`.
- **Mac queue 3** (`~/Desktop/Lenser_runs/logs/mac_queue3.sh`, started with nohup so it survives a session ending; output in `logs/mac_queue3.out`) in the frozen clone `~/Desktop/Lenser_runs` (log in its `logs/`, results in its `results/p6/`), in order:
  1. K2 render (stored);
  2. clone updated to origin/main;
  3. K1-real render (stored);
  5. the §9 dev run (`results/p6/stage2_dev_v1.json`).

  Afterwards copy the results, records, SEAL.json files and sealed data back to the main folder (hard links), verify, and commit.
- **Kaggle CPU `lenser-p6-stage2-render-k1` v2:** not used (it will time out; the Mac renders K1-real).
- **v2 ladder:** 22 of 25 rungs sealed and committed (D-142). The last three run on Kaggle CPU (D-145): `lenser-p6-ladder-v2-gen-c` (F5_pyhalo_0.1), `-gen-d` (F6_los_0.5), `-gen-e` (F6_los_1; version 2 after a transient colossus cache error). Download each output, move the sealed sets to `data/sealed/`, verify, and commit the SEAL.json and results files.

## Next 3 steps (concrete commands)
1. After the queue:
   - `scripts/p6_stage2_leakage.py results/p6/stage2_leakage_v1.json`;
   - `scripts/p6_stage2_stats.py --methods results/p6/stage2_dev_v1.json --out results/p6/stage2_stats_dev_v1.json --n-boot 2000`;
   - `scripts/p6_power_v2.py results/p6/stage2_stats_dev_v1.json results/p6/power_v2.json`;
   - the head-to-head pick is written by the stats script into `stage2_stats_dev_v1.json` (`head_to_head_pick`, D-146).

   Then commit everything.
2. Upload the stored K1-real and K2 npz files as the private datasets `srijeetbanerjee/lenser-p6-stage2-k1-real` and `-k2` (zip folder mode). Finalise `docs/preregistration_v2_draft.md`: rename it to `docs/preregistration_v2.md`, fill in §8 and §9, and run a second independent review. Then tag `prereg-v2` and push it.
3. GPU, after the tag: pin and push `kaggle/jobs/p6_m5_v1_s1`, `p6_k1_v1_s1` and `p6_k2_v1_s1` (at most 2 at a time). Then `scripts/p6_freeze_v2.py --run ... --write` (adds the fix-3 comparator), commit, tag `models-frozen-v2` on a later commit. Then `scripts/p6_stage2_methods.py --stage confirm` (stage-1, `--models m5`, `--models fix3`), `scripts/p6_stage2_stats.py --m5 ... --pick results/p6/stage2_stats_dev_v1.json --fix3 ...`, `scripts/p6_stage2_checks.py`, and the final P6 audit.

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
