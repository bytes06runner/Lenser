"""The work of one Kaggle job (template). Runs from a git checkout, locally or on Kaggle.

Copy the folder, then edit CONFIG, SEED, DATASET_VERSION, do_chunk() and combine().

What it does:
  1. restores finished chunks from a previous run (only chunks with the SAME
     config, seed, commit, uncommitted-edits fingerprint and dataset version;
     anything else is skipped);
  2. runs every chunk that is not done yet, saving each one as it finishes;
  3. stops cleanly when the time budget is used up (re-run to resume);
  4. when all chunks are done, writes <out>/results.json with full provenance.

Output layout (same locally and on Kaggle):
  <out>/results.json
  <out>/checkpoints/<chunk>.json

Local test:
  python kaggle/jobs/_template/job.py --out /tmp/lenser_job --allow-dirty
"""

from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path

# ---- edit these per job -------------------------------------------------------
CONFIG = {"job": "template", "n_chunks": 3, "n_per_chunk": 1000}
SEED = 0
# DATASET_VERSION goes into every chunk stamp and results file. It must change whenever the
# input data changes: include the dataset name, version AND its SHA-256 from docs/data_cards.md
# (e.g. "deeplense-model-II v1 sha256:ab12..."). The stamp cannot see data it is not told about.
DATASET_VERSION = "none (template demo)"
# Kaggle ends sessions after a time limit (12 h when last checked; re-check the
# current limit on Kaggle before the first real job). Stop with margin.
MAX_SECONDS = 11 * 3600
# -------------------------------------------------------------------------------

THIS_FILE = Path(__file__).resolve()


def chunk_ids(config: dict) -> list[str]:
    return [f"chunk{i:03d}" for i in range(config["n_chunks"])]


def do_chunk(chunk_id: str, config: dict, seed: int) -> dict:
    """The actual work for one chunk. DEMO ONLY: mean of seeded random numbers."""
    import numpy as np

    index = int(chunk_id.removeprefix("chunk"))
    rng = np.random.default_rng([seed, index])  # each chunk gets its own random stream
    x = rng.standard_normal(config["n_per_chunk"])
    return {"chunk": chunk_id, "n": int(x.size), "mean": float(x.mean())}


def combine(chunks: list[dict]) -> dict:
    n = sum(c["n"] for c in chunks)
    return {"n_total": n, "mean_total": sum(c["mean"] * c["n"] for c in chunks) / n}


def restore_checkpoints(source: Path, ckpt_dir: Path, stamp: dict) -> tuple[int, int]:
    """Copy matching chunk files from a previous run's output (e.g. /kaggle/input/*/checkpoints/)."""
    from lenser.checkpoint import read_stamp

    restored = skipped = 0
    for prev in sorted(source.glob("*/checkpoints/*.json")):
        target = ckpt_dir / prev.name
        if target.exists():
            continue
        if read_stamp(prev) == stamp:
            shutil.copy2(prev, target)
            restored += 1
        else:
            skipped += 1
    return restored, skipped


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(THIS_FILE.parents[3]), help="git checkout to run from")
    ap.add_argument("--out", required=True, help="output folder")
    ap.add_argument("--restore-from", default=None, help="folder holding previous runs' outputs")
    ap.add_argument("--allow-dirty", action="store_true", help="local debugging only")
    args = ap.parse_args(argv)

    repo = Path(args.repo)
    sys.path.insert(0, str(repo / "src"))
    from lenser import provenance
    from lenser.checkpoint import ChunkCheckpoint, make_stamp
    from lenser.results_io import write_results

    out = Path(args.out)
    stamp = make_stamp(
        config_sha256=provenance.config_sha256(CONFIG),
        seed=SEED,
        git_commit=provenance.git_commit(repo),
        worktree=provenance.worktree_fingerprint(repo),
        dataset_version=DATASET_VERSION,
    )
    ckpt = ChunkCheckpoint(out / "checkpoints", stamp)
    if args.restore_from:
        restored, skipped = restore_checkpoints(Path(args.restore_from), ckpt.root, stamp)
        print(f"restored {restored} checkpoint(s), skipped {skipped} with a different stamp")

    t0 = time.monotonic()
    ids = chunk_ids(CONFIG)
    for cid in ckpt.pending(ids):
        if time.monotonic() - t0 > MAX_SECONDS:
            print("time budget reached; re-run this job to resume")
            return 0
        ckpt.save(cid, do_chunk(cid, CONFIG, SEED))
        print(f"done {cid}")

    prov = provenance.collect(
        seed=SEED, config=CONFIG, dataset_version=DATASET_VERSION,
        entry_point=THIS_FILE, repo_root=repo,
    )
    path = write_results(
        out / "results.json",
        results=combine([ckpt.load(c) for c in ids]),
        provenance=prov,
        allow_dirty=args.allow_dirty,
    )
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
