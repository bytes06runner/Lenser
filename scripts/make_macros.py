#!/usr/bin/env python3
"""Generate paper/generated_macros.tex from committed results files (hard rule 1).

The paper never contains a typed number. It writes \\AccRZeroResnet and this
script defines that command from results/**/*.json, which scripts wrote.

Rules enforced for every results file that defines macros:
  - it passes lenser.results_io validation (schema, provenance keys AND value types,
    config hash matches config);
  - it is tracked by git and has no uncommitted edits (a "committed results file");
  - its provenance commit exists and is an ancestor of HEAD;
  - it was not written from a dirty tree (git_dirty=false, entry-point script committed);
  - macro names are letters only (LaTeX requirement) and unique across files;
  - floats say how to format themselves: {"value": 0.9342, "fmt": ".3f"};
    ints and strings may be given bare.

Usage:
  python scripts/make_macros.py [--results results] [--out paper/generated_macros.tex]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from lenser.results_io import read_results

NAME = re.compile(r"^[A-Za-z]+$")
LATEX_SPECIAL = {
    "\\": r"\textbackslash{}",
    "%": r"\%",
    "&": r"\&",
    "#": r"\#",
    "_": r"\_",
    "$": r"\$",
    "{": r"\{",
    "}": r"\}",
    "^": r"\textasciicircum{}",
    "~": r"\textasciitilde{}",
}


class MacroError(ValueError):
    pass


def format_value(name: str, spec: Any) -> str:
    if isinstance(spec, dict):
        value, fmt = spec.get("value"), spec.get("fmt")
        if fmt is None:
            raise MacroError(f"{name}: dict macro needs 'fmt'")
        if isinstance(value, bool) or not isinstance(value, (int, float, str)):
            raise MacroError(f"{name}: value must be a number or string, got {value!r}")
        try:
            return format(value, fmt)
        except (TypeError, ValueError) as exc:
            raise MacroError(f"{name}: cannot format {value!r} with {fmt!r}: {exc}") from None
    if isinstance(spec, bool):
        raise MacroError(f"{name}: booleans are not allowed as macros")
    if isinstance(spec, float):
        raise MacroError(f"{name}: float needs an explicit format, use {{'value': x, 'fmt': '.3f'}}")
    if isinstance(spec, (int, str)):
        return str(spec)
    raise MacroError(f"{name}: unsupported macro type {type(spec).__name__}")


def latex_escape(text: str) -> str:
    return "".join(LATEX_SPECIAL.get(ch, ch) for ch in text)


def _git(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def check_committed(path: Path, repo_root: Path, commit: str) -> None:
    rel = path.resolve().relative_to(repo_root.resolve()).as_posix()
    if _git(["ls-files", "--error-unmatch", "--", rel], repo_root).returncode != 0:
        raise MacroError(f"{rel}: results file is not committed")
    if _git(["diff", "--quiet", "HEAD", "--", rel], repo_root).returncode != 0:
        raise MacroError(f"{rel}: results file has uncommitted edits")
    if _git(["cat-file", "-e", f"{commit}^{{commit}}"], repo_root).returncode != 0:
        raise MacroError(f"{rel}: provenance commit {commit} does not exist in this repository")
    if _git(["merge-base", "--is-ancestor", commit, "HEAD"], repo_root).returncode != 0:
        raise MacroError(f"{rel}: provenance commit {commit} is not an ancestor of HEAD")


def collect(results_dir: Path, repo_root: Path | None = None) -> list[tuple[str, str, Path, str]]:
    repo_root = Path(repo_root) if repo_root else Path.cwd()
    rows: list[tuple[str, str, Path, str]] = []
    owner: dict[str, Path] = {}
    for path in sorted(results_dir.rglob("*.json")):
        if "checkpoints" in path.parts or any(x.endswith(".json.chunks") for x in path.parent.parts):
            continue
        # A Kaggle resume receipt is job metadata. Never admit macros in a receipt.
        if path.name == "verification.json" and path.relative_to(results_dir).parts[0] == "kaggle":
            receipt = json.loads(path.read_text())
            if (isinstance(receipt, dict) and set(receipt) ==
                    {"kaggle_kernel", "version", "git_commit", "log_sha256", "workers"}
                    and isinstance(receipt["workers"], dict) and receipt["workers"]):
                continue
        doc = read_results(path)
        macros = doc.get("macros", {})
        if not macros:
            continue
        prov = doc["provenance"]
        if prov["git_dirty"]:
            raise MacroError(f"{path}: written from a dirty git tree; re-run after committing")
        check_committed(path, repo_root, prov["git_commit"])
        for name, spec in macros.items():
            if not NAME.match(name):
                raise MacroError(f"{path}: macro name {name!r} must be letters only")
            if name in owner:
                raise MacroError(f"macro {name!r} defined in both {owner[name]} and {path}")
            owner[name] = path
            rows.append((name, latex_escape(format_value(name, spec)), path, prov["git_commit"][:10]))
    return rows


def render(rows: list[tuple[str, str, Path, str]], root: Path) -> str:
    lines = [
        "% AUTO-GENERATED by scripts/make_macros.py. DO NOT EDIT BY HAND.",
        f"% {len(rows)} macros.",
    ]
    for name, value, path, commit in sorted(rows):
        try:
            rel = path.resolve().relative_to(root.resolve())
        except ValueError:
            rel = path
        lines.append(f"\\newcommand{{\\{name}}}{{{value}}}  % {rel} @ {commit}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", default="results")
    ap.add_argument("--out", default="paper/generated_macros.tex")
    ap.add_argument("--repo", default=".", help="git repository the results belong to")
    args = ap.parse_args(argv)
    results_dir = Path(args.results)
    repo = Path(args.repo)
    rows = collect(results_dir, repo) if results_dir.exists() else []
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(rows, repo), encoding="utf-8")
    print(f"make_macros: wrote {len(rows)} macros to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
