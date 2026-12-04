"""Kaggle CPU job: build part of the stage-3 counterfactual triplet bank v2 (scripts/s3_bank.py; D-159, D-160, D-162)
from the pinned checkout.

With --kind foreground it builds the foreground-displacement bank instead (<part>_v2_fg/; D-161 amendment 2).

Output: <out>/s3bank/<part>_v2/ with the shards this session built, SPEC.json and BANK.json (complete = false when
the session built only its share). Several sessions build disjoint shard subsets (`--only k/m`); the GPU job attaches
all of them, copies the shards into one folder and rewrites the manifest (lenser.sim.bank.write_manifest), which
checks that every shard exists. Lenses are re-makeable from (seed, split, index) and the spec, so a missing shard can
be rebuilt anywhere and is identical up to floating-point differences between machines.

No source galaxies are needed (the bank is lens-only).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

CONFIG = "configs/p6_s3_bank_v2.yaml"
WORKERS = 4


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default=None, help="unused (kept for the launcher's interface)")
    ap.add_argument("--part", required=True, choices=["train", "val"])
    ap.add_argument("--only", default=None, help="k/m")
    ap.add_argument("--kind", default="triplet", choices=["triplet", "foreground"])
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    suffix = "_fg" if args.kind == "foreground" else ""
    out = Path(args.out) / "s3bank" / f"{args.part}_v2{suffix}"
    cmd = [sys.executable, str(repo / "scripts/s3_bank.py"), "--config", CONFIG, "--part", args.part,
           "--workers", str(WORKERS), "--out", str(out), "--kind", args.kind]
    if args.only:
        cmd += ["--only", args.only]
    t0 = time.time()
    rc = subprocess.run(cmd, cwd=repo).returncode
    print(f"bank job: part={args.part} only={args.only} rc={rc} in {(time.time() - t0) / 3600:.2f} h", flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main())
