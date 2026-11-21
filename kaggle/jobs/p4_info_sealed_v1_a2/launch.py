"""Kaggle CPU launcher: information limit on the sealed ladder, config p4_info_sealed_v1_a2 (D-087). BUNDLE MODE (D-029).

No science code. Clones lenser.bundle (private dataset srijeetbanerjee/lenser-src; the bundle must carry prereg-v1),
checks out PINNED_COMMIT, installs [sim,halo] with the pinned versions (every session of a resumed run must match the
chunk stamp, D-073), and runs kaggle/jobs/p4_info_sealed/job.py from the checkout. Edit only PINNED_COMMIT.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

CONFIG = "configs/p4_info_sealed_v1_a2.yaml"
PINNED_COMMIT = "a173c27aa7f1704d0bef24e059ed399de34d4a2a"
EXPECTED_PREREG = "a173c27aa7f1704d0bef24e059ed399de34d4a2a"  # the commit prereg-v1 points at (QA L-5)
EXTRAS = "[sim,halo]"
PIP_PINS: list[str] = ["astropy==8.0.3", "scipy==1.16.3", "colossus==1.4.0", "mcfit==0.0.22"]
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
    tag = subprocess.run(["git", "-C", str(CLONE_DIR), "tag", "--list", "prereg-v1"], capture_output=True,
                         text=True).stdout.strip()
    if tag != "prereg-v1":
        sys.exit("the prereg-v1 tag is not in the bundle: sealed-ladder information runs start only after it")
    tagged = subprocess.run(["git", "-C", str(CLONE_DIR), "rev-parse", "refs/tags/prereg-v1^{commit}"],
                            capture_output=True, text=True).stdout.strip()
    if tagged != EXPECTED_PREREG:
        sys.exit(f"prereg-v1 points at {tagged}, expected {EXPECTED_PREREG}")
    if subprocess.run(["git", "-C", str(CLONE_DIR), "merge-base", "--is-ancestor", "prereg-v1", "HEAD"]).returncode != 0:
        sys.exit("PINNED_COMMIT does not descend from prereg-v1")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", f"{CLONE_DIR}{EXTRAS}", *PIP_PINS], check=True)
    cmd = [sys.executable, str(CLONE_DIR / "kaggle/jobs/p4_info_sealed/job.py"), "--repo", str(CLONE_DIR),
           "--out", str(OUT_DIR), "--restore-from", str(INPUT_DIR), "--config", CONFIG]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
