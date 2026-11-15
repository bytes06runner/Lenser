#!/usr/bin/env python3
"""Keyword scan of a read-only checkout of ML4SCI/DeepLense (P1 novelty check).

The upstream repo is never modified. Make the checkout yourself, outside this repo:
  git clone --filter=blob:none --sparse https://github.com/ML4SCI/DeepLense.git <dir>
  cd <dir> && git checkout <commit from config>
  git sparse-checkout set --no-cone '/*/README.md' '/*/*.py' '/*/**/*.py' '/*/**/*.md' '/*/*.ipynb' '/*/**/*.ipynb'

Then:
  python scripts/upstream_scan.py configs/p1_upstream_scan.yaml <dir> results/p1/upstream_scan.json

For each top-level project folder and each pattern, it counts matches in .py and .md
files, and in Jupyter notebooks' cell sources and text outputs (embedded images are
skipped), and lists the files that matched. It refuses to run if the checkout is not at
the commit named in the config.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import yaml

from lenser import provenance
from lenser.results_io import write_results

SUFFIXES = {".py", ".md", ".ipynb"}


def notebook_text(raw: str) -> str:
    try:
        nb = json.loads(raw)
    except json.JSONDecodeError:
        return ""
    parts: list[str] = []
    for cell in nb.get("cells", []):
        src = cell.get("source", "")
        parts.append("".join(src) if isinstance(src, list) else str(src))
        for out in cell.get("outputs", []) or []:
            text = out.get("text") or (out.get("data", {}) or {}).get("text/plain", "")
            parts.append("".join(text) if isinstance(text, list) else str(text))
    return "\n".join(parts)


def file_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")
    return notebook_text(raw) if path.suffix == ".ipynb" else raw


def scan_checkout(root: Path, patterns: dict[str, str]) -> dict:
    folders: dict[str, dict] = defaultdict(lambda: {"n_files": 0, "counts": defaultdict(int), "files": defaultdict(list)})
    for path in sorted(root.rglob("*")):
        if ".git" in path.parts or not path.is_file() or path.suffix not in SUFFIXES:
            continue
        rel = path.relative_to(root)
        if len(rel.parts) < 2:
            continue  # top-level files (root README) are not a project
        folder = folders[rel.parts[0]]
        folder["n_files"] += 1
        text = file_text(path)
        for name, pat in patterns.items():
            n = len(re.findall(pat, text, flags=re.I))
            if n:
                folder["counts"][name] += n
                folder["files"][name].append(rel.as_posix())
    return {
        k: {"n_files": v["n_files"], "counts": dict(v["counts"]), "files": dict(v["files"])}
        for k, v in sorted(folders.items())
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("checkout")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    config = yaml.safe_load(Path(args.config).read_text())
    root = Path(args.checkout)
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    if head != config["upstream_commit"]:
        sys.exit(f"checkout is at {head}, config expects {config['upstream_commit']}")
    folders = scan_checkout(root, config["patterns"])
    totals = {name: sum(f["counts"].get(name, 0) for f in folders.values()) for name in config["patterns"]}
    results = {
        "upstream_repo": config["upstream_repo"],
        "upstream_commit": head,
        "n_folders": len(folders),
        "n_files": sum(f["n_files"] for f in folders.values()),
        "totals": totals,
        "folders": folders,
    }
    prov = provenance.collect(
        seed=0, config=config, dataset_version=f"{config['upstream_repo']}@{head}", entry_point=__file__
    )
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"upstream_scan: {results['n_folders']} folders, {results['n_files']} files, totals={totals}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
