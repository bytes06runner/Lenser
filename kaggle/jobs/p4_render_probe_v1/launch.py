"""Kaggle launcher for the render-reproduction probe (D-080), BUNDLE MODE (D-029). CPU session. Pushed to Kaggle.

No science code. It clones lenser.bundle from the private dataset srijeetbanerjee/lenser-src, checks out
PINNED_COMMIT, installs the package with EXTRAS and NO version pins (the point is to test the environment the
final-training job would get), and runs scripts/p4_render_probe.py from the checkout. Edit only PINNED_COMMIT.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

PINNED_COMMIT = "0000000000000000000000000000000000000000"
EXTRAS = "[sim]"
CLONE_DIR = Path("/tmp/Lenser")
OUT = Path("/kaggle/working/render_probe_kaggle_cpu_v1.json")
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
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", f"{CLONE_DIR}{EXTRAS}"], check=True)
    print(f"running scripts/p4_render_probe.py at {head}", flush=True)
    cmd = [sys.executable, str(CLONE_DIR / "scripts/p4_render_probe.py"), "configs/p4_render_probe_v1.yaml",
           str(OUT), "--repo", str(CLONE_DIR)]
    return subprocess.run(cmd, cwd=CLONE_DIR).returncode


if __name__ == "__main__":
    sys.exit(main())
