# HANDOFF
Updated: 2026-11-21 21:25 IST | Account: A | Phase: P4: plan tagged (prereg-v1, -a1, -a2, -a3); final GPU training pushed (queued); real lens images downloading; information runs b, c done | Last commit: see `git log -1`

## Done this session (21 Nov, afternoon; Srijeet delegated every decision: "take all the decisions by yourself ... don't wait for my decisions")
- **Plan locked: tag `prereg-v1` on `a173c27` (D-089)** after the D-085 check passed and its low items were fixed (D-088); two verified copies of every sealed set (`results/p4/sealed_copies_v1.json`, `_v2.json`); all 21 seals re-verified against the tag.
- **Amendment A1, tag `prereg-v1-a1` on `f76a716` (D-095, `docs/preregistration_amendments.md`):** secondary family S1 could never pass Holm with 2,000 two-sided resamples; it uses 10,000. Made before any model or prediction existed.
- **Information runs (D-087, D-093):** Kaggle CPU a1, a2, b, d running; run c DONE and committed (`results/p4/info_sealed_v1_c.json`, clean); run e running on the Mac from the frozen clone `~/Desktop/Lenser_runs` (the first attempt in the main folder was correctly marked dirty because code changed during it).
- **P5 code ready:** `scripts/p5_evaluate.py` (19 tests; `prepare` checks every input against the seals, the frozen-model hashes and the registered configs; D-091, D-094 after an independent QA found 2 high and 2 medium defects, all fixed and tested); `scripts/p5_secondary.py` + `src/lenser/secondary.py` (S1-S4, D-095); smooth ECE and failure-detection AUROC (D-092, checked against the definition and the authors' reference package); `scripts/p5_predict.py` records the frozen weights hash and the image-array hash per logits file.
- **Second code QA (`docs/audits/QA_2026-11-21_D092_D096.md`): no high defect; all medium and low items fixed (D-097).** Amendment A2 (tag `prereg-v1-a2` on `29ef423`): S3 and S4 keep the one-sided direction of the hypotheses they repeat; S1 accuracy uses the exact McNemar test the plan prescribes; configs are checked against their tags at run time.
- **CI green again (D-090) and now also runs the physics tests on Linux (D-096).** All nine Kaggle launchers pinned to `a173c27` and check that the tag points there.
- `make test`: 500 passed, 1 skipped (Mac). CI: base jobs and `test-physics` pass.

## Update 21:25 IST (evening session)
- **GPU training pushed** 20:53 IST: `lenser-p4-final-v1-s1-resnet18` and `-s2-resnet18-pt` (T4), QUEUED on Kaggle at 21:23. When both COMPLETE, push s3 and s4 (ViT) the same way; watch the real GPU-hours used (quota 30 h, plan about 26-27 h incl. re-rendering; if short, the plan's 3-seed cut for the ViT, §2). Then the CPU assembly job, freeze, tag `models-frozen-v1`.
- **Real data (U11), Srijeet's OK for downloads (chat):** Euclid Q1 lens record downloading (`scripts/u11_fetch_zenodo.py`, background; resumable by re-running the same command: `caffeinate -i .venv/bin/python scripts/u11_fetch_zenodo.py configs/u11_fetch_euclid_q1_v1.yaml results/u11/fetch_euclid_q1_v1.json`), SLACS HST cutouts downloading (`scripts/u11_fetch_hst.py configs/u11_fetch_hst_slacs_v1.yaml results/u11/fetch_hst_slacs_v1.json`, resumable). Commit both results files when done; add data cards (licences: Zenodo CC-BY-4.0 + ESA CC BY-NC 3.0 IGO for Euclid; MAST public with acknowledgement).
- **Amendment A3 tagged (`prereg-v1-a3`)**: the full U11 protocol (`configs/u11_protocol_v1.yaml`). Code: `src/lenser/u11.py` (D-100). Still to write before inference: Euclid reader (after inventorying `lens.zip`), the sample-preparation script (hashed manifest), the inference script (frozen models, penultimate features).
- **Explanations:** every decision has a plain-language explanation drafted at Srijeet's request (D-098). Status report for Srijeet: `docs/reports/status_2026-11-21_evening.md`.
- **Information runs:** b COMPLETE and committed (`results/kaggle/p4_info_sealed_v1_b/v1/`); a1, a2, d running on Kaggle CPU; e on the Mac (frozen clone), 9 of 20 blocks at 21:20.

## In progress (exact files/functions, what is half-finished)
1. **Mac run e** (frozen clone, started about 16:55 IST; 20 blocks of 25 images at about 20 minutes each: expected near 23:30 IST):
   `cd ~/Desktop/Lenser_runs && PYTHONPATH=$PWD/src caffeinate -i ~/Desktop/Lenser/.venv/bin/python scripts/p3_information.py configs/p4_info_sealed_v1_e.yaml results/p4/info_sealed_v1_e.json --checkpoint-dir ~/Desktop/Lenser/data/cache/info_chunks/info_sealed_v1_e`
   Resumable with the same command. When done: copy `~/Desktop/Lenser_runs/results/p4/info_sealed_v1_e.json` to `results/p4/` in the main repo, check `provenance.git_dirty` is false, commit. Never edit or commit inside `~/Desktop/Lenser_runs` (it must stay at `b159d61`).
2. **Kaggle CPU jobs** `lenser-p4-info-sealed-v1-{a1,a2,b,d}` (pushed 16:20 IST): RUNNING. When COMPLETE: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p4-info-sealed-v1-<x> -p results/kaggle/p4_info_sealed_v1_<x>/v1`, keep `info_sealed_v1_<x>.json` and the log, check not dirty, commit. If one times out (12 h): zip its `info_sealed_v1_<x>.json.chunks/` as a private dataset, add it to that job's `dataset_sources`, push again.

## Next 3 steps (concrete commands)
1. **Final training on Kaggle GPU (22 Nov; compute approved by Srijeet's delegation):** follow `kaggle/jobs/p4_final_v1/README.md`. Launchers are pinned and the bundle on Kaggle has the tag. Push `kaggle/jobs/p4_final_v1_s1_resnet18` and `..._s2_resnet18_pt` with the GPU accelerator flag the README names, then s3 and s4, then `p4_final_v1_assemble` (CPU).
2. **Freeze:** pull the assembly output into `results/kaggle/p4_final_v1/<run>/` and the weights into `models/p4_final_v1/`; `scripts/p4_freeze_models.py <results.json> models/p4_final_v1 --write`; commit; `git tag -a models-frozen-v1` on that later commit; push the tag.
3. **P5:** `scripts/p5_predict.py configs/p4_ladder_v1.yaml results/p5/logits results/p5/predict_v1.json` (Mac MPS; run from a clean tree, ideally a frozen clone), commit; then `scripts/p5_evaluate.py --predict results/p5/predict_v1.json --training <assembly results.json> --info <all six info results> --out results/p5/confirmatory_v1.json` and `scripts/p5_secondary.py` with the same inputs (`--out results/p5/secondary_v1.json`). Still to write: the descriptive analyses of §7 (lensing-blind floor, worst group, paired flips, ideal-observer ceiling); selective accuracy must use the frozen R0-validation coverage threshold (re-audit L9).

## Open questions for Srijeet
1. `prereg-v1`, `prereg-v1-a1` and `prereg-v1-a2` were created under your standing delegation (D-089 quotes it). Tags are never moved; further changes are dated amendments.
2. Your `_to fill_` explanations in `docs/decisions.md` (D-052 onward) are still needed to defend the plan; they do not block the runs.
3. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 follow-up if no reply.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p4-info-sealed-v1-a1`, `-a2`, `-b`, `-d` (CPU, pushed 21 Nov 16:20 IST, version 1): RUNNING; outputs to `results/kaggle/p4_info_sealed_v1_<x>/v1/`. Their launchers in the repo now also check the tag commit (L-5); version 1 on Kaggle predates that check but runs the same pinned code.
- `lenser-p4-final-v1-s1-resnet18`, `-s2-resnet18-pt`, `-s3-vit-a`, `-s4-vit-b` (GPU), `-assemble` (CPU): pinned to `a173c27`, NOT pushed.
- Sealed images: kernel outputs `lenser-p4-ladder-v1-gen-a`, `-gen-f6a`, `-gen-f6b`, `-gen-f5x`, datasets `lenser-ladder-cosmos-z`, `lenser-ladder-genb-z`. Never push new versions of those kernels.
- Code bundle `srijeetbanerjee/lenser-src`: main at `b159d61` with tag `prereg-v1` (enough for training: the launchers check out `a173c27`).

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/QA_2026-11-21_D087_D091.md`: H-1, H-2, M-1, M-2, L-1 to L-3, L-5, L-7, L-9 fixed (D-094); L-4 and L-8 recorded; L-6 closed (D-096).
- `docs/audits/P4_D085_check_2026-11-21.md`: all fixed (D-088).
- `docs/audits/P4_prep_reaudit.md`: L9 carried to the §7 descriptive script (S2 already uses equal-mass bins); L10 carried.
- `docs/audits/QA_2026-11-21_D092_D096.md`: M-1 to M-6 and L-1 to L-10 fixed or answered (D-097). One full-suite run under load had a single failure that did not recur in two reruns (likely the pyHalo cache test, D-085).

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Never move or re-create `prereg-v1` or its amendment tags `prereg-v1-a1`, `-a2`, `-a3`. `models-frozen-v1` goes on a strictly later commit.
- Long runs: from a frozen clone (D-093). A run whose code fingerprint changes is written but marked dirty.
- Kaggle: at most 2 GPU sessions at once; resume only from zipped datasets; a timed-out kernel cannot be attached.
- Heavy CPU work: Kaggle CPU, or the Mac at most 4 workers with `caffeinate -i` and on power (run e uses 4 now).

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
cd ~/Desktop/Lenser_runs && PYTHONPATH=$PWD/src caffeinate -i ~/Desktop/Lenser/.venv/bin/python scripts/p3_information.py configs/p4_info_sealed_v1_e.yaml results/p4/info_sealed_v1_e.json --checkpoint-dir ~/Desktop/Lenser/data/cache/info_chunks/info_sealed_v1_e   # resumable, if it stopped
```
