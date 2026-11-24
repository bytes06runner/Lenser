"""Kaggle CPU job: render and store stage-2 training sets (scripts/p6_stage2_data.py --store, D-137, D-138) from the
pinned checkout. Outputs: <out>/stage2/<set>.npz and <out>/stage2/<record>.json (the hash record, committed in the repo
before the prereg-v2 tag; the npz files are attached to the GPU jobs, which check them against that record)."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

CONFIG = "configs/p6_stage2_v1.yaml"
WORKERS = 4


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default=None)
    ap.add_argument("--sets", required=True, help="comma-separated set names")
    ap.add_argument("--record", required=True, help="name of the hash record, e.g. stage2_data_k2_v1.json")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out) / "stage2"
    out.mkdir(parents=True, exist_ok=True)
    sets = [s for s in args.sets.split(",") if s]
    rec = repo / "results/p6" / args.record
    rc = subprocess.run([sys.executable, str(repo / "scripts/p6_stage2_data.py"), CONFIG, str(rec), "--sets", *sets,
                         "--store", "--workers", str(WORKERS)], cwd=repo).returncode
    if rc:
        return rc
    shutil.copy2(rec, out / args.record)
    for s in sets:
        shutil.move(str(repo / "data/cache/p6_stage2" / f"{s}.npz"), out / f"{s}.npz")
    print(f"stored {len(sets)} sets in {out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
