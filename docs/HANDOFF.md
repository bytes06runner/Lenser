# HANDOFF
Updated: 2026-11-22 23:40 IST | Account: A | Phase: P5 started: models frozen (tag models-frozen-v1), frozen-model predictions on all 21 sealed rungs committed; waiting for information runs a2 (Kaggle) and d (Mac) before the tests | Last commit: see `git log -1`

## Done this session (21-22 Nov; Srijeet delegated every decision: "take all the decisions by yourself ... don't wait for my decisions")
- **Plan locked:** tag `prereg-v1` on `a173c27` (D-089); amendments A1 to A4 (tags `prereg-v1-a1` to `-a4`).
- **P4 finished (D-109):** all 15 final models trained on Kaggle GPU; the assembly session reproduced the recorded training-data digest and wrote `results/kaggle/p4_final_v1/v1/p4_final_models_v1/results.json` (clean, committed). `models/FROZEN_MANIFEST.json` written by `scripts/p4_freeze_models.py` (15 hashes verified); tag `models-frozen-v1` on `9b66269`, pushed. Weights in `models/p4_final_v1/models/` (gitignored; a copy in `results/kaggle/p4_final_v1/v1/`).
- **P5 step 1 done:** `scripts/p5_predict.py` ran on the Mac GPU (82 min): 315 logits files in `results/p5/logits/` (gitignored, hashes recorded), `results/p5/predict_v1.json` committed (`d8f044d`, clean, at `9b66269`). No test statistic has been computed yet.
- **Information runs:** a1, b, c, e committed; a2 on Kaggle and d on the Mac still running (below).
- **P5 code ready and tested** (`p5_evaluate.py`, `p5_secondary.py`, `p5_descriptive.py`; QAs D-094, D-097, D-108). U11 real images prepared (`results/u11/prepared_v1.json`).
- `make test`: 595 passed, 1 skipped (Mac, at the freeze commit).

## In progress (exact files/functions, what is half-finished)
1. **Mac run d** (frozen clone `~/Desktop/Lenser_runs` at `b159d61`, detached with `nohup`, so an account switch does not stop it): 40 blocks (20 for F6_los_0.5, done; 20 for F6_los_1 at about 33 minutes each; 28 of 40 at 19:47 IST), expected about 02:30 IST on 23 Nov. Alive: `pgrep -fl info_sealed_v1_d`. Blocks: `ls ~/Desktop/Lenser/data/cache/info_chunks/info_sealed_v1_d | wc -l`. The results file appears only after both variants. If stopped, use the resume command at the bottom (it reuses saved blocks).
   When done: copy `~/Desktop/Lenser_runs/results/p4/info_sealed_v1_d.json` to `results/p4/`, check `provenance.git_dirty` is false, commit. Never edit or commit inside `~/Desktop/Lenser_runs`.
2. **Kaggle a2** `lenser-p4-info-sealed-v1-a2`: version 2 timed out with 22 of 30 blocks (D-110); the 22 blocks are in a new version of `srijeetbanerjee/lenser-info-a2-blocks-z`; **version 3 RUNNING since 23:30 IST** (F5_pyhalo_0.1 blocks take about 2 h each, so it will time out again after about 5 blocks; then download its output to `data/cache/a2_v3_timeout/`, check one stamp, add the blocks to the zipped dataset as a new version and push version 4). Expected about 18:00 IST, 23 Nov. When COMPLETE: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p4-info-sealed-v1-a2 -p results/kaggle/p4_info_sealed_v1_a2/v2`, keep `info_sealed_v1_a2.json` and the log, check not dirty, commit. If it times out (ERROR or no results file): zip its saved blocks into the private dataset `srijeetbanerjee/lenser-info-a2-blocks-z` as a new version and push version 3 (D-069, D-106).

## Next 3 steps (concrete commands)
1. **P5 tests** (after a2 and d are committed): `scripts/p5_evaluate.py --predict results/p5/predict_v1.json --training results/kaggle/p4_final_v1/v1/p4_final_models_v1/results.json --info <the six info results: a1, a2, b, c, d, e> --out results/p5/confirmatory_v1.json`; `scripts/p5_secondary.py` with the same inputs (`--out results/p5/secondary_v1.json`); `scripts/p5_descriptive.py` with the same inputs (`--out results/p5/descriptive_v1.json`, about 25 min, 4 workers, not while run d runs). Commit each.
2. **U11** (after run d, because it re-renders R0 validation with 4 workers): `scripts/u11_infer.py configs/u11_protocol_v1.yaml results/u11/prepared_v1.json results/u11/infer_v1.json --device mps`, commit, then `scripts/u11_analyse.py configs/u11_protocol_v1.yaml results/u11/infer_v1.json results/u11/analysis_v1.json`, commit.
3. **P5 audit:** independent reviewer per the verification protocol (`docs/audits/P5_audit.md`), then `docs/claims.md`, `docs/learning/P5_explained.md`, and a summary for Srijeet before P6.

## Open questions for Srijeet
1. Tags `prereg-v1` and `-a1` to `-a4` were created under your standing delegation (D-089 quotes it). Tags are never moved; further changes are dated amendments.
2. Plain-language explanations in `docs/decisions.md` were drafted at your request (D-098), not in your own words; read them before defending the plan.
3. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply (real-data alternative is U11).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p4-final-v1-s1-resnet18`, `-s2-resnet18-pt` (GPU): COMPLETE; outputs in `data/cache/final_v1/` (gitignored).
- `lenser-p4-final-v1-s3-vit-a` (GPU): COMPLETE; downloaded to `data/cache/final_v1/s3-vit-a/`.
- `lenser-p4-final-v1-s4-vit-b` (GPU): COMPLETE about 13:20 IST; downloaded to `data/cache/final_v1/s4-vit-b/`.
- `lenser-p4-final-v1-assemble` (CPU): version 1 COMPLETE; output in `results/kaggle/p4_final_v1/v1/` (results.json committed).
- `lenser-p4-info-sealed-v1-a2` version 3 (CPU): RUNNING since 23:30 IST (v1, v2 timed out; D-110); outputs to `results/kaggle/p4_info_sealed_v1_a2/v2/`.
- `lenser-p4-info-sealed-v1-a1`, `-b`: COMPLETE and committed. `-d` version 1 timed out (12 h); d reruns on the Mac (D-105, D-106).
- Sealed images: kernel outputs `lenser-p4-ladder-v1-gen-*`, datasets `lenser-ladder-cosmos-z`, `lenser-ladder-genb-z`. Never push new versions of those kernels.
- Code bundle `srijeetbanerjee/lenser-src`: main at `b159d61` with tag `prereg-v1`.

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/QA_2026-11-21_D087_D091.md`: fixed (D-094); L-4 and L-8 recorded; L-6 closed (D-096).
- `docs/audits/QA_2026-11-21_D092_D096.md`: M-1 to M-6 and L-1 to L-10 fixed or answered (D-097).
- `docs/audits/P4_D085_check_2026-11-21.md`: all fixed (D-088).
- `docs/audits/P4_prep_reaudit.md`: L9 carried to the §7 descriptive script; L10 carried.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Never move or re-create `prereg-v1` or its amendment tags. `models-frozen-v1` goes on a strictly later commit.
- Long runs: from the frozen clone (D-093). A run whose code fingerprint changes is written but marked dirty.
- Kaggle: at most 2 GPU sessions at once; 12-hour limit per session; resume only from zipped datasets. Do a timing smoke run before any long job (D-105 lesson).
- Mac: at most 4 workers, `caffeinate -s -i`, on power with the lid open.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
pgrep -fl p4_info_sealed_v1_d || (cd ~/Desktop/Lenser_runs && mkdir -p logs && PYTHONPATH=$PWD/src nohup caffeinate -s -i ~/Desktop/Lenser/.venv/bin/python scripts/p3_information.py configs/p4_info_sealed_v1_d.yaml results/p4/info_sealed_v1_d.json --checkpoint-dir ~/Desktop/Lenser/data/cache/info_chunks/info_sealed_v1_d >> logs/info_sealed_v1_d.log 2>&1 &)   # resumable
```
