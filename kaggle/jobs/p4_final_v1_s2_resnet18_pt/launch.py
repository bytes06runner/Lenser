"""Kaggle launcher for the P4 final-model training, session s2_resnet18_pt (D-081), BUNDLE MODE (D-029). Pushed to Kaggle.

No science code. It clones lenser.bundle (private dataset srijeetbanerjee/lenser-src), checks out PINNED_COMMIT,
installs the package with EXTRAS and the exact versions in PIP_PINS (set from the render probe, D-080, so that the
re-rendered training images reproduce the recorded hashes), and runs kaggle/jobs/p4_final_v1/job.py from the
checkout with --only ONLY. Every session of this run MUST pin the same commit and packages: chunks are restored
only when their stamp matches. Run ONLY after the prereg-v1 tag exists (pre-registration §10 step 5).
Edit only PINNED_COMMIT and PIP_PINS.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ONLY = "resnet18_pt__s0,resnet18_pt__s1,resnet18_pt__s2,resnet18_pt__s3,resnet18_pt__s4"
PINNED_COMMIT = "a173c27aa7f1704d0bef24e059ed399de34d4a2a"
EXPECTED_PREREG = "a173c27aa7f1704d0bef24e059ed399de34d4a2a"  # the commit prereg-v1 points at (QA L-5)
PIP_PINS: list[str] = ["astropy==8.0.3", "scipy==1.16.3"]  # the versions the Kaggle render probe matched with (D-080)
EXTRAS = "[sim]"
CLONE_DIR = Path("/tmp/Lenser")
OUT_DIR = Path("/kaggle/working")
INPUT_DIR = Path("/kaggle/input")


def main() -> int:
    if not re.fullmatch(r"[0-9a-f]{40}", PINNED_COMMIT) or set(PINNED_COMMIT) == {"0"}:
        sys.exit("PINNED_COMMIT must be a real 40-character commit hash")
    bundles = sorted(INPUT_DIR.rglob("lenser.bundle"))
    if len(bundles) != 1:
        sys.exit(f"expected exactly one lenser.bundle under {INPUT_DIR}, found {[str(b) for b in bundles]}")
    if not CLONE_DIR.exists():
        subprocess.run(["git", "clone", "-q", str(bundles[0]), str(CLONE_DIR)], check=True)
    subprocess.run(["git", "-C", str(CLONE_DIR), "checkout", "-q", PINNED_COMMIT], check=True)
    head = subprocess.run(["git", "-C", str(CLONE_DIR), "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()
    if head != PINNED_COMMIT:
        sys.exit(f"checked out {head}, expected {PINNED_COMMIT}")
    tag = subprocess.run(["git", "-C", str(CLONE_DIR), "tag", "--list", "prereg-v1"], capture_output=True, text=True).stdout.strip()
    if tag != "prereg-v1":
        sys.exit("the prereg-v1 tag is not in the bundle: final models are trained only after the pre-registration tag")
    tagged = subprocess.run(["git", "-C", str(CLONE_DIR), "rev-parse", "refs/tags/prereg-v1^{commit}"],
                            capture_output=True, text=True).stdout.strip()
    if tagged != EXPECTED_PREREG:
        sys.exit(f"prereg-v1 points at {tagged}, expected {EXPECTED_PREREG}")
    if subprocess.run(["git", "-C", str(CLONE_DIR), "merge-base", "--is-ancestor", "prereg-v1", "HEAD"]).returncode != 0:
        sys.exit("PINNED_COMMIT does not descend from prereg-v1")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", f"{CLONE_DIR}{EXTRAS}", *PIP_PINS], check=True)
    print(f"running kaggle/jobs/p4_final_v1/job.py --only {ONLY!r} at {head}", flush=True)
    cmd = [sys.executable, str(CLONE_DIR / "kaggle/jobs/p4_final_v1/job.py"), "--repo", str(CLONE_DIR),
           "--out", str(OUT_DIR), "--restore-from", str(INPUT_DIR), "--only", ONLY]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
