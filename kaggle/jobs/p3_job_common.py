"""Shared body of the P3 job.py files: run each config in CONFIGS into <out>/<config name>/.

Not pushed to Kaggle; it runs from the pinned checkout (see kaggle/jobs/README.md, bundle mode).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(configs: list[str], job_file: Path, argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(job_file.resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default=None)
    ap.add_argument("--device", default="auto")
    ap.add_argument("--allow-dirty", action="store_true", help="local debugging only")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    sys.path.insert(0, str(repo / "src"))
    from lenser.baselines import run_job

    status = 0
    for cfg in configs:
        name = Path(cfg).stem
        path = run_job(cfg, repo, Path(args.out) / name, entry_point=job_file.resolve(),
                       restore_from=Path(args.restore_from) if args.restore_from else None,
                       allow_dirty=args.allow_dirty, device=args.device)
        if path is None:
            status = 3  # time budget reached; resume needed
    return status
