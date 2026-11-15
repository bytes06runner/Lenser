#!/usr/bin/env python3
"""Extract the published baseline numbers P3 compares against (rule 1: no hand-typed numbers).

Usage (network: reads two README files from GitHub at a pinned commit):
  python scripts/p3_published_baselines.py configs/p3_published_baselines.yaml results/p3/published_baselines.json

Sources (both in ML4SCI/DeepLense, read-only, pinned commit in the config):
  - Domain_Adaptation_for_DeepLense_Marcos_Tidball/README.md: lines of the form
    "Supervised training on source inferring on **source**: accuracy = X; AUROC = Y." under a "### <model>" heading.
  - Transformers_Classification_DeepLense_Kartik_Sachdev/README.md: supervised tables
    "| Model I | acc | AUC axion | AUC cdm | AUC no_sub |" under "### __[<name>](...)__" headings.
Each extracted number is stored with the exact source line, so a reader can check it.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import urllib.request
from pathlib import Path

import yaml

from lenser import provenance
from lenser.results_io import write_results

SOURCE_LINE = re.compile(r"inferring on \*\*(source|target)\*\*: accuracy = ([0-9]+(?:\.[0-9]+)?); AUROC = ([0-9]+(?:\.[0-9]+)?)")
HEADING = re.compile(r"^###\s+(.+?)\s*$")
TABLE_ROW = re.compile(r"^\s*\|\s*(Model I{1,3})\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|")


def fetch(repo: str, commit: str, path: str) -> str:
    url = f"https://raw.githubusercontent.com/{repo}/{commit}/{path}"
    req = urllib.request.Request(url, headers={"User-Agent": "lenser-p3-published-baselines"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def clean_heading(h: str) -> str:
    m = re.search(r"\[([^\]]+)\]", h)  # "__[CvT](url)__" -> "CvT"
    return (m.group(1) if m else h).strip("_ ").strip()


def parse_da(text: str) -> list[dict]:
    out, heading = [], None
    for line in text.splitlines():
        h = HEADING.match(line)
        if h:
            heading = clean_heading(h.group(1))
        m = SOURCE_LINE.search(line)
        if m:
            out.append({"model": heading, "tested_on": m.group(1), "accuracy_percent": float(m.group(2)),
                        "auroc": float(m.group(3)), "source_line": line.strip()})
    return out


def parse_transformers(text: str) -> list[dict]:
    out, heading, supervised = [], None, False
    for line in text.splitlines():
        if line.startswith("## ") and "Supervised Learning" in line:
            supervised = "Self-Supervised" not in line
        h = HEADING.match(line)
        if h:
            heading = clean_heading(h.group(1))
        m = TABLE_ROW.match(line)
        if m and supervised:
            out.append({"model": heading, "dataset": m.group(1), "accuracy_percent": float(m.group(2)),
                        "auc_axion": float(m.group(3)), "auc_cdm": float(m.group(4)),
                        "auc_no_sub": float(m.group(5)), "source_line": line.strip()})
    return out


def summarise(rows: list[dict], dataset: str) -> dict:
    accs = sorted(r["accuracy_percent"] for r in rows if r["dataset"] == dataset)
    if not accs:
        return {"n": 0}
    mid = len(accs) // 2
    median = accs[mid] if len(accs) % 2 else (accs[mid - 1] + accs[mid]) / 2
    return {"n": len(accs), "min": accs[0], "median": median, "max": accs[-1]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    repo, commit = cfg["repo"], cfg["commit"]
    da_text = fetch(repo, commit, cfg["da_readme"])
    tr_text = fetch(repo, commit, cfg["transformers_readme"])
    tr = parse_transformers(tr_text)
    results = {
        "repo": repo, "commit": commit,
        "files": {cfg["da_readme"]: hashlib.sha256(da_text.encode()).hexdigest(),
                  cfg["transformers_readme"]: hashlib.sha256(tr_text.encode()).hexdigest()},
        "domain_adaptation": parse_da(da_text),
        "transformers_supervised": tr,
        "transformers_accuracy_summary": {d: summarise(tr, d) for d in ("Model I", "Model II", "Model III")},
    }
    prov = provenance.collect(seed=0, config=cfg, dataset_version=f"{repo}@{commit}", entry_point=__file__)
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"p3_published_baselines: {len(results['domain_adaptation'])} DA lines, {len(tr)} transformer rows; "
          f"Model I accuracy summary {results['transformers_accuracy_summary']['Model I']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
