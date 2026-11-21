#!/usr/bin/env python3
"""Write models/FROZEN_MANIFEST.json from the final-model training results (pre-registration §10 step 5; D-086).

The final training job (configs/p4_final_models_v1.yaml) records, for every (model, seed) chunk, the SHA-256 of its
weights file. This script checks that every weights file is present under `models_dir` with exactly that hash, then
writes the manifest {"models": {"models/<...>/<model>__s<seed>.pt": sha256}} that lenser.seal reads from the
`models-frozen-v1` tag. It refuses a results file that is dirty, incomplete or not the final-model config.

Usage: python scripts/p4_freeze_models.py <results.json> models/p4_final_v1 [--write]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from lenser.hashing import file_sha256
from lenser.results_io import read_results

MANIFEST = Path("models/FROZEN_MANIFEST.json")


def manifest_from_results(results_path: Path, models_dir: Path, repo: Path) -> dict:
    doc = read_results(results_path)
    prov, res = doc["provenance"], doc["results"]
    if prov["git_dirty"]:
        raise SystemExit(f"{results_path}: written from a dirty tree")
    if prov["config"].get("name") != "p4_final_v1":
        raise SystemExit(f"{results_path}: not the final-model run (config name {prov['config'].get('name')!r})")
    cfg = yaml.safe_load((repo / "configs/p4_final_models_v1.yaml").read_text())
    expected = {(m, int(s)) for m in cfg["models"] for s in cfg["seeds"]}
    got = {(c["model"], int(c["seed"])) for c in res["chunks"]}
    if got != expected:
        raise SystemExit(f"chunks {sorted(got)} differ from the config's {sorted(expected)}")
    if not models_dir.resolve().is_relative_to((repo / "models").resolve()):
        raise SystemExit("models_dir must lie inside models/")
    out = {}
    for c in res["chunks"]:
        f = c["files"]["model"]
        path = models_dir / f["path"]
        if not path.is_file() or file_sha256(path) != f["sha256"]:
            raise SystemExit(f"{path}: missing or differs from the hash recorded by the training run")
        out[path.resolve().relative_to(repo.resolve()).as_posix()] = f["sha256"]
    return {"models": dict(sorted(out.items())), "training_results": str(results_path),
            "training_commit": prov["git_commit"]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results")
    ap.add_argument("models_dir")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    m = manifest_from_results(Path(args.results), Path(args.models_dir), repo)
    print(f"{len(m['models'])} model files verified")
    if args.write:
        (repo / MANIFEST).write_text(json.dumps(m, indent=2, sort_keys=True) + "\n")
        print(f"wrote {MANIFEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
