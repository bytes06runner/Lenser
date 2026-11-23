# HANDOFF
Updated: 2026-11-23 18:30 IST | Account: A | Phase: P5 complete and audited (19 tests, secondary, descriptive, post hoc, U11); waiting for Srijeet's approval to start P6 | Last commit: see `git log -1`

## Done this session (21-23 Nov; Srijeet delegated every decision: "take all the decisions by yourself ... don't wait for my decisions")
- **P4 finished (D-109):** 15 models frozen, tag `models-frozen-v1` on `9b66269`.
- **P5 complete:** predictions (`results/p5/predict_v1.json`), all six information runs (a2 needed 4 Kaggle sessions, D-110, D-114), the 19 confirmatory tests (`confirmatory_v1.json`), secondary families S1-S4 (`secondary_v1.json`), descriptives (`descriptive_v1.json`), post hoc decompositions (`posthoc_v1.json`, D-115), U11 real images (`results/u11/analysis_v3.json`, D-111 to D-113). All clean and committed.
- **Audits:** `docs/audits/P5_freeze_predict_U11_audit.md` + recheck; `docs/audits/P5_audit.md` + `P5_recheck.md`. Every number reproduces. Binding reading rules in D-115, corrected by D-116 (P-6 is a pooled, between-class effect; P-4 composition; lensing-blind floor beside every accuracy).
- **Claims:** C015-C018 in `docs/claims.md` (C016, C018 post hoc; C017 descriptive). Learning note `docs/learning/P5_explained.md`; glossary P5 terms.
- `make test`: 601 passed, 1 skipped.

## In progress (exact files/functions, what is half-finished)
- Nothing running. No Kaggle job running. The Mac is idle (a `caffeinate -t` hold may still be active until about 18:45 IST).

## Next 3 steps (concrete commands)
1. **Srijeet approves P5** (phase gate). Present: the four claims C015-C018 and the reading rules of D-115/D-116.
2. **P6 plan (pre-registered comparisons first):** temperature scaling fitted on R0 validation only and deep ensembles can be computed from the frozen outputs without GPU; augmentation and one domain-adaptation method need new GPU training: write the comparisons as registered in `docs/preregistration.md` §P6, estimate GPU hours (rule 9), and wait for approval before any run. Everything not registered is labelled post hoc.
3. **P7 groundwork:** `scripts/make_macros.py` entries for C015-C018 (numbers only from the results files), and the paper's timeline noting that information run a2 finished after the predictions (audit L5).

## Open questions for Srijeet
1. Tags `prereg-v1` and `-a1` to `-a4` were created under your standing delegation (D-089 quotes it). Tags are never moved; further changes are dated amendments.
2. Plain-language explanations in `docs/decisions.md` were drafted at your request (D-098), not in your own words; read them before defending the plan.
3. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 got no reply (real-data alternative is U11).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p4-final-v1-s1-resnet18`, `-s2-resnet18-pt` (GPU): COMPLETE; outputs in `data/cache/final_v1/` (gitignored).
- `lenser-p4-final-v1-s3-vit-a` (GPU): COMPLETE; downloaded to `data/cache/final_v1/s3-vit-a/`.
- `lenser-p4-final-v1-s4-vit-b` (GPU): COMPLETE about 13:20 IST; downloaded to `data/cache/final_v1/s4-vit-b/`.
- `lenser-p4-final-v1-assemble` (CPU): version 1 COMPLETE; output in `results/kaggle/p4_final_v1/v1/` (results.json committed).
- `lenser-p4-info-sealed-v1-a2` version 4 (CPU): COMPLETE 16:02 IST on 23 Nov (v1-v3 timed out; D-110, D-114); committed `results/kaggle/p4_info_sealed_v1_a2/v4/info_sealed_v1_a2.json`.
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
