# HANDOFF
Updated: 2026-12-05 11:20 IST | Account: A | Phase: P6 stage 3 (M7 build; development data only; no prereg-v3 yet) | Last commit: see `git log -1`

## Done this session (5 Dec)
- Stage 3 approved (D-159). Method decided after research round 2 (D-160). Painter with exact main lens, shear, multipoles and windowed point masses (D-161), plus the foreground map for haloes in front of the main lens (D-161 amendment 2). Training design, compute split and GPU job written up (D-162).
- Code on main (all tested; `make test` passed at 1733838, and the stage-3 suites pass at HEAD):
  - `src/lenser/lens_alpha.py`, `s3_stream.py`, `s3_train.py`, `sim/bank.py` (triplet and foreground banks), `gpu_render.py` (FFT convolution);
  - `scripts/s3_bank.py`, `s3_pack_sources.py`, `s3_paint_accuracy.py` (`--fg`), `s3_train.py` (stages time/teacher/student, `--ablation A|B|C`, resume fingerprint, float16 galaxy stamps);
  - `kaggle/jobs/p6_s3_m7/job.py` + `p6_s3_m7_time/`.
- An independent code review of the training pipeline found no label, triplet, distillation or sign errors. Its important items are fixed (D-162 "Independent code review"): resume fingerprint, held-out teacher ECE, skipped non-finite steps, group-DRO absent groups, triplet-noise generator, in-place delta loading.
- Results committed: painter accuracy `results/p6/s3_paint_accuracy_v1.json`, `_v2.json`, `_los_v1.json`; `s3_fg_timing_v1.json`; galaxy records `s3_sources_train_v1.json`, `s3_sources_val_v1.json`.
- Learning note `docs/learning/P6_stage3_explained.md`; stage-3 glossary terms.

## In progress (exact files/functions, what is half-finished)
- **Kaggle CPU, triplet training bank:** `lenser-p6-s3-bank-v2-t0..t3` were RUNNING (started about 03:55 IST, expected about 9.3 h each). The validation part `lenser-p6-s3-bank-v2-val` is COMPLETE. If a session times out, rebuild its missing shards on the Mac with `scripts/s3_bank.py --only` (any shard is re-makeable from the seeds).
- **Kaggle GPU timing:** `lenser-p6-s3-m7-time` (pinned ba150df, `--stage time --train-from-val`) was QUEUED since about 10:36 IST. Its output `s3train/time/results.json` holds seconds per step and `plan_hours`: pull it into `results/kaggle/p6_s3_m7_time/v1/` and show Srijeet the projection (rule 9).
- **Mac:** `~/Desktop/Lenser_runs` (frozen clone at 93d9b73) is running `scripts/s3_paint_accuracy.py --n 3 --los --fg --out results/p6/s3_paint_accuracy_los_v2.json` (log `logs/s3_acc_los_v2.log`). When done, copy the file into the repo and commit it (D-161 amendment 2 cites it).
- **Data:** foreground banks built on the Mac: `~/Desktop/Lenser_runs/data/cache/s3bank/{val,train}_v2_fg` (complete). The private Kaggle dataset `srijeetbanerjee/lenser-s3-inputs` was being versioned with `train_v2_fg.tar`, `val_v2_fg.tar` and the galaxy packs (Kaggle unpacks the tars).
- **Untracked drafts:** `kaggle/jobs/p6_s3_m7_{teacher,pilot5k,pilot15k,pilot30k}/`. Re-pin them to a commit at or after 93d9b73 (older pins lack in-place bank loading and ablations), then commit. Do not push them to Kaggle before Srijeet approves the projection.

## Next 3 steps (concrete commands)
1. Timing results, then ask Srijeet: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p6-s3-m7-time -p results/kaggle/p6_s3_m7_time/v1`. Read `plan_hours` from the file and ask for approval of the teacher, pilot, seeds and ablations.
2. After approval, and once the four train-bank kernels are COMPLETE: rebuild the bundle (`git bundle create <dir>/lenser.bundle main --tags`, `kaggle datasets version`), pin the launchers, then push the teacher first (`kaggle kernels push -p kaggle/jobs/p6_s3_m7_teacher`). Students use the teacher output as a kernel source; if a session stops at the time limit, push a new version with its own output attached to resume.
3. Then `docs/preregistration_v3.md` (rungs held out of the training ranges, metrics, the teacher ECE bound, success criteria), independent review, render and seal the v3 ladder, then the tag `prereg-v3` (explicit yes needed), then freeze models (`models-frozen-v3`).

## Open questions for Srijeet
1. Approve the GPU-hour projection once the timing file is in (teacher 1, pilot 3, more seeds 4, ablations 3 runs; `configs/p6_s3_m7_v1.yaml` `plan`).
2. Plain-language paragraphs in D-160 to D-162 were drafted for you; read them before defending the plan.
3. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p6-s3-bank-v2-t0..t3` (CPU, pinned 85f420f): RUNNING. Output `s3bank/train_v2/` (partial banks; the GPU job merges them).
- `lenser-p6-s3-bank-v2-val` (CPU): COMPLETE. Output `s3bank/val_v2/`.
- `lenser-p6-s3-fg-v2-t0, t1` (CPU): never ran (session limit); replaced by the Mac build.
- `lenser-p6-s3-m7-time` (GPU, pinned ba150df): QUEUED. Output `s3train/time/`.
- Datasets: `srijeetbanerjee/lenser-src` (bundle with main, s3-train and tags), `srijeetbanerjee/lenser-s3-inputs` (foreground banks and galaxy packs).

## Verification status (last audit file, PASS/FAIL items outstanding)
- Stage 2: `docs/audits/P6_audit.md` and `P6_recheck.md`, all resolved (claims C019-C029 PASS).
- Stage 3: no audit yet (development phase). The code review was in chat only; its fixes are recorded in D-162.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test). `AGENTS.md` is untracked and not ours: never commit it.
- Never move or re-create any tag (`prereg-v2` on 8c1f705, `models-frozen-v2` on f6d5c50).
- Result-producing scripts run only from the frozen clone `~/Desktop/Lenser_runs` (`git fetch origin main; git checkout <commit>`), never from a tree being edited (provenance refuses dirty trees).
- Nothing in stage 3 may read a sealed set; the v3 ladder does not exist yet.
- Kaggle allows 5 CPU sessions at once; Mac at most 4 workers, caffeinate, lid open.
- Results files are never overwritten; never edit a config a committed result used (`configs/p6_s3_m7_v1.yaml` is used by the timing run).

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
for k in t0 t1 t2 t3 val; do uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-s3-bank-v2-$k; done
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p6-s3-m7-time
tail -3 ~/Desktop/Lenser_runs/logs/s3_acc_los_v2.log
```
