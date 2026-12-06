# HANDOFF
Updated: 2026-12-06 09:55 IST | Account: A | Phase: P6 stage 3 (M7 build; development data only; no prereg-v3 yet) | Last commit: see `git log -1`

## Done this session (5 Dec)
- Stage 3 approved (D-159). Method decided after research round 2 (D-160). Painter (D-161, foreground map in amendment 2), training design and GPU job (D-162), independent code review fixes applied.
- Train bank v2 complete on 4 Kaggle CPU sessions; foreground banks built on the Mac and uploaded in `srijeetbanerjee/lenser-s3-inputs`.
- First GPU sessions exposed two bugs, both fixed and tested (D-162 "First GPU teacher session"): float64 SIE for needle lenses (89947c8), and bank folders behind symlinks on Python 3.13 (f845e01).
- **Teacher seed 0 complete** (pinned 89947c8): `results/kaggle/p6_s3_m7_teacher/v1/s3train/teacher_s0/results.json` (no skipped steps, `passes_ece_bound` true). The weights `teacher.pt` are gitignored; the students read them from the teacher kernel's output.
- Timing run dropped: the teacher measured the speed (D-162 "Teacher result and GPU-hour projection"). Srijeet gave blanket approval for the stage-3 GPU runs.
- Painter accuracy with line-of-sight haloes and the foreground map committed (`results/p6/s3_paint_accuracy_los_v2.json`).

## In progress (exact files/functions, what is half-finished)
- **Kaggle GPU:** `lenser-p6-s3-m7-pilot5k` and `-pilot15k` (pinned 89947c8) RUNNING since about 03:50 IST on 6 Dec. A student step is more than twice as slow as a teacher step, so both stop at the 11 h limit (about 14:50 IST) with a checkpoint, before the end of the schedule. The weekly GPU quota is then nearly used up.
- **Resume the two pilots after the quota reset:** add the kernel's own slug to its `kernel_sources` (for example `srijeetbanerjee/lenser-p6-s3-m7-pilot5k`), keep PINNED_COMMIT 89947c8 (the checkpoint fingerprint refuses another commit), push a new version. Each needs a few more hours.
- **`lenser-p6-s3-m7-pilot30k`** v1 (single run, 89947c8) is QUEUED. It is replaced by the pair `p6_s3_m7_s01` (D-162 "Two runs per session"): Srijeet was asked to cancel it in the Kaggle UI.
- **Pair launchers committed, not pushed** (pinned 9f80d19; `lenser-src` re-versioned with a bundle at 912ce1a): `p6_s3_m7_s01` (seeds 0+1), `_s23`, `_s4a` (seed 4 + ablation A), `_abc` (ablations B + C). Push them after the reset, 2 GPU sessions at a time. Each pair needs a resume session too (same recipe as the pilots, same pin).
- **First paired session:** check in its log that both runs start (`m7 job: starting ... on GPU 0/1`) and compare s/step with the single pilots (CPU contention unknown).

## Next 3 steps (concrete commands)
1. When the pilots stop: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p6-s3-m7-pilot5k -p results/kaggle/p6_s3_m7_pilot5k/v1` (keep the checkpoint locally; it is gitignored), same for 15k. After the reset, push the resume versions and the s01 pair.
2. When all pilots have a results.json: compare worst-group Brier and the memorisation gap, pick the bank size (new decision entry), then push s23, s4a, abc.
3. Then `docs/preregistration_v3.md`, independent review, render and seal the v3 ladder, tag `prereg-v3` (explicit yes needed), then `models-frozen-v3`.

## Open questions for Srijeet
1. Plain-language paragraphs in D-160 to D-162 were drafted for you; read them before defending the plan.
2. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p6-s3-bank-v2-t0..t3`, `-val` (CPU): COMPLETE. Kernel outputs used as sources by the GPU jobs.
- `lenser-p6-s3-m7-teacher` (GPU, 89947c8): COMPLETE; pulled to `results/kaggle/p6_s3_m7_teacher/v1/`.
- `lenser-p6-s3-m7-pilot5k`, `-pilot15k` (GPU, 89947c8): RUNNING, stop at 11 h with a checkpoint, need one resume each.
- `lenser-p6-s3-m7-pilot30k` (GPU, 89947c8): QUEUED, to be cancelled (replaced by the s01 pair).
- `lenser-p6-s3-m7-time`: cancelled, dropped.
- Not yet pushed: `lenser-p6-s3-m7-s01`, `-s23`, `-s4a`, `-abc` (pinned 9f80d19).
- Datasets: `srijeetbanerjee/lenser-src` (bundle at 912ce1a incl. s3-train and tags), `srijeetbanerjee/lenser-s3-inputs`.

## Verification status (last audit file, PASS/FAIL items outstanding)
- Stage 2: `docs/audits/P6_audit.md` and `P6_recheck.md`, all resolved (claims C019-C029 PASS).
- Stage 3: no audit yet (development phase). The code review was in chat only; its fixes are recorded in D-162.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test). `AGENTS.md` is untracked and not ours: never commit it.
- Never move or re-create any tag (`prereg-v2` on 8c1f705, `models-frozen-v2` on f6d5c50).
- Result-producing scripts run only from the frozen clone `~/Desktop/Lenser_runs` (`git fetch origin main; git checkout <commit>`), never from a tree being edited (provenance refuses dirty trees).
- Nothing in stage 3 may read a sealed set; the v3 ladder does not exist yet.
- Kaggle allows 5 CPU sessions at once; Mac at most 4 workers, caffeinate, lid open.
- Results files are never overwritten; never edit a config a committed result used (`configs/p6_s3_m7_v1.yaml` is used by the teacher).

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
for k in pilot5k pilot15k pilot30k; do uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-s3-m7-$k; done
```
