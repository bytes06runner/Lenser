"""Kaggle job template for lenser (hard rule 9).

Copy this folder to kaggle/jobs/<job_name>/, then edit JOB_NAME, PINNED_COMMIT,
CONFIG and do_chunk(). See kaggle/jobs/README.md for the full workflow.

What it does on Kaggle:
  1. clones bytes06runner/Lenser and checks out PINNED_COMMIT exactly
     (private repo: needs a Kaggle Secret called GITHUB_TOKEN, read-only scope);
  2. installs the package from that checkout;
  3. restores checkpoints from a previous run attached as input, if any;
  4. runs every chunk that is not done yet, saving each one as it finishes;
  5. stops cleanly before Kaggle's time limit (re-run to resume);
  6. when all chunks are done, writes one results JSON with full provenance.

Local test (no clone, no Kaggle, uses this checkout):
  python kaggle/jobs/_template/run.py --local --out /tmp/lenser_job
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

# ---- edit these per job -------------------------------------------------------
JOB_NAME = "template"
PINNED_COMMIT = "REPLACE_WITH_FULL_40_CHARACTER_COMMIT_SHA"
REPO = "github.com/bytes06runner/Lenser.git"
CONFIG = {"job": JOB_NAME, "n_chunks": 3, "n_per_chunk": 1000}
SEED = 0
DATASET_VERSION = "none (template demo)"
MAX_SECONDS = 11 * 3600  # Kaggle sessions end at 12 h; stop with margin
# -------------------------------------------------------------------------------

KAGGLE_WORK = Path("/kaggle/working")
KAGGLE_INPUT = Path("/kaggle/input")


def chunk_ids(config: dict) -> list[str]:
    return [f"chunk{i:03d}" for i in range(config["n_chunks"])]


def do_chunk(chunk_id: str, config: dict, seed: int) -> dict:
    """The actual work for one chunk. DEMO ONLY: mean of seeded random numbers."""
    import numpy as np

    index = int(chunk_id.removeprefix("chunk"))
    rng = np.random.default_rng([seed, index])  # each chunk gets its own stream
    x = rng.standard_normal(config["n_per_chunk"])
    return {"chunk": chunk_id, "n": int(x.size), "mean": float(x.mean())}


def combine(chunks: list[dict]) -> dict:
    n = sum(c["n"] for c in chunks)
    return {"n_total": n, "mean_total": sum(c["mean"] * c["n"] for c in chunks) / n}


def _run(cmd: list[str], **kw) -> None:
    subprocess.run(cmd, check=True, **kw)


def setup_on_kaggle() -> Path:
    if not re.fullmatch(r"[0-9a-f]{40}", PINNED_COMMIT):
        sys.exit("PINNED_COMMIT must be a full 40-character commit hash")
    from kaggle_secrets import UserSecretsClient  # only exists on Kaggle

    token = UserSecretsClient().get_secret("GITHUB_TOKEN")
    repo_dir = KAGGLE_WORK / "Lenser"
    if not repo_dir.exists():
        # The token is passed in the URL but never printed.
        _run(["git", "clone", "-q", f"https://x-access-token:{token}@{REPO}", str(repo_dir)],
             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _run(["git", "-C", str(repo_dir), "checkout", "-q", PINNED_COMMIT])
    head = subprocess.run(["git", "-C", str(repo_dir), "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()
    if head != PINNED_COMMIT:
        sys.exit(f"checked out {head}, expected {PINNED_COMMIT}")
    _run([sys.executable, "-m", "pip", "install", "-q", "-e", str(repo_dir)])
    os.environ["LENSER_GIT_COMMIT"] = PINNED_COMMIT
    sys.path.insert(0, str(repo_dir / "src"))
    return repo_dir


def restore_checkpoints(ckpt_dir: Path) -> int:
    """Copy chunk files from a previous run's output attached under /kaggle/input."""
    restored = 0
    if not KAGGLE_INPUT.exists():
        return 0
    for prev in KAGGLE_INPUT.glob(f"*/outputs/{JOB_NAME}/checkpoints/*.json"):
        target = ckpt_dir / prev.name
        if not target.exists():
            shutil.copy2(prev, target)
            restored += 1
    return restored


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", action="store_true", help="use this checkout; do not clone")
    ap.add_argument("--out", default=None, help="output root (default /kaggle/working/outputs)")
    ap.add_argument("--allow-dirty", action="store_true", help="local debugging only")
    args = ap.parse_args(argv)

    if args.local:
        repo_dir = Path(__file__).resolve().parents[3]
        sys.path.insert(0, str(repo_dir / "src"))
    else:
        repo_dir = setup_on_kaggle()

    from lenser import provenance
    from lenser.checkpoint import ChunkCheckpoint
    from lenser.results_io import write_results

    out_root = Path(args.out) if args.out else KAGGLE_WORK / "outputs"
    job_dir = out_root / JOB_NAME
    ckpt = ChunkCheckpoint(job_dir / "checkpoints")
    if not args.local:
        print(f"restored {restore_checkpoints(ckpt.root)} checkpoint(s)")

    t0 = time.monotonic()
    ids = chunk_ids(CONFIG)
    for cid in ckpt.pending(ids):
        if time.monotonic() - t0 > MAX_SECONDS:
            print("time budget reached; re-run this job to resume")
            return 0
        ckpt.save(cid, do_chunk(cid, CONFIG, SEED))
        print(f"done {cid}")

    prov = provenance.collect(seed=SEED, config=CONFIG, dataset_version=DATASET_VERSION, repo_root=repo_dir)
    path = write_results(
        job_dir / "results.json",
        results=combine([ckpt.load(c) for c in ids]),
        provenance=prov,
        allow_dirty=args.allow_dirty,
    )
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
