# HANDOFF
Updated: 2026-11-22 17:30 IST | Account: A | Phase: P4: plan tagged (prereg-v1, -a1 to -a4); all 15 models trained; assembly job running on Kaggle CPU; information runs a2 (Kaggle) and d (Mac) running | Last commit: see `git log -1`

## Done this session (21-22 Nov; Srijeet delegated every decision: "take all the decisions by yourself ... don't wait for my decisions")
- **Plan locked:** tag `prereg-v1` on `a173c27` (D-089); amendments A1 to A4 (tags `prereg-v1-a1` to `-a4`, `docs/preregistration_amendments.md`). All 21 seals verified against the tag; two verified copies of every sealed set.
- **GPU training (D-106):** ResNet sessions s1, s2 COMPLETE (about 12.5 of 30 weekly GPU-hours; outputs in `data/cache/final_v1/`, gitignored). ViT session s4 (seeds 3, 4) COMPLETE at about 13:20 IST and downloaded to `data/cache/final_v1/s4-vit-b/` (models, checkpoints, logits, log). ViT session s3 (seeds 0-2) COMPLETE and downloaded to `data/cache/final_v1/s3-vit-a/`. GPU training is finished. The assembly job `lenser-p4-final-v1-assemble` (CPU) was pushed at 17:08 IST.
- **Information runs:** a1, b, c, e committed (clean). a2 resumed on Kaggle CPU (version 2, from its 14 saved blocks via the zipped dataset `srijeetbanerjee/lenser-info-a2-blocks-z`). d running on the Mac (see below).
- **P5 code ready and tested** (`scripts/p5_predict.py`, `p5_evaluate.py`, `p5_secondary.py`, and now `p5_descriptive.py` for §4/§7: frozen-threshold abstention, worst group, flips, ideal-observer ceiling, lensing-blind floor; D-107). Three independent code QAs fixed (D-094, D-097, D-108: the line-of-sight ceiling uses the inflated headline estimate).
- **Data cards** for the Euclid Q1 and SLACS HST images (`docs/data_cards.md`): the stricter ESA terms (CC BY-NC 3.0 IGO) govern Euclid; acknowledgement texts still to re-check by hand before the paper.
- **Real data (U11) ready:** Euclid Q1 and SLACS HST downloaded, verified, prepared and hashed (`results/u11/fetch_*_v1.json`, `results/u11/prepared_v1.json`; images in `data/u11/prepared/`, gitignored). Protocol A3/A4. Scripts `u11_infer.py`, `u11_analyse.py` tested.
- `make test`: 595 passed, 1 skipped (Mac). CI green (base and `test-physics`).

## In progress (exact files/functions, what is half-finished)
1. **Mac run d** (frozen clone `~/Desktop/Lenser_runs` at `b159d61`; 40 blocks of 25 images (two variants), about 16.5 minutes each on the Mac; detached from the assistant session with `nohup` so an account switch does not stop it; expected to finish around 02:30 IST on 23 Nov). Log: `~/Desktop/Lenser_runs/logs/info_sealed_v1_d.log` (output is buffered, so it can lag; the block count is the reliable check). Check it is alive: `pgrep -fl p4_info_sealed_v1_d`. Blocks done: `ls ~/Desktop/Lenser/data/cache/info_chunks/info_sealed_v1_d | wc -l` (40 = finished: 20 for F6_los_0.5, done at 15:20 IST, and 20 for F6_los_1, started 15:20; blocks take about 33 minutes each, so expected about 02:30 IST on 23 Nov (24 of 40 done at 17:26). The results file appears only after both variants). If it stopped (sleep, reboot), restart with the resume command at the bottom: it reuses the saved blocks.
   When done: copy `~/Desktop/Lenser_runs/results/p4/info_sealed_v1_d.json` to `results/p4/` in the main repo, check `provenance.git_dirty` is false, commit. Never edit or commit inside `~/Desktop/Lenser_runs`.
2. **Kaggle a2** `lenser-p4-info-sealed-v1-a2` version 2 (CPU): RUNNING. When COMPLETE: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p4-info-sealed-v1-a2 -p results/kaggle/p4_info_sealed_v1_a2/v2`, keep `info_sealed_v1_a2.json` and the log, check not dirty, commit.
3. **Kaggle assembly** `lenser-p4-final-v1-assemble` (CPU): RUNNING since 17:08 IST; continue with Next step 1 when COMPLETE. (ViT `lenser-p4-final-v1-s3-vit-a` (GPU): COMPLETE and downloaded.) Status: `uvx --with six kaggle kernels status srijeetbanerjee/lenser-p4-final-v1-s3-vit-a`. When COMPLETE: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p4-final-v1-s3-vit-a -p data/cache/final_v1/s3-vit-a`. (`-s4-vit-b` is COMPLETE and downloaded; its log line "13 chunk(s) still missing" is expected: each session trains only its own seeds.)

## Next 3 steps (concrete commands)
1. **Freeze** (all four GPU outputs are downloaded; the assembly kernel is running): when it is COMPLETE, download its output to `data/cache/final_v1/<kernel>/`; pull its results.json into `results/kaggle/p4_final_v1/<run>/` and all 15 model files into `models/p4_final_v1/`; `scripts/p4_freeze_models.py <results.json> models/p4_final_v1 --write`; commit; `git tag -a models-frozen-v1` on that later commit; push the tag.
2. **P5:** `scripts/p5_predict.py configs/p4_ladder_v1.yaml results/p5/logits results/p5/predict_v1.json` (Mac MPS, clean tree), commit; then `scripts/p5_evaluate.py --predict results/p5/predict_v1.json --training <assembly results.json> --info <all six info results> --out results/p5/confirmatory_v1.json` and `scripts/p5_secondary.py` with the same inputs (`--out results/p5/secondary_v1.json`). Then `scripts/p5_descriptive.py` with the same inputs (`--out results/p5/descriptive_v1.json`; about 25 minutes on the Mac with 4 workers, so not while run d or another heavy job runs). Then an independent P5 audit.
3. **U11:** `scripts/u11_infer.py configs/u11_protocol_v1.yaml results/u11/prepared_v1.json results/u11/infer_v1.json --device mps`, commit, then `scripts/u11_analyse.py configs/u11_protocol_v1.yaml results/u11/infer_v1.json results/u11/analysis_v1.json`.

## Open questions for Srijeet
1. Tags `prereg-v1` and `-a1` to `-a4` were created under your standing delegation (D-089 quotes it). Tags are never moved; further changes are dated amendments.
2. Plain-language explanations in `docs/decisions.md` were drafted at your request (D-098), not in your own words; read them before defending the plan.
3. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply (real-data alternative is U11).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p4-final-v1-s1-resnet18`, `-s2-resnet18-pt` (GPU): COMPLETE; outputs in `data/cache/final_v1/` (gitignored).
- `lenser-p4-final-v1-s3-vit-a` (GPU): COMPLETE; downloaded to `data/cache/final_v1/s3-vit-a/`.
- `lenser-p4-final-v1-s4-vit-b` (GPU): COMPLETE about 13:20 IST; downloaded to `data/cache/final_v1/s4-vit-b/`.
- `lenser-p4-final-v1-assemble` (CPU): version 1 RUNNING since 17:08 IST; output to `results/kaggle/p4_final_v1/<run>/`.
- `lenser-p4-info-sealed-v1-a2` version 2 (CPU): RUNNING; outputs to `results/kaggle/p4_info_sealed_v1_a2/v2/`.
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
