"""Kaggle launcher for a lenser job (hard rule 9). This is the file pushed to Kaggle.

It contains NO science code. It only:
  1. clones bytes06runner/Lenser into /tmp/Lenser (outside /kaggle/working, so the
     clone is never saved as kernel output) using a read-only GITHUB_TOKEN Kaggle
     Secret sent as an HTTP header (never written into a URL or .git/config);
  2. checks out PINNED_COMMIT exactly and verifies it;
  3. installs the package from that checkout;
  4. runs kaggle/jobs/<JOB_DIR>/job.py FROM THE CHECKOUT, so the job code is
     always the code at the pinned commit, whatever was edited later.

Edit only JOB_DIR and PINNED_COMMIT. See kaggle/jobs/README.md.
"""

from __future__ import annotations

import base64
import re
import subprocess
import sys
from pathlib import Path

JOB_DIR = "kaggle/jobs/_template"
PINNED_COMMIT = "REPLACE_WITH_FULL_40_CHARACTER_COMMIT_SHA"
REPO_URL = "https://github.com/bytes06runner/Lenser.git"
CLONE_DIR = Path("/tmp/Lenser")
OUT_DIR = Path("/kaggle/working")
INPUT_DIR = Path("/kaggle/input")


def main() -> int:
    if not re.fullmatch(r"[0-9a-f]{40}", PINNED_COMMIT):
        sys.exit("PINNED_COMMIT must be a full 40-character commit hash")
    from kaggle_secrets import UserSecretsClient  # exists only on Kaggle

    token = UserSecretsClient().get_secret("GITHUB_TOKEN")
    basic = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    auth = f"http.https://github.com/.extraheader=AUTHORIZATION: basic {basic}"
    if not CLONE_DIR.exists():
        subprocess.run(["git", "-c", auth, "clone", "-q", REPO_URL, str(CLONE_DIR)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["git", "-C", str(CLONE_DIR), "checkout", "-q", PINNED_COMMIT], check=True)
    head = subprocess.run(["git", "-C", str(CLONE_DIR), "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()
    if head != PINNED_COMMIT:
        sys.exit(f"checked out {head}, expected {PINNED_COMMIT}")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", str(CLONE_DIR)], check=True)

    job = CLONE_DIR / JOB_DIR / "job.py"
    cmd = [sys.executable, str(job), "--repo", str(CLONE_DIR), "--out", str(OUT_DIR)]
    if INPUT_DIR.exists():
        cmd += ["--restore-from", str(INPUT_DIR)]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
