# Kaggle jobs

Anything heavier than ~5 minutes on the MacBook Air runs here (CLAUDE.md, rule 9).
One folder per job. Never commit Kaggle or GitHub credentials.

## Make a new job

1. `cp -r kaggle/jobs/_template kaggle/jobs/<job_name>`
2. In `kernel-metadata.json`: set `id` to `srijeetbanerjee/lenser-<job_name>` and `title` to `lenser-<job_name>`.
   Set `enable_gpu` to `true` only if the job needs a GPU.
3. In `run.py`: set `JOB_NAME`, `CONFIG`, `SEED`, `DATASET_VERSION`, and replace `do_chunk()` / `combine()`.
4. Commit and push, then set `PINNED_COMMIT` to that full commit hash, commit again.
   (The job runs the code at the pinned commit, not whatever is on `main` later.)
5. Test locally first: `python kaggle/jobs/<job_name>/run.py --local --out /tmp/<job_name> --allow-dirty`.
6. Write the GPU-hour estimate in `docs/HANDOFF.md` and **wait for Srijeet's approval** before a full run.

## One-time setup

- Kaggle CLI on the Mac: `uv tool install kaggle`, API token in `~/.kaggle/kaggle.json` (never in the repo).
- The Lenser repo is private, so the job needs a Kaggle Secret named `GITHUB_TOKEN`:
  a fine-grained GitHub token with **read-only Contents access to bytes06runner/Lenser only**.
  In the Kaggle editor: Add-ons → Secrets → attach it to the notebook.

## Run, resume, pull back

```bash
kaggle kernels push -p kaggle/jobs/<job_name>
kaggle kernels status srijeetbanerjee/lenser-<job_name>
kaggle kernels output srijeetbanerjee/lenser-<job_name> -p results/kaggle/<job_name>/<run_id>
```

- `<run_id>` = `YYYYMMDD-HHMM_<short commit>`.
- **Resume:** Kaggle starts every run with an empty `/kaggle/working`. To resume, add the previous
  run's output as an input (`kernel_sources: ["srijeetbanerjee/lenser-<job_name>"]`) and push again;
  `run.py` copies finished chunk files from `/kaggle/input/*/outputs/<job>/checkpoints/` and only
  computes the missing chunks.
- After pulling, commit `results/kaggle/<job_name>/<run_id>/results.json` (checkpoints are gitignored).
