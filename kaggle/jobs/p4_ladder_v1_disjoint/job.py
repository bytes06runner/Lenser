"""Kaggle CPU job: leakage check of the sealed ladder against the final training/validation data (D-066, D-072).

The sealed images live in Kaggle kernel outputs (and one zipped dataset for the real-galaxy rungs), attached under
/kaggle/input. For every rung of configs/p4_ladder_v1.yaml this job finds the attached copy whose SEAL.json is
byte-identical to the one committed in the pinned checkout, links its files into the checkout's data/sealed/<set>/
(next to the committed SEAL.json), then runs `scripts/p4_ladder.py disjoint`, which verifies every seal against the
files and checks content-hash disjointness against results/p4/final_data_hashes_v1.json.
Output: <out>/results/disjoint_v1.json."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

CONFIG = "configs/p4_ladder_v1.yaml"
TRAIN_HASHES = "results/p4/final_data_hashes_v1.json"


def link_sealed_sets(input_root: Path, sealed_root: Path, set_names: list[str]) -> dict[str, str]:
    """Link the files of each attached sealed set into sealed_root/<set>/, whose committed SEAL.json must already be
    there. Only an attached copy with a byte-identical SEAL.json is used; refuses a set with no such copy."""
    used = {}
    for name in set_names:
        committed = sealed_root / name / "SEAL.json"
        if not committed.is_file():
            raise SystemExit(f"{committed} is not in the checkout (seal not committed)")
        want = committed.read_bytes()
        found = [p.parent for p in sorted(input_root.rglob(f"{name}/SEAL.json")) if p.read_bytes() == want]
        if not found:
            raise SystemExit(f"no attached copy of {name} with the committed SEAL.json")
        src = found[0]
        for f in sorted(src.iterdir()):
            if f.name == "SEAL.json" or not f.is_file():
                continue
            dest = sealed_root / name / f.name
            if dest.exists() or dest.is_symlink():
                dest.unlink()
            dest.symlink_to(f.resolve())
        used[name] = str(src)
    return used


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default="/kaggle/input", help="where the sealed sets are attached")
    ap.add_argument("--train-hashes", nargs="+", default=[TRAIN_HASHES],
                    help="training-side hash files in the checkout (D-079 adds the fix data)")
    ap.add_argument("--out-name", default="disjoint_v1.json")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    from lenser import ladder as L

    cfg = L.load_ladder(repo / CONFIG)
    names = [L.set_name(cfg, r) for r in cfg["rungs"]]
    used = link_sealed_sets(Path(args.restore_from), repo / "data" / "sealed", names)
    for n, s in used.items():
        print(f"{n}: {s}", flush=True)
    (out / "results").mkdir(parents=True, exist_ok=True)
    return subprocess.run([sys.executable, str(repo / "scripts/p4_ladder.py"), "disjoint", CONFIG,
                           "--train-hashes", *args.train_hashes, "--out-root", "data/sealed",
                           "--out", str(out / "results" / args.out_name)], cwd=repo).returncode


if __name__ == "__main__":
    sys.exit(main())
