"""Kaggle launcher for lenser job p4_ladder_v1_gen_f5x, BUNDLE MODE (decisions D-029, D-071). This file is pushed to Kaggle.

No science code. It only:
  1. finds lenser.bundle in an attached private Kaggle dataset (srijeetbanerjee/lenser-src);
  2. clones it into /tmp/Lenser, checks out PINNED_COMMIT exactly and verifies it;
  3. installs the package from that checkout (extras: "[sim,halo]");
  4. runs kaggle/jobs/p4_ladder_v1_rungs/job.py FROM THE CHECKOUT with JOB_ARGS, so the code that runs is the code at PINNED_COMMIT.
Edit only PINNED_COMMIT (and PIP_PINS, D-073).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

JOB_SCRIPT = "kaggle/jobs/p4_ladder_v1_rungs/job.py"
JOB_ARGS = ["--rungs", "F5_pyhalo_0.1"]
PINNED_COMMIT = "79828440e05825be2c231e008ab31f6f45b2b2a3"
EXTRAS = "[sim,halo]"
# The restored blocks were rendered with astropy 8.0.2; astropy 8.0.3 appeared on PyPI before this job, and the block
# stamp (package versions included) must match exactly, so the version is pinned here (D-073).
PIP_PINS = ["astropy==8.0.2"]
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
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", f"{CLONE_DIR}{EXTRAS}", *PIP_PINS], check=True)
    print(f"running {JOB_SCRIPT} {JOB_ARGS} at {head}", flush=True)
    cmd = [sys.executable, str(CLONE_DIR / JOB_SCRIPT), "--repo", str(CLONE_DIR), "--out", str(OUT_DIR),
           "--restore-from", str(INPUT_DIR), *JOB_ARGS]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
