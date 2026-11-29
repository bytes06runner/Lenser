# HANDOFF
Updated: 2026-11-29 23:59 IST | Account: A | Phase: P6 (stages 1-2 done and audited; stage-3 proposal awaiting approval) | Last commit: see `git log -1`

## Done this session (29 Nov)
- **Fix-3/4 on the sealed v1 ladder:** `results/p6/predict_fixes_v1.json` (168 files hash-verified) and S5 `results/p6/s5_fix3_fix4_v1.json` (clean, 292b431).
- **Stage-2 GPU training complete, no cut:** M5 (5 seeds), K1 (F1, F2, F3, F4, R4a, 1 seed each), K2 (3 seeds); all clean at the `prereg-v2` commit. Results: `results/kaggle/p6_m5_v1/v1/`, `results/kaggle/p6_k1_v1/v1/<run>/`, `results/kaggle/p6_k2_v1/v1/`; models in `models/p6_stage2/<run>/models/` (gitignored, hashes in the manifest).
- **Frozen:** `models/FROZEN_MANIFEST_v2.json` (98cc80c; 18 model files incl. the fix-3 comparators; `gpu_cut_rule_applied: false`). Tag `models-frozen-v2` on f6d5c50 (D-153), pushed.
- **README rebuilt** from verified results only: `scripts/make_readme.py` (`make readme`), test `tests/test_readme.py`, two P5 figures in `docs/generated/figures/` (D-152).
- **D-152:** a second Kaggle account was offered and NOT used (Kaggle terms forbid more than one account). Not needed in the end: K2 finished inside the quota.
- `make test`: 755 passed, 2 skipped.

## In progress (exact files/functions, what is half-finished)
- Nothing running. Stage 2 is complete and audited: confirm results and statistics committed (2ab2ad9), audit `docs/audits/P6_audit.md` + re-check `P6_recheck.md` (all items resolved; claims C019-C029 PASS), post hoc diagnosis `docs/generated/P6_diagnosis.md` (D-155 as corrected by D-157).
- **Stage-3 proposal waiting for Srijeet's approval:** `docs/research/P6_stage3_plan.md` (D-158), literature `docs/research/P6_stage3_research.md`. No stage-3 code exists yet.

## Next 3 steps (concrete commands)
1. If Srijeet approves the stage-3 proposal: build in separate coding sessions (sources, dark-matter populations and multipoles, instrument bank, input and conditioning, recipe, abstention), each with tests and an independent code check; development only on v1/v2 and design data.
2. Then `docs/preregistration_v3.md`, independent review, render and seal the v3 ladder, leakage check, power and scripted GPU projection (Srijeet approves), tag `prereg-v3`.
3. Also pending for P6 itself: `docs/learning/P6_explained.md` §5 (stage-2 results in plain words from the PASS claims), glossary terms; then ask Srijeet to approve the P6 gate.

## Open questions for Srijeet
1. Plain-language explanations in `docs/decisions.md` were drafted at your request, not in your own words; read them before defending the plan.
2. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p6-m5-v1-s1`, `lenser-p6-k1-v1-s1`, `lenser-p6-k2-v1-s1` (GPU): COMPLETE 29 Nov; outputs as above. No GPU job pending.
- Weekly GPU quota nearly used up (resets about 5 Dec).

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/P6_prereg_v2_recheck.md`: blocking items fixed (D-151).
- `docs/audits/P6_audit_partial.md`: stage-1 fixes 1, 2, 5. C019-C022 UNCLEAR until the final P6 audit.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Never move or re-create any tag (`prereg-v2` on 8c1f705, `models-frozen-v2` on f6d5c50).
- The confirm run is evaluated once; results files are never overwritten. Anything not in the plan is post hoc.
- Do not edit code dirs in the clone while the run is in progress (fingerprint check marks it dirty).
- Mac: at most 4 workers, caffeinate, on power with the lid open (the lid was closed overnight 28-29 Nov and the Mac slept).

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
cat ~/Desktop/Lenser_runs/logs/p6_stats_run.out; tail -3 ~/Desktop/Lenser_runs/logs/p6_confirm_*.log
```
