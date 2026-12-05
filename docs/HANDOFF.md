# HANDOFF
Updated: 2026-12-05 20:48 IST | Account: A | Phase: P6 stage 3 (M7 build; development data only; no prereg-v3 yet) | Last commit: see `git log -1`

## Done this session (5 Dec)
- Stage 3 approved (D-159). Method decided after research round 2 (D-160). Painter (D-161, foreground map in amendment 2), training design and GPU job (D-162), independent code review fixes applied.
- Train bank v2 complete on 4 Kaggle CPU sessions; foreground banks built on the Mac and uploaded in `srijeetbanerjee/lenser-s3-inputs`.
- First GPU sessions exposed two bugs, both fixed and tested (D-162 "First GPU teacher session"): float64 SIE for needle lenses (89947c8), and bank folders behind symlinks on Python 3.13 (f845e01).
- **Teacher seed 0 complete** (pinned 89947c8): `results/kaggle/p6_s3_m7_teacher/v1/s3train/teacher_s0/results.json` (no skipped steps, `passes_ece_bound` true). The weights `teacher.pt` are gitignored; the students read them from the teacher kernel's output.
- Timing run dropped: the teacher measured the speed (D-162 "Teacher result and GPU-hour projection"). Srijeet gave blanket approval for the stage-3 GPU runs.
- Painter accuracy with line-of-sight haloes and the foreground map committed (`results/p6/s3_paint_accuracy_los_v2.json`).

## In progress (exact files/functions, what is half-finished)
- **Kaggle GPU:** `lenser-p6-s3-m7-pilot5k` pushed 20:46 IST (student, 5k lenses, seed 0). `pilot15k` and `pilot30k` are pushed by a waiting loop as GPU slots free (limit 2 batch GPU sessions, queued ones included). If the loop is gone, push them by hand: `uvx --with six kaggle kernels push -p kaggle/jobs/p6_s3_m7_pilot15k`.
- **Old timing version** `lenser-p6-s3-m7-time` (pinned 7d0a235, before the symlink fix) is still in Kaggle's queue. It will fail at start-up and free its slot; do not re-push it.
- **Not yet written:** launchers for seeds 1-4 at the chosen bank size and for ablations A/B/C (copy `kaggle/jobs/p6_s3_m7_pilot30k/`, change JOB_ARGS `--seed` / `--ablation`).

## Next 3 steps (concrete commands)
1. When each pilot is COMPLETE: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p6-s3-m7-pilot5k -p results/kaggle/p6_s3_m7_pilot5k/v1` (same for 15k, 30k); commit only `results.json`. Compare worst-group Brier and the memorisation gap across bank sizes; pick the size in a new decision entry.
2. Write and push the seed and ablation launchers at the chosen size (2 GPU slots at a time; about 7 h each at the measured speed).
3. Then `docs/preregistration_v3.md` (rungs held out of the training ranges, metrics, teacher ECE bound, success criteria, whether to cap main-lens ellipticity), independent review, render and seal the v3 ladder, tag `prereg-v3` (explicit yes needed), then `models-frozen-v3`.

## Open questions for Srijeet
1. Plain-language paragraphs in D-160 to D-162 were drafted for you; read them before defending the plan.
2. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p6-s3-bank-v2-t0..t3`, `-val` (CPU): COMPLETE. Kernel outputs used as sources by the GPU jobs.
- `lenser-p6-s3-m7-teacher` (GPU, pinned 89947c8): COMPLETE. Output pulled to `results/kaggle/p6_s3_m7_teacher/v1/`.
- `lenser-p6-s3-m7-pilot5k` (GPU, pinned 89947c8): QUEUED/RUNNING. `pilot15k`, `pilot30k`: waiting for a slot.
- `lenser-p6-s3-m7-time`: old version queued, will fail; dropped.
- Datasets: `srijeetbanerjee/lenser-src` (bundle), `srijeetbanerjee/lenser-s3-inputs` (foreground banks, galaxy packs).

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
