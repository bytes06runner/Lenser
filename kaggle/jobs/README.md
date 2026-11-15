# Kaggle jobs

Anything heavier than ~5 minutes on the MacBook Air runs here (CLAUDE.md, rule 9).
One folder per job. Never commit Kaggle or GitHub credentials.

## How a job is built

| File | Pushed to Kaggle? | What it does |
|---|---|---|
| `launch.py` | yes (the kernel's `code_file`) | clones the repo into `/tmp/Lenser`, checks out `PINNED_COMMIT`, installs, runs `job.py` **from that checkout** |
| `job.py` | no (runs from the checkout) | the actual work: config, chunks, checkpoints, results with provenance |
| `kernel-metadata.json` | yes | Kaggle kernel settings |

Because `job.py` is executed from the pinned checkout, the code that ran is exactly the
code at `PINNED_COMMIT`, and provenance records it as such. Editing `job.py` later
changes nothing until you pin a new commit.

## Make a new job

1. `cp -r kaggle/jobs/_template kaggle/jobs/<job_name>`
2. `kernel-metadata.json`: `id` = `srijeetbanerjee/lenser-<job_name>`, `title` = `lenser-<job_name>`.
   `enable_gpu: true` only if the job needs a GPU.
3. `job.py`: set `CONFIG`, `SEED`, `DATASET_VERSION` (name + version + SHA-256 from `docs/data_cards.md`;
   if the data changes and this string does not, old chunks would be reused); replace `do_chunk()` / `combine()`.
4. `launch.py`: set `JOB_DIR = "kaggle/jobs/<job_name>"`.
5. Test locally: `.venv/bin/python kaggle/jobs/<job_name>/job.py --out /tmp/<job_name> --allow-dirty`.
6. Commit and push `job.py`. Put that full commit hash in `launch.py` as `PINNED_COMMIT`, commit and push again.
7. Write the GPU-hour estimate in `docs/HANDOFF.md` and **wait for Srijeet's approval** before a full run.

## One-time setup

- Kaggle CLI on the Mac: `uv tool install kaggle`; API token in `~/.kaggle/kaggle.json` (never in the repo).
- The Lenser repo is private, so the job needs a Kaggle Secret named `GITHUB_TOKEN`:
  a fine-grained GitHub token with **read-only Contents access to bytes06runner/Lenser only**.
  In the Kaggle editor: Add-ons → Secrets → attach it to the notebook. `launch.py` sends it
  as an HTTP header, so it is never written into a URL, `.git/config` or the kernel output.

## Run, resume, pull back

```bash
kaggle kernels push -p kaggle/jobs/<job_name>
kaggle kernels status srijeetbanerjee/lenser-<job_name>
kaggle kernels output srijeetbanerjee/lenser-<job_name> -p results/kaggle/<job_name>/<run_id>
```

- Outputs on Kaggle: `/kaggle/working/results.json` and `/kaggle/working/checkpoints/*.json`.
  After pulling they should be at `results/kaggle/<job_name>/<run_id>/results.json` (+ `checkpoints/`).
- `<run_id>` = `YYYYMMDD-HHMM_<short commit>`.
- **Resume:** each Kaggle run starts with an empty `/kaggle/working`. Add the previous run's
  output as an input (`kernel_sources: ["srijeetbanerjee/lenser-<job_name>"]`) and push again;
  `job.py` copies finished chunks from `/kaggle/input/*/checkpoints/` **only if** they were
  made with the same config, seed, commit, code state and dataset version, and computes the rest.
- Commit `results/kaggle/<job_name>/<run_id>/results.json` (checkpoints and `*.log` run logs are gitignored;
  read a log before ever committing it).

**Not yet verified on Kaggle** (check on the first smoke job and update this file): the exact
folder layout `kaggle kernels output` produces, where Kaggle mounts an attached kernel's output
under `/kaggle/input/`, and the current session time limit used for `MAX_SECONDS` in `job.py`.
