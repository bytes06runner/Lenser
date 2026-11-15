# HANDOFF
Updated: 2026-11-16 00:45 IST | Account: A | Phase: P3 (in progress: simulator job running, v2 diagnostic waiting for a Kaggle GPU slot) | Last commit: 9042007 (handoff commit follows)

## Done this session
- Kaggle-copy baselines v1 pulled and committed (`results/kaggle/p3_baselines_kaggle/20261115-2133_18ba9ca/`). ResNet-18 is OUTSIDE its pre-stated tolerance (about 20 points below the published value); ViT-Tiny has no published counterpart. Weights and logits are in `models/p3/p3_baselines_kaggle_v1/` (gitignored; hashes match results.json).
- D-032 (diagnosis and options) → Srijeet chose the v2 diagnostic after a methods review → D-033.
- Methods review `docs/research/P3_methods_review.md`; 15 method papers added via `configs/p1_lit_search_v3.yaml` (66 bib entries, all pass the online check).
- Code (tests: 248 passed, 2 skipped): recipe options in `lenser.train`; `resnet18_pt` in `lenser.models`; new `lenser.uncertainty` (calibration estimators, risk-coverage areas, temperature scaling, ensembles) and `lenser.stats` (bootstrap, McNemar, Holm); baselines record these as descriptive extras; `scripts/p3_report.py` for the P3 page.
- v2 diagnostic config and job (`configs/p3_baselines_kaggle_v2.yaml`, `kaggle/jobs/p3_baselines_kaggle_v2`, pinned to `e98efc9`); code bundle on Kaggle refreshed (main at `aaa9abc`).

## In progress (exact files/functions, what is half-finished)
- `srijeetbanerjee/lenser-p3-baselines-sim` (version 2 of the kernel, pinned `18ba9ca`): RUNNING since about 21:35 IST on 2026-11-15; estimate 3.5-4 GPU-hours.
- `srijeetbanerjee/lenser-p3-baselines-kaggle-v2`: **NOT YET PUSHED.** Kaggle refused with *Maximum batch GPU session count of 2 reached* (the running simulator job plus, probably, its stale queued first version). Push it when a slot frees:
  `uvx --with six kaggle kernels push -p kaggle/jobs/p3_baselines_kaggle_v2 --accelerator NvidiaTeslaT4`
  Estimate about 2 GPU-hours. If the stale queued session never clears, Srijeet can cancel it on kaggle.com (the "..." menu in the Active Events panel).
- `scripts/p3_report.py` knows the v1 Kaggle job and the simulator job only; add the v2 job when its results exist.

## Next 3 steps (concrete commands)
1. Simulator job: `uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3-baselines-sim`; when COMPLETE pull with `kaggle kernels output ... -p <scratch>`, copy `p3_baselines_sim_v1/results.json` to `results/kaggle/p3_baselines_sim/<YYYYMMDD-HHMM>_18ba9ca/p3_baselines_sim_v1/`, weights and logits to `models/p3/p3_baselines_sim_v1/`, check hashes, commit.
2. v2 job: push (command above), wait, pull the same way into `results/kaggle/p3_baselines_kaggle_v2/<run_id>/p3_baselines_kaggle_v2/` and `models/p3/p3_baselines_kaggle_v2/`.
3. Extend `scripts/p3_report.py` (+ test) with the v2 job, generate `docs/generated/P3_evidence.md`, write the gate verdict (v1 outside tolerance; v2 explains it or not), propose the final simulator training run (recipe, 5 seeds, GPU estimate) for Srijeet's approval, then run the P3 audit.

## Open questions for Srijeet
1. After v2: approve a final 5-seed training run of the study models on the simulator (estimate to follow)?
2. D-019: was the 2026-11-15 instruction your approval of P1?
3. OK to download about 1 MB from the second mirror `dmitriizagorulia/gsoc-deeplense-common` to compare with our manifest?
4. EMAIL-002 (data links) can be sent any time; EMAIL-001 after P5 results (`docs/roadmap.md`).
5. Rotate the Kaggle API token that was pasted in chat (not stored or used).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p3-smoke`: COMPLETE (pass).
- `lenser-p3-baselines-kaggle`: COMPLETE; results committed (see above).
- `lenser-p3-baselines-sim`: RUNNING; outputs go to `results/kaggle/p3_baselines_sim/<run_id>/`.
- `lenser-p3-baselines-kaggle-v2`: waiting to be pushed; outputs go to `results/kaggle/p3_baselines_kaggle_v2/<run_id>/`.
- Code dataset `srijeetbanerjee/lenser-src` (private): bundle of `main` at `aaa9abc`. Refresh before pinning a newer commit: `git bundle create <dir>/lenser.bundle main`, a `dataset-metadata.json` with `{"id": "srijeetbanerjee/lenser-src", "title": "lenser-src", "licenses": [{"name": "other"}]}`, then `uvx --with six kaggle datasets version -p <dir> -m "main at <sha>"`.
- Kaggle limit: 2 GPU batch sessions at once per account.

## Verification status (last audit file, PASS/FAIL items outstanding)
- P2 closed (D-028). P3: no audit yet (phase not finished).
- Gate status: v1 comparison on the Kaggle copy is OUTSIDE TOLERANCE; explanation pending the v2 diagnostic (post hoc, labelled as such). Simulator comparison pending.
- `make test`: 248 passed, 2 skipped. `make verify-bib-online`: 66 entries, 0 failing.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- v2 is POST HOC: never present it as the pre-stated gate test; v1 stays in the record.
- The new estimators in `lenser.uncertainty` are candidates; P4 fixes the confirmatory ones. Looking at v1 in-distribution logits is fine; no shifted test set exists yet.
- The simulator job uses the v1 ResNet recipe, so its ResNet-18 may be under-trained too; read its histories before using it.
- Literature results now live in `results/p1/lit_search_v3.json`; bib key `hendrycks2019` is now `hendrycks2019b`.
- Never edit a committed config; new sims must be registered in `configs/split_registry.yaml` first.
- Do not run two accounts in this folder at once (both would push the same jobs).

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml]"
make test
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3-baselines-sim
uvx --with six kaggle kernels push -p kaggle/jobs/p3_baselines_kaggle_v2 --accelerator NvidiaTeslaT4
```
