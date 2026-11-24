"""Kaggle CPU job: generate and seal named rungs of the stage-2 sealed ladder (configs/p6_ladder_v2.yaml, D-138) from the
pinned checkout (D-063, D-071). Same logic as kaggle/jobs/p4_ladder_v1_gen_b/job.py, with the rung list as an argument
so one rung (or one rung's remaining blocks) fits in a single 12-hour session. Finished blocks found under
--restore-from (a zipped Kaggle dataset, D-069) are reused when their stamp matches; everything else is rendered
here. Outputs: <out>/sealed/<set>/ and <out>/results/<set>.json."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

CONFIG = "configs/p6_ladder_v2.yaml"
WORKERS = 4


def restore(src: Path | None, sealed: Path) -> int:
    """Copy finished block files (never SEAL.json, never results) from attached inputs."""
    if src is None or not src.exists():
        return 0
    n = 0
    for f in list(src.rglob("images_*.npy")) + list(src.rglob("block_*.json")):
        dest = sealed / f.parent.name / f.name
        if f.parent.name.startswith("p6_ladder_v2__") and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            n += 1
    print(f"restored {n} block files", flush=True)
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default=None)
    ap.add_argument("--rungs", required=True, help="comma-separated rung names")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    sealed, results = out / "sealed", out / "results"
    restore(Path(args.restore_from) if args.restore_from else None, sealed)
    script = [sys.executable, str(repo / "scripts/p4_ladder.py")]
    for r in [x for x in args.rungs.split(",") if x]:
        if (sealed / f"p6_ladder_v2__{r}" / "SEAL.json").exists():
            continue
        rf = results / f"p6_ladder_v2__{r}.json"
        if not rf.exists():
            rc = subprocess.run(script + ["generate", CONFIG, "--rung", r, "--workers", str(WORKERS),
                                          "--out-root", str(sealed), "--results-dir", str(results)], cwd=repo).returncode
            if rc:
                return rc
        rc = subprocess.run(script + ["seal", CONFIG, "--rung", r, "--out-root", str(sealed),
                                      "--results-dir", str(results)], cwd=repo).returncode
        if rc:
            return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
