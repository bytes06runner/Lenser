# HANDOFF
Updated: 2026-11-15 19:33 IST | Account: B | Phase: P3 (in progress: full baseline jobs running on Kaggle T4) | Last commit: b5cb51c (handoff commit follows)

## Done this session
- P2 closed (D-028). P3 approved by Srijeet (2026-11-15), with standing approval to run Kaggle jobs: big tasks on a Kaggle **GPU** only, never a Kaggle CPU session (D-029).
- P3 code: `src/lenser/{data,models,train,metrics,baselines,registry}.py`; Kaggle job folders `kaggle/jobs/p3_smoke`, `p3_baselines_kaggle`, `p3_baselines_sim` (bundle mode, D-029); configs `configs/p3_*.yaml` with comparison tolerances fixed before training (D-030); published numbers extracted by script (`results/p3/published_baselines.json`).
- Python range widened to 3.11-3.13 because Kaggle runs 3.13 (D-031); CI tests both.
- Kaggle smoke run PASSED on a T4 (`results/kaggle/p3_smoke/20261115-1930_075f356/`; clean provenance; manifest of the Kaggle copy re-verified on Kaggle).
- `docs/roadmap.md`: progress overview and when to email / open PRs. `docs/learning/P3_explained.md` (draft).

## In progress (exact files/functions, what is half-finished)
- **Kaggle jobs running (pinned to `18ba9ca`):**
  - `srijeetbanerjee/lenser-p3-baselines-kaggle` (Kaggle copy, ResNet-18 + ViT-Tiny, 3 seeds; estimate 1-1.5 GPU-hours) was RUNNING at 19:33 IST.
  - `srijeetbanerjee/lenser-p3-baselines-sim` (simulator Model I recipe, 114k images generated on Kaggle, 3 seeds each; estimate 3.5-4 GPU-hours) was QUEUED.
  - If a job sits in QUEUED for long, re-push it: `uvx --with six kaggle kernels push -p kaggle/jobs/<job> --accelerator NvidiaTeslaT4`. That unstuck the smoke run.
- After they finish: pull outputs, commit `results.json`, write the P3 comparison and gate verdict.

## Next 3 steps (concrete commands)
1. Pull: `uvx --with six kaggle kernels output srijeetbanerjee/lenser-p3-baselines-kaggle -p <tmp>`, then copy `<tmp>/p3_baselines_kaggle_v1/results.json` to `results/kaggle/p3_baselines_kaggle/<YYYYMMDD-HHMM>_18ba9ca/p3_baselines_kaggle_v1/`. Keep `models/` and `logits/` locally under `models/p3/...` (gitignored) and record their SHA-256 (already in results.json). Same for the sim job.
2. If a job ran out of time: add its own output as `kernel_sources` in kernel-metadata.json and re-push; finished chunks are restored (`lenser.baselines._restore`).
3. Write a P3 report page generated from both results files (comparisons and their pre-stated tolerances), then run the P3 audit.

## Open questions for Srijeet
1. D-019: was the 2026-11-15 instruction your approval of P1?
2. OK to download about 1 MB from the second mirror `dmitriizagorulia/gsoc-deeplense-common` to compare with our manifest?
3. EMAIL-002 (data links) can be sent any time (see `docs/roadmap.md`); EMAIL-001 after P5 results.
4. Rotate the Kaggle API token that was pasted in chat (it was not stored or used; `~/.kaggle` credentials were used).

## Kaggle jobs (name, status, where outputs go)
- `lenser-p3-smoke`: COMPLETE (pass), outputs in `results/kaggle/p3_smoke/20261115-1930_075f356/`.
- `lenser-p3-baselines-kaggle`: RUNNING; outputs go to `results/kaggle/p3_baselines_kaggle/<run_id>/`.
- `lenser-p3-baselines-sim`: QUEUED; outputs go to `results/kaggle/p3_baselines_sim/<run_id>/`.
- Code dataset: `srijeetbanerjee/lenser-src` (private; `lenser.bundle` = git bundle of `main`; refresh before pinning a newer commit).

## Verification status (last audit file, PASS/FAIL items outstanding)
- P2: `docs/audits/P2_audit.md` and `P2_recheck.md`; closed (D-028).
- P3: no audit yet (phase not finished). `make test`: 220 passed, 1 skipped (Python 3.11); the suite also passed on Python 3.13 with all extras.

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Never edit a config after its committed run. New sims must be registered in `configs/split_registry.yaml` first (append-only).
- P3 test sets are NOT the P4 sealed sets: P4 needs new seeds and split ids for its sealed rungs.
- Kaggle jobs can sit in QUEUED indefinitely; re-push. Kaggle Python is 3.13 (D-031).
- The Kaggle copy has unverified provenance: comparison use only.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim,ml]"
make test
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3-baselines-kaggle
uvx --with six kaggle kernels status srijeetbanerjee/lenser-p3-baselines-sim
```
