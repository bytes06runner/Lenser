"""Kaggle CPU job p4_design_los_v2_full: run scripts/p3_information.py on configs/p4_design_los_v2_full.yaml
from the pinned checkout (D-057).

Local test (tiny): not applicable; run the script directly with a small config and --allow-dirty.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

CONFIG = "configs/p4_design_los_v2_full.yaml"
OUT_NAME = "p4_design_los_v2_full.json"


def restore(src: Path | None, dest: Path) -> int:
    """Copy finished checkpoint blocks of an earlier session (attached as kernel output) into this run's chunk folder.
    The checkpoint stamp (code fingerprint, config, versions) still decides whether they are reused (D-048, D-050)."""
    import shutil

    if src is None or not src.exists():
        return 0
    n = 0
    for chunk_dir in src.rglob(OUT_NAME + ".chunks"):
        dest.mkdir(parents=True, exist_ok=True)
        for f in chunk_dir.glob("*.json"):
            if not (dest / f.name).exists():
                shutil.copy2(f, dest / f.name)
                n += 1
    print(f"restored {n} finished blocks from {src}", flush=True)
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default=None,
                    help="folder holding a previous run's output (Kaggle: /kaggle/input); its finished blocks are reused")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    restore(Path(args.restore_from) if args.restore_from else None, out / (OUT_NAME + ".chunks"))
    cmd = [sys.executable, str(repo / "scripts/p3_information.py"), str(repo / CONFIG), str(out / OUT_NAME)]
    return subprocess.run(cmd, cwd=repo).returncode


if __name__ == "__main__":
    sys.exit(main())
