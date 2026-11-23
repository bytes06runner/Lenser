"""Kaggle launcher for P6 fix 4 (DANN), one session, BUNDLE MODE (D-029, D-120). Pushed to Kaggle.

No science code. It clones lenser.bundle (private dataset srijeetbanerjee/lenser-src), checks out PINNED_COMMIT,
checks that it descends from prereg-v1, installs the package with EXTRAS and the exact versions in PIP_PINS (the
versions the Kaggle render probe matched the recorded hashes with, D-080), and runs JOB from the checkout.
Edit only PINNED_COMMIT and PIP_PINS.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

JOB = "kaggle/jobs/p6_fix4_dann_v1/job.py"
PINNED_COMMIT = "8e7a8db4ed10aceaf66bd5e1d0afb9e360ff0b17"
EXPECTED_PREREG = "a173c27aa7f1704d0bef24e059ed399de34d4a2a"  # the commit prereg-v1 points at
PIP_PINS: list[str] = ["astropy==8.0.3", "scipy==1.16.3"]
EXTRAS = "[sim]"
CLONE_DIR = Path("/tmp/Lenser")
OUT_DIR = Path("/kaggle/working")
INPUT_DIR = Path("/kaggle/input")
JOB_ARGS: list[str] = ["--target-root", str(INPUT_DIR)]   # dann_target.npz (dataset lenser-p6-dann-target)


def git(*args: str, check: bool = True) -> str:
    return subprocess.run(["git", "-C", str(CLONE_DIR), *args], capture_output=True, text=True, check=check).stdout.strip()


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
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", f"{CLONE_DIR}{EXTRAS}", *PIP_PINS], check=True)
    print(f"running {JOB} at {head}", flush=True)
    cmd = [sys.executable, str(CLONE_DIR / JOB), "--repo", str(CLONE_DIR), "--out", str(OUT_DIR),
           "--restore-from", str(INPUT_DIR), *JOB_ARGS]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
