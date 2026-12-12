"""Kaggle GPU launcher for p6_s3_m7_pilot15k, BUNDLE MODE (D-029; stage-3 M7, D-162). Checkpoint continuation.

No science code: clones lenser.bundle (private dataset srijeetbanerjee/lenser-src), checks out PINNED_COMMIT, checks
that it descends from prereg-v1 and prereg-v2, installs [sim,halo] with the package pins of the stage-3 bank jobs (torch
and torchvision are the image's, recorded in every results file), and runs kaggle/jobs/p6_s3_m7/job.py from the
checkout with JOB_ARGS. This pin provides the CUDA restore repair and authenticates the original checkpoint.

This session trains the bank-size pilot, first 15000 training lenses. Inputs: the five bank kernels' outputs and the lenser-s3-inputs dataset
(foreground banks and galaxy packs); for students also the teacher run output.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

JOB = "kaggle/jobs/p6_s3_m7/job.py"
PINNED_COMMIT = "450c950643a51d7e1b7a81d0b120ef217d97e31e"
EXPECTED_PREREG = "a173c27aa7f1704d0bef24e059ed399de34d4a2a"
PIP_PINS: list[str] = ["astropy==8.0.3", "scipy==1.16.3", "colossus==1.4.0", "mcfit==0.0.22"]
EXTRAS = "[sim,halo]"
CLONE_DIR = Path("/tmp/Lenser")
OUT_DIR = Path("/kaggle/working")
INPUT_DIR = Path("/kaggle/input")
JOB_ARGS: list[str] = ["--stage", "student", "--n-lenses", "15000", "--max-hours", "6", "--require-resume"]


def git(*a: str, check: bool = True) -> str:
    return subprocess.run(["git", "-C", str(CLONE_DIR), *a], capture_output=True, text=True, check=check).stdout.strip()


def main() -> int:
    if not re.fullmatch(r"[0-9a-f]{40}", PINNED_COMMIT) or set(PINNED_COMMIT) == {"0"}:
        sys.exit("PINNED_COMMIT must be a real 40-character commit hash")
    bundles = sorted(INPUT_DIR.rglob("lenser.bundle"))
    if len(bundles) != 1:
        sys.exit(f"expected exactly one lenser.bundle under {INPUT_DIR}, found {[str(b) for b in bundles]}")
    if not CLONE_DIR.exists():
        subprocess.run(["git", "clone", "-q", str(bundles[0]), str(CLONE_DIR)], check=True)
    git("checkout", "-q", PINNED_COMMIT)
    head = git("rev-parse", "HEAD")
    if head != PINNED_COMMIT:
        sys.exit(f"checked out {head}, expected {PINNED_COMMIT}")
    if git("rev-parse", "refs/tags/prereg-v1^{commit}", check=False) != EXPECTED_PREREG:
        sys.exit("the prereg-v1 tag is missing from the bundle or points elsewhere")
    if subprocess.run(["git", "-C", str(CLONE_DIR), "merge-base", "--is-ancestor", "prereg-v1", "HEAD"]).returncode != 0:
        sys.exit("PINNED_COMMIT does not descend from prereg-v1")
    if not git("rev-parse", "refs/tags/prereg-v2^{commit}", check=False):
        sys.exit("the prereg-v2 tag is not in the bundle")
    if subprocess.run(["git", "-C", str(CLONE_DIR), "merge-base", "--is-ancestor", "prereg-v2", "HEAD"]).returncode != 0:
        sys.exit("PINNED_COMMIT does not descend from prereg-v2")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", f"{CLONE_DIR}{EXTRAS}", *PIP_PINS], check=True)
    print(f"running {JOB} at {head}", flush=True)
    cmd = [sys.executable, str(CLONE_DIR / JOB), "--repo", str(CLONE_DIR), "--out", str(OUT_DIR),
           "--restore-from", str(INPUT_DIR), *JOB_ARGS]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
