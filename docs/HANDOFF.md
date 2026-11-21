# HANDOFF
Updated: 2026-11-21 16:45 IST | Account: A | Phase: P4: prereg-v1 tagged and pushed; information runs on the sealed lenses running; final GPU training waits for Kaggle GPU (22 Nov) | Last commit: see `git log -1`

## Done this session (21 Nov, afternoon; Srijeet delegated every decision: "take all the decisions by yourself ... don't wait for my decisions")
- **Pre-registration locked: tag `prereg-v1` on commit `a173c27`, pushed (D-089).** Draft banner removed. Before the tag: check of D-085 passed (`docs/audits/P4_D085_check_2026-11-21.md`, no high/medium defect), its seven low items fixed (D-088); second copy of the four real-galaxy rungs verified (`results/p4/sealed_copies_v2.json`), so every sealed set has two verified copies; all 21 sealed sets re-verified against the seals stored at the tag.
- **Fresh-clone test and GitHub CI fixed (D-090):** 26 tests needing the simulator packages now skip on a base install; CI had failed since 15 Nov for this reason and is green again from `a173c27`.
- **Information runs started (D-087):** Kaggle CPU jobs a1, a2, b, d (`kaggle/jobs/p4_info_sealed_v1_*`, pinned to `a173c27`); c then e on the Mac (4 workers, `caffeinate -i`).
- **All nine Kaggle launchers pinned to `a173c27`**; code bundle on Kaggle refreshed WITH the tag.
- **P5 evaluation script written and tested (D-091):** `scripts/p5_evaluate.py` (19 tests from files; temperatures from R0 validation only; hashes and row order checked); reproduces the in-memory reference inside the dry run.
- `make test`: 484 passed, 1 skipped (Mac, all extras). `make clean-clone-test`: passed (base install).

## In progress (exact files/functions, what is half-finished)
1. **Mac information runs:** `scripts/p3_information.py configs/p4_info_sealed_v1_c.yaml results/p4/info_sealed_v1_c.json --checkpoint-dir data/cache/info_chunks/info_sealed_v1_c`, then the same for `e` (one shell loop). Resumable: re-run the same command; finished blocks in `data/cache/info_chunks/` are reused if their stamp matches. When each finishes, commit its results file (clean tree; do not edit tracked code while they run, or the results are dirty).
2. **Kaggle CPU information jobs** `lenser-p4-info-sealed-v1-{a1,a2,b,d}`: running. When COMPLETE: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p4-info-sealed-v1-<x> -p results/kaggle/p4_info_sealed_v1_<x>/v1`, keep `info_sealed_v1_<x>.json` (+ log), commit. If one times out (12 h): zip its `info_sealed_v1_<x>.json.chunks/` into a private dataset, add it to that job's `dataset_sources`, push again (job.py restores matching blocks from `/kaggle/input`).
3. **Code QA of D-087 to D-091** (independent reviewer) running: report will be `docs/audits/QA_2026-11-21_D087_D091.md`; fix any FAIL.

## Next 3 steps (concrete commands)
1. **Final training on Kaggle GPU (22 Nov, when GPU quota is back; Srijeet approved compute):** follow `kaggle/jobs/p4_final_v1/README.md`. Launchers are already pinned and the bundle has the tag. `uvx --with six kaggle kernels push -p kaggle/jobs/p4_final_v1_s1_resnet18` and `..._s2_resnet18_pt` (with the GPU accelerator flag the README names), then s3, s4 when two finish, then `p4_final_v1_assemble` (CPU).
2. **Freeze:** pull the assembly output into `results/kaggle/p4_final_v1/<run>/` and the weights into `models/p4_final_v1/`, `scripts/p4_freeze_models.py <results.json> models/p4_final_v1 --write`, commit, `git tag -a models-frozen-v1` on that later commit, push the tag.
3. **P5:** `scripts/p5_predict.py configs/p4_ladder_v1.yaml results/p5/logits results/p5/predict_v1.json` (Mac MPS), commit, then `scripts/p5_evaluate.py --predict results/p5/predict_v1.json --training <assembly results.json> --info <all six info results> --out results/p5/confirmatory_v1.json`. Then the secondary-analysis script (S1-S5, §7), which must pass `binning="equal_mass"` and the frozen R0-validation coverage threshold (re-audit L9).

## Open questions for Srijeet
1. The tag was created under your standing delegation (D-089 quotes it). It cannot be moved; any change to the plan is now a dated, post-hoc amendment.
2. Your `_to fill_` explanations in `docs/decisions.md` (D-052 onward) are still needed to defend the plan; they do not block the runs.
3. Carried: D-019, second-mirror check, rotate the Kaggle token pasted in chat earlier; EMAIL-002 follow-up if no reply.
4. Follow-up (D-090): a CI job with the `sim` extra, so physics tests also run on Linux.

## Kaggle jobs (name, status, where outputs go)
- `lenser-p4-info-sealed-v1-a1`, `-a2`, `-b`, `-d` (CPU, pushed 21 Nov 16:20 IST): RUNNING; outputs to `results/kaggle/p4_info_sealed_v1_<x>/v1/`.
- `lenser-p4-final-v1-s1-resnet18`, `-s2-resnet18-pt`, `-s3-vit-a`, `-s4-vit-b` (GPU), `-assemble` (CPU): pinned to `a173c27`, NOT pushed (waiting for GPU quota).
- Sealed images: kernel outputs `lenser-p4-ladder-v1-gen-a`, `-gen-f6a`, `-gen-f6b`, `-gen-f5x`, datasets `lenser-ladder-cosmos-z`, `lenser-ladder-genb-z`. Never push new versions of those kernels.
- Code bundle `srijeetbanerjee/lenser-src`: main at `b159d61` with tag `prereg-v1`.

## Verification status (last audit file, PASS/FAIL items outstanding)
- `docs/audits/P4_D085_check_2026-11-21.md`: all three re-check FAILs fixed; L-1 to L-7 fixed (D-088).
- `docs/audits/P4_prep_reaudit.md`: L9 (equal-mass ECE and frozen coverage threshold) carried to the P5 secondary-analysis script; L10 carried.
- `docs/audits/QA_2026-11-21_D087_D091.md`: running at handoff.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Never move or re-create `prereg-v1` (`git tag -f` forbidden). `models-frozen-v1` goes on a strictly later commit.
- Results scripts refuse a dirty tree: while the Mac runs c/e, do not leave edited tracked files in `src/ scripts/ kaggle/ configs/ notebooks/` when a results file is written (commit edits first; the run's code fingerprint is stamped at its start).
- Kaggle: at most 2 GPU sessions at once; resume only from zipped datasets; a timed-out kernel cannot be attached.
- Heavy CPU work: Kaggle CPU, or the Mac at most 4 workers with `caffeinate -i` and on power.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml,halo]"
make test
for x in c e; do caffeinate -i .venv/bin/python scripts/p3_information.py configs/p4_info_sealed_v1_$x.yaml results/p4/info_sealed_v1_$x.json --checkpoint-dir data/cache/info_chunks/info_sealed_v1_$x || break; done   # resumable
```
