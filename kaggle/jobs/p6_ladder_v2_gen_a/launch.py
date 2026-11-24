"""Kaggle CPU launcher for p6_ladder_v2_gen_a, BUNDLE MODE (D-029; stage 2, D-138). Pushed to Kaggle.

No science code: clones lenser.bundle (private dataset srijeetbanerjee/lenser-src), checks out PINNED_COMMIT, checks
that it descends from prereg-v1, installs [sim,halo] with the package pins of the stage-1 CPU jobs, and runs
kaggle/jobs/p6_ladder_v2_rungs/job.py from the checkout. Edit only PINNED_COMMIT.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

JOB = "kaggle/jobs/p6_ladder_v2_rungs/job.py"
PINNED_COMMIT = "0000000000000000000000000000000000000000"
EXPECTED_PREREG = "a173c27aa7f1704d0bef24e059ed399de34d4a2a"
PIP_PINS: list[str] = ["astropy==8.0.3", "scipy==1.16.3", "colossus==1.4.0", "mcfit==0.0.22"]
EXTRAS = "[sim,halo]"
CLONE_DIR = Path("/tmp/Lenser")
OUT_DIR = Path("/kaggle/working")
INPUT_DIR = Path("/kaggle/input")
JOB_ARGS: list[str] = ["--rungs", "R0,F1_psf_0.2,F1_psf_0.45,F1_psf_0.6,F2_noise_x2,F2_noise_x4,F2_noise_x8,F3_lens_small,F3_lens_medium,F3_lens_large,F7_euclid_vis,F7_hst_f160w,N1_lumpy_source,N2_psf_0.3_noise_x3,C1_resample_euclid,C2_euclid_contrast,F4_cosmos_twin,F4_cosmos,R4a"]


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
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", f"{CLONE_DIR}{EXTRAS}", *PIP_PINS], check=True)
    print(f"running {JOB} at {head}", flush=True)
    cmd = [sys.executable, str(CLONE_DIR / JOB), "--repo", str(CLONE_DIR), "--out", str(OUT_DIR),
           "--restore-from", str(INPUT_DIR), *JOB_ARGS]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
