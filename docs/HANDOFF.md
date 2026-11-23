# HANDOFF
Updated: 2026-11-23 11:40 IST | Account: A | Phase: P5: models frozen (models-frozen-v1), predictions on all 21 sealed rungs and U11 (real images) done and audited; the 19 tests wait for information run a2 (Kaggle) | Last commit: see `git log -1`

## Done this session (21-23 Nov; Srijeet delegated every decision: "take all the decisions by yourself ... don't wait for my decisions")
- **Plan locked:** tag `prereg-v1` on `a173c27` (D-089); amendments A1 to A4 (tags `prereg-v1-a1` to `-a4`).
- **P4 finished (D-109):** 15 final models, `models/FROZEN_MANIFEST.json`, tag `models-frozen-v1` on `9b66269` (pushed). Weights in `models/p4_final_v1/models/` (gitignored; copy in `results/kaggle/p4_final_v1/v1/`).
- **P5 step 1:** `results/p5/predict_v1.json` (315 logits files in `results/p5/logits/`, gitignored, hashes recorded; clean at `9b66269`).
- **Information runs:** a1, b, c, d, e committed and clean (d finished on the Mac at 02:04 IST, 23 Nov: `results/p4/info_sealed_v1_d.json`). Only a2 is missing (D-110).
- **U11 (real images, exploratory, A3):** `results/u11/infer_v1.json`; analysis `results/u11/analysis_v3.json` (D-112, D-113: per-member, E1m and E0m, abstention on every rung, input hashes); v1 and v2 are superseded.
- **Audit:** `docs/audits/P5_freeze_predict_U11_audit.md` (no high item; freeze, seals, leakage, tag order, every U11 number reproduced); fixes in D-112; re-checked (`docs/audits/P5_freeze_predict_U11_recheck.md`), last items fixed in D-113 (`analysis_v3.json`).
- `make test`: 595 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
1. **Kaggle a2** `lenser-p4-info-sealed-v1-a2` **version 4** (CPU), RUNNING since 11:34 IST on 23 Nov from 28 of 30 saved blocks (D-114; v1-v3 timed out). Expected about 15:40 IST. When COMPLETE: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p4-info-sealed-v1-a2 -p results/kaggle/p4_info_sealed_v1_a2/v4`, keep `info_sealed_v1_a2.json` and the log (check `git_dirty` is false and the log says 28 blocks were restored), commit. If it times out again, repeat the zip-and-resume step (D-069, D-110).
2. **U11 done:** `results/u11/analysis_v3.json` (D-113) after the audit and its re-check (`docs/audits/P5_freeze_predict_U11_recheck.md`).

## Next 3 steps (concrete commands)
1. **P5 tests** (after a2 is committed): `scripts/p5_evaluate.py --predict results/p5/predict_v1.json --training results/kaggle/p4_final_v1/v1/p4_final_models_v1/results.json --info results/kaggle/p4_info_sealed_v1_a1/v1/info_sealed_v1_a1.json <a2 json> results/kaggle/p4_info_sealed_v1_b/v1/info_sealed_v1_b.json results/p4/info_sealed_v1_c.json results/p4/info_sealed_v1_d.json results/p4/info_sealed_v1_e.json --out results/p5/confirmatory_v1.json`; `scripts/p5_secondary.py` with the same inputs (`--out results/p5/secondary_v1.json`); `scripts/p5_descriptive.py` with the same inputs (`--out results/p5/descriptive_v1.json`, about 25 min, 4 workers). Commit each.
2. **P5 audit** of the tests (independent reviewer, verification protocol), then `docs/claims.md`, `docs/learning/P5_explained.md`, `docs/glossary.md`, and a summary for Srijeet before P6.
3. **P6 plan:** temperature scaling and deep ensembles from the frozen outputs (no GPU); augmentation and one domain-adaptation method need new GPU training: estimate GPU hours first (rule 9).

## Open questions for Srijeet
1. Tags `prereg-v1` and `-a1` to `-a4` were created under your standing delegation (D-089 quotes it). Tags are never moved; further changes are dated amendments.
2. Plain-language explanations in `docs/decisions.md` were drafted at your request (D-098), not in your own words; read them before defending the plan.
3. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply (real-data alternative is U11).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p4-final-v1-s1-resnet18`, `-s2-resnet18-pt` (GPU): COMPLETE; outputs in `data/cache/final_v1/` (gitignored).
- `lenser-p4-final-v1-s3-vit-a` (GPU): COMPLETE; downloaded to `data/cache/final_v1/s3-vit-a/`.
- `lenser-p4-final-v1-s4-vit-b` (GPU): COMPLETE about 13:20 IST; downloaded to `data/cache/final_v1/s4-vit-b/`.
- `lenser-p4-final-v1-assemble` (CPU): version 1 COMPLETE; output in `results/kaggle/p4_final_v1/v1/` (results.json committed).
- `lenser-p4-info-sealed-v1-a2` version 4 (CPU): RUNNING since 11:34 IST on 23 Nov (v1-v3 timed out; D-110, D-114); outputs to `results/kaggle/p4_info_sealed_v1_a2/v2/`.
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
