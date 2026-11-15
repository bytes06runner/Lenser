"""Kaggle job p4_design_severities: run scripts/p3_information.py on the P4 design-severities config from the pinned checkout.

Local test (tiny): not applicable; run the script directly with a small config and --allow-dirty.
"""

import argparse
import subprocess
import sys
from pathlib import Path

CONFIG = "configs/p4_design_severities_v2.yaml"
OUT_NAME = "p4_design_severities_v2.json"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default=None)   # accepted for launcher compatibility; nothing to restore
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(repo / "scripts/p3_information.py"), str(repo / CONFIG), str(out / OUT_NAME)]
    return subprocess.run(cmd, cwd=repo).returncode


if __name__ == "__main__":
    sys.exit(main())
