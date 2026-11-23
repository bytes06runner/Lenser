#!/usr/bin/env python3
"""Write models/FIXES_MANIFEST.json from the training results of fixes 3 and 4 (amendment A5; D-124).

As scripts/p4_freeze_models.py does for the 15 final models: every chunk's weights file must be present under
`models/` with exactly the SHA-256 its training run recorded, every registered seed must be there, and the results
files must be clean and come from the registered job configs. After this file is committed, the tag
`fixes-frozen-v1` goes on a LATER commit (lenser.seal.require_fix_models checks the order), and only then may
scripts/p6_predict_fixes.py show these models a sealed set.

Usage: python scripts/p6_freeze_fixes.py --fix3 <results.json> <models dir> --fix4 <results.json> <models dir> [--write]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from lenser.hashing import file_sha256
from lenser.results_io import read_results

MANIFEST = Path("models/FIXES_MANIFEST.json")
JOBS = {"fix3": "configs/p6_fix3_aug_v1.yaml", "fix4": "configs/p6_fix4_dann_v1.yaml"}


def expected_chunks(fix: str, cfg: dict) -> set[tuple[str, int]]:
    if fix == "fix3":
        return {(m, int(s)) for m in cfg["models"] for s in cfg["seeds"]}
    return {(cfg["model"], int(s)) for s in cfg["seeds"]}


def entries(fix: str, results_path: Path, models_dir: Path, repo: Path) -> tuple[dict, dict]:
    doc = read_results(results_path)
    prov, res = doc["provenance"], doc["results"]
    if prov["git_dirty"]:
        raise SystemExit(f"{results_path}: written from a dirty tree")
    cfg = yaml.safe_load((repo / JOBS[fix]).read_text())
    if prov["config"].get("name") != cfg["name"] or prov["config"] != cfg:
        raise SystemExit(f"{results_path}: not the registered {fix} job ({JOBS[fix]})")
    got = {(c["model"], int(c["seed"])) for c in res["chunks"]}
    if got != expected_chunks(fix, cfg):
        raise SystemExit(f"{fix}: chunks {sorted(got)} differ from the config's {sorted(expected_chunks(fix, cfg))}")
    if not models_dir.resolve().is_relative_to((repo / "models").resolve()):
        raise SystemExit("models_dir must lie inside models/")
    out = {}
    for c in res["chunks"]:
        f = c["files"]["model"]
        path = models_dir / f["path"]
        if not path.is_file() or file_sha256(path) != f["sha256"]:
            raise SystemExit(f"{path}: missing or differs from the hash recorded by the training run")
        out[path.resolve().relative_to(repo.resolve()).as_posix()] = f["sha256"]
    return out, {"results": str(results_path), "commit": prov["git_commit"], "config": JOBS[fix]}


def manifest(paths: dict[str, tuple[Path, Path]], repo: Path) -> dict:
    models, training = {}, {}
    for fix, (res, mdir) in sorted(paths.items()):
        m, t = entries(fix, res, mdir, repo)
        if set(m) & set(models):
            raise SystemExit(f"{fix}: model paths collide with another fix")
        models.update(m)
        training[fix] = t
    return {"models": dict(sorted(models.items())), "training": training}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fix3", nargs=2, metavar=("RESULTS", "MODELS_DIR"), required=True)
    ap.add_argument("--fix4", nargs=2, metavar=("RESULTS", "MODELS_DIR"), required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    if (repo / MANIFEST).exists():
        raise SystemExit(f"{MANIFEST} exists: the fix models are frozen once")
    m = manifest({"fix3": (Path(args.fix3[0]), Path(args.fix3[1])), "fix4": (Path(args.fix4[0]), Path(args.fix4[1]))},
                 repo)
    print(f"{len(m['models'])} fix model files verified")
    if args.write:
        (repo / MANIFEST).write_text(json.dumps(m, indent=2, sort_keys=True) + "\n")
        print(f"wrote {MANIFEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
