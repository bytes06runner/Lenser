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
    ap.add_argument("--only", default=None,
                    help="comma-separated chunk ids to train in this session ('' = assemble only; D-081)")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    sys.path.insert(0, str(repo / "src"))
    from lenser.baselines import run_job

    status = 0
    for cfg in configs:
        name = Path(cfg).stem
        only = None if args.only is None else [c for c in args.only.split(",") if c]
        out = Path(args.out) / name
        path = run_job(cfg, repo, out, entry_point=job_file.resolve(),
                       restore_from=Path(args.restore_from) if args.restore_from else None,
                       allow_dirty=args.allow_dirty, device=args.device, only=only)
        if path is None:
            # a split session (D-081) succeeds when all of ITS chunks are done; otherwise the time budget ran out
            done = {p.stem for p in (out / "checkpoints").glob("*.json")}
            if only is None or not only or not set(only) <= done:
                status = 3   # time budget ran out, or an assembly session (--only "") could not complete the results
    return status
