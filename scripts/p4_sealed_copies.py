#!/usr/bin/env python3
"""Second, independent copy of every sealed set, verified against the committed seals (re-audit 2026-11-21 M3; D-084).

For each rung of the ladder it looks for the set's folder (`<set name>/`) under the given source folders (downloaded
Kaggle kernel outputs or datasets) and under data/sealed itself, and checks every file listed in the COMMITTED
data/sealed/<set>/SEAL.json: present, same SHA-256. A source's own SEAL.json must equal the committed one. With
--install, verified files are copied into data/sealed/<set>/ (the images are gitignored; SEAL.json is never touched).
Nothing is regenerated: pyHalo images do not re-render bit for bit on another machine, so a copy is the only backup.

Usage: python scripts/p4_sealed_copies.py configs/p4_ladder_v1.yaml results/p4/sealed_copies_v1.json \
           --sources data/cache/sealed_copies --install
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import yaml

from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import write_results


def find_copies(set_name: str, sources: list[Path]) -> list[Path]:
    out = []
    for src in sources:
        out += sorted(p.parent for p in src.rglob(f"{set_name}/SEAL.json"))
    return out


def verify_copy(folder: Path, committed: dict) -> dict:
    """Every file of the committed seal is in `folder` with the same SHA-256; the folder's SEAL.json is the same."""
    own = json.loads((folder / "SEAL.json").read_text()) if (folder / "SEAL.json").exists() else None
    bad = [name for name, sha in committed["files"].items()
           if not (folder / name).is_file() or file_sha256(folder / name) != sha]
    return {"folder": str(folder), "n_files": len(committed["files"]), "n_bad": len(bad), "bad_examples": bad[:5],
            "seal_equal": own == committed, "ok": not bad and own == committed}


def run(ladder: dict, repo: Path, sources: list[Path], install: bool) -> dict:
    from lenser import ladder as L

    rungs = {}
    for r in ladder["rungs"]:
        name = L.set_name(ladder, r)
        target = repo / "data" / "sealed" / name
        committed = json.loads((target / "SEAL.json").read_text())
        checks = []
        for folder in find_copies(name, sources):
            checks.append(verify_copy(folder, committed))
            if install and checks[-1]["ok"] and folder.resolve() != target.resolve():
                for f in committed["files"]:
                    dst = target / f
                    if not dst.exists():
                        shutil.copy2(folder / f, dst)
        local = verify_copy(target, committed) if all((target / f).exists() for f in committed["files"]) else None
        n_ok = sum(c["ok"] for c in checks) + int(bool(local and local["ok"] and
                                                       all(Path(c["folder"]).resolve() != target.resolve() for c in checks)))
        rungs[r] = {"set": name, "copies_checked": checks, "local": local,
                    "local_complete_and_verified": bool(local and local["ok"]), "n_verified_copies_found": n_ok}
    return {"rungs": rungs, "all_local_verified": all(v["local_complete_and_verified"] for v in rungs.values())}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ladder")
    ap.add_argument("out")
    ap.add_argument("--sources", nargs="*", default=[])
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    ladder = yaml.safe_load((repo / args.ladder).read_text())
    cfg = {"ladder": args.ladder, "sources": args.sources, "install": bool(args.install)}
    prov = provenance.collect(seed=0, config=cfg, dataset_version="committed SEAL.json files", entry_point=Path(__file__),
                              repo_root=repo)
    res = run(ladder, repo, [Path(s) for s in args.sources], args.install)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    for r, v in res["rungs"].items():
        print(f"{r}: local verified={v['local_complete_and_verified']} copies={[c['ok'] for c in v['copies_checked']]}")
    print("ALL LOCAL VERIFIED" if res["all_local_verified"] else "NOT ALL LOCAL")
    return 0 if res["all_local_verified"] else 1


if __name__ == "__main__":
    sys.exit(main())
