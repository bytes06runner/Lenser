"""Kaggle launcher for lenser job p4_ladder_v1_disjoint_v2, BUNDLE MODE (decisions D-029, D-072, D-079). This file is pushed to Kaggle.

No science code. It only:
  1. finds lenser.bundle in an attached private Kaggle dataset (srijeetbanerjee/lenser-src);
  2. clones it into /tmp/Lenser, checks out PINNED_COMMIT exactly and verifies it;
  3. installs the package from that checkout (extras: "[sim,halo]");
  4. runs kaggle/jobs/p4_ladder_v1_disjoint/job.py FROM THE CHECKOUT with JOB_ARGS, so the code that runs is the code at PINNED_COMMIT.
Edit only PINNED_COMMIT.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

JOB_SCRIPT = "kaggle/jobs/p4_ladder_v1_disjoint/job.py"
JOB_ARGS = ["--train-hashes", "results/p4/final_data_hashes_v1.json", "results/p4/fix_data_hashes_v1.json",
            "--out-name", "disjoint_v2.json"]
PINNED_COMMIT = "43a76879b8f5dee100f53a219efc125f4d6d4db2"
EXTRAS = "[sim,halo]"
CLONE_DIR = Path("/tmp/Lenser")
OUT_DIR = Path("/kaggle/working")
INPUT_DIR = Path("/kaggle/input")


def main() -> int:
    if not re.fullmatch(r"[0-9a-f]{40}", PINNED_COMMIT):
        sys.exit("PINNED_COMMIT must be a full 40-character commit hash")
    bundles = sorted(INPUT_DIR.rglob("lenser.bundle"))
    if len(bundles) != 1:
        sys.exit(f"expected exactly one lenser.bundle under {INPUT_DIR}, found {[str(b) for b in bundles]}")
    if not CLONE_DIR.exists():
        subprocess.run(["git", "clone", "-q", str(bundles[0]), str(CLONE_DIR)], check=True)
    subprocess.run(["git", "-C", str(CLONE_DIR), "checkout", "-q", PINNED_COMMIT], check=True)
    head = subprocess.run(["git", "-C", str(CLONE_DIR), "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()
    if head != PINNED_COMMIT:
        sys.exit(f"checked out {head}, expected {PINNED_COMMIT}")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", f"{CLONE_DIR}{EXTRAS}"], check=True)
    print(f"running {JOB_SCRIPT} {JOB_ARGS} at {head}", flush=True)
    cmd = [sys.executable, str(CLONE_DIR / JOB_SCRIPT), "--repo", str(CLONE_DIR), "--out", str(OUT_DIR),
           "--restore-from", str(INPUT_DIR), *JOB_ARGS]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
