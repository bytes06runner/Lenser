#!/usr/bin/env python3
"""Write models/FROZEN_MANIFEST_v2.json, the stage-2 model freeze (docs/preregistration_v2.md §6; D-146).

As scripts/p6_freeze_fixes.py does for fixes 3 and 4. Every registered stage-2 training run (M5, the five K1
families, K2) must be:
- clean (its results file not marked dirty);
- from its registered job config;
- complete (every registered model and seed);
- trained from a commit that descends from the `prereg-v2` tag (trained after the plan was locked).
Every weights file must be under `models/<run name>/` with exactly the SHA-256 its run recorded.

The stage-1 fix-3 models are listed again, as H-M5c's comparator. They are taken from models/FIXES_MANIFEST.json as
committed at the `fixes-frozen-v1` tag (lenser.seal.require_fix_models re-hashes them).

After this file is committed, the tag `models-frozen-v2` goes on a LATER commit (lenser.seal.require_stage2 checks
the order). Only then may any stage-2 script open a v2 sealed set.

Usage: python scripts/p6_freeze_v2.py --run <results.json> <models dir> [--run ...] [--write]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from lenser.hashing import file_sha256
from lenser.results_io import read_results

MANIFEST = Path("models/FROZEN_MANIFEST_v2.json")
JOBS = {"p6_m5_v1": "configs/p6_m5_v1.yaml", "p6_k1_F1_v1": "configs/p6_k1_F1_v1.yaml",
        "p6_k1_F2_v1": "configs/p6_k1_F2_v1.yaml", "p6_k1_F3_v1": "configs/p6_k1_F3_v1.yaml",
        "p6_k1_F4_v1": "configs/p6_k1_F4_v1.yaml", "p6_k1_R4a_v1": "configs/p6_k1_R4a_v1.yaml",
        "p6_k2_v1": "configs/p6_k2_v1.yaml"}
FIX3_FRAGMENT = "/p6_fix3/"


def entries(results_path: Path, models_dir: Path, repo: Path, descends=None, cut: dict | None = None) -> tuple[str, dict, dict]:
    from lenser.seal import PREREG_V2_TAG, _commit_of, _ref, is_ancestor

    doc = read_results(results_path)
    prov, res = doc["provenance"], doc["results"]
    if prov["git_dirty"]:
        raise SystemExit(f"{results_path}: written from a dirty tree")
    name = prov["config"].get("name")
    if name not in JOBS:
        raise SystemExit(f"{results_path}: {name!r} is not a registered stage-2 run")
    cfg = yaml.safe_load((repo / JOBS[name]).read_text())
    if prov["config"] != cfg:
        raise SystemExit(f"{results_path}: not the registered {name} job ({JOBS[name]})")
    if descends is None:
        p2 = _commit_of(_ref(PREREG_V2_TAG), repo)
        descends = lambda c: is_ancestor(p2, c, repo)                                   # noqa: E731
    if not descends(prov["git_commit"]):
        raise SystemExit(f"{results_path}: trained from {prov['git_commit'][:7]}, which does not descend from prereg-v2")
    seeds = cut["k2_seeds_if_cut"] if cut and name == "p6_k2_v1" else cfg["seeds"]
    want = {(m, int(s)) for m in cfg["models"] for s in seeds}
    got = {(c["model"], int(c["seed"])) for c in res["chunks"]}
    if got != want:
        raise SystemExit(f"{name}: chunks {sorted(got)} differ from the config's {sorted(want)}")
    mdir = models_dir.resolve()
    if not mdir.is_relative_to((repo / "models").resolve()) or f"/{name}/" not in mdir.as_posix() + "/":
        raise SystemExit(f"models_dir must lie inside models/ in a folder named {name}")
    out = {}
    for c in res["chunks"]:
        f = c["files"]["model"]
        path = models_dir / f["path"]
        if not path.is_file() or file_sha256(path) != f["sha256"]:
            raise SystemExit(f"{path}: missing or differs from the hash recorded by the training run")
        out[path.resolve().relative_to(repo.resolve()).as_posix()] = f["sha256"]
    return name, out, {"results": str(results_path), "commit": prov["git_commit"], "config": JOBS[name]}


def manifest(runs: list[tuple[Path, Path]], repo: Path, fix_models: dict[str, str], descends=None,
             cut: dict | None = None) -> dict:
    """`cut`: the registered GPU cut rule (configs/p6_stage2_v1.yaml gpu_cut_rule), applied only when the quota
    forced it: K1 keeps only its listed families, K2 only its listed seeds. M5 always keeps every seed."""
    models, training = {}, {}
    for res, mdir in runs:
        name, m, t = entries(res, mdir, repo, descends, cut)
        if name in training:
            raise SystemExit(f"{name} given twice")
        models.update(m)
        training[name] = t
    required = set(JOBS)
    if cut:
        required -= {f"p6_k1_{f}_v1" for f in ("F1", "F2", "F3", "F4", "R4a") if f not in cut["k1_keep"]}
    if set(training) != required:
        raise SystemExit(f"stage-2 runs {sorted(training)} differ from the required {sorted(required)}")
    fix3 = {k: v for k, v in fix_models.items() if FIX3_FRAGMENT in k}
    if len(fix3) != 5:
        raise SystemExit(f"expected 5 fix-3 models in the fix manifest, found {len(fix3)}")
    if set(fix3) & set(models):
        raise SystemExit("fix-3 model paths collide with a stage-2 run")
    models.update(fix3)
    training["fix3_comparator"] = {"from": "models/FIXES_MANIFEST.json at fixes-frozen-v1", "role": "H-M5c comparator"}
    return {"models": dict(sorted(models.items())), "training": training, "gpu_cut_rule_applied": bool(cut)}


def main(argv: list[str] | None = None) -> int:
    from lenser.seal import PREREG_V2_TAG, require_fix_models, tag_exists

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", nargs=2, action="append", metavar=("RESULTS", "MODELS_DIR"), required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--cut", action="store_true", help="apply the registered GPU cut rule (only if the quota forced it)")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    if (repo / MANIFEST).exists():
        raise SystemExit(f"{MANIFEST} exists: the stage-2 models are frozen once")
    if not tag_exists(PREREG_V2_TAG, repo):
        raise SystemExit("the prereg-v2 tag does not exist")
    cut = yaml.safe_load((repo / "configs/p6_stage2_v1.yaml").read_text())["gpu_cut_rule"] if args.cut else None
    m = manifest([(Path(r), Path(d)) for r, d in args.run], repo, require_fix_models(repo), cut=cut)
    print(f"{len(m['models'])} stage-2 model files verified")
    if args.write:
        (repo / MANIFEST).write_text(json.dumps(m, indent=2, sort_keys=True) + "\n")
        print(f"wrote {MANIFEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
