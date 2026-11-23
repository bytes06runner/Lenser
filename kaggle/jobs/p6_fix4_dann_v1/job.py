"""P6 fix 4 training job (DANN, configs/p6_fix4_dann_v1.yaml, lenser.dann, D-120). Runs from the pinned checkout.

The target file (dann_target.npz) is searched under --target-root (default /kaggle/input). Output layout as the other
training jobs: <out>/<config name>/results.json, checkpoints/, logits/, models/.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

CONFIG = "configs/p6_fix4_dann_v1.yaml"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default=None)
    ap.add_argument("--target-root", default="/kaggle/input")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--allow-dirty", action="store_true", help="local debugging only")
    ap.add_argument("--only", default=None, help="comma-separated chunk ids to train in this session")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    sys.path.insert(0, str(repo / "src"))
    from lenser.dann import run_dann_job

    only = None if args.only is None else [c for c in args.only.split(",") if c]
    out = Path(args.out) / Path(CONFIG).stem
    path = run_dann_job(CONFIG, repo, out, entry_point=Path(__file__).resolve(), target_roots=[args.target_root],
                        restore_from=Path(args.restore_from) if args.restore_from else None,
                        allow_dirty=args.allow_dirty, device=args.device, only=only)
    return 0 if path is not None else 3


if __name__ == "__main__":
    sys.exit(main())
