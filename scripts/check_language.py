#!/usr/bin/env python3
"""Scan paper text for forbidden and gated wording (hard rules 6 and 12).

FORBIDDEN phrases always fail.
GATED phrases ("state of the art", "outperforms", "first to", ...) are allowed
only on a line that also carries a claim marker, e.g.

    Our ensemble outperforms the baseline on R1. % claim:C012

and C012 must appear in docs/claims.md with audit status PASS. That forces
every strong claim to point at statistical evidence that an audit checked.

Scanned: paper/**/*.tex, paper/**/*.md and README.md.
Usage: python scripts/check_language.py [paths...]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# Word separators are [-\s]+ so a phrase split across two lines is still caught.
FORBIDDEN = [
    r"\bsolves\b",
    r"\bproves?\s+dark\s+matter\s+is\b",
    r"\breal[-\s]+data[-\s]+validated\b",
    r"\bperfectly\b",
    r"\bdefinitively\b",
    r"\bdemocrati[sz]e[sd]?\b",
]
GATED = [
    r"\bstate[-\s]+of[-\s]+the[-\s]+art\b",
    r"\bout-?perform(s|ed|ing)?\b",
    r"\bfirst\s+to\b",
    r"\bfor\s+the\s+first\s+time\b",
    r"\bthe\s+first\b",
    r"\bSOTA\b",
]
MARKER = re.compile(r"claim:(C\d{3,})")
DEFAULT_TARGETS = ["paper", "README.md"]


def passed_claims(claims_md: Path) -> set[str]:
    """Claim IDs whose row in docs/claims.md has audit status PASS."""
    ok: set[str] = set()
    if not claims_md.exists():
        return ok
    for line in claims_md.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and re.fullmatch(r"C\d{3,}", cells[0]) and cells[-1].upper() == "PASS":
            ok.add(cells[0])
    return ok


def scan_text(text: str, source: str, ok_claims: set[str]) -> list[str]:
    """Search the whole text (so phrases split over lines are found).

    The claim marker must be on the line where the gated phrase ends.
    """
    problems: list[str] = []
    lines = text.splitlines()
    # LaTeX tricks that would hide a phrase: ties (state~of~the~art) and soft hyphens
    # (out\-performs). Newlines are untouched, so line numbers stay correct.
    text = text.replace("~", " ").replace("\\ ", " ").replace("\\-", "").replace("{}", "")

    def line_no(pos: int) -> int:
        return text.count("\n", 0, pos) + 1

    for pat in FORBIDDEN:
        for m in re.finditer(pat, text, flags=re.I):
            problems.append(f"{source}:{line_no(m.start())}: forbidden phrase /{pat}/")
    for pat in GATED:
        for m in re.finditer(pat, text, flags=re.I):
            n = line_no(m.end())
            ids = MARKER.findall(lines[n - 1]) if n - 1 < len(lines) else []
            if not ids:
                problems.append(f"{source}:{n}: gated phrase /{pat}/ without a claim:Cxxx marker")
            elif not all(i in ok_claims for i in ids):
                problems.append(f"{source}:{n}: gated phrase /{pat}/ cites claim(s) {ids} not PASS in docs/claims.md")
    return sorted(problems, key=lambda s: int(s.split(":")[1]))


def iter_files(targets: list[str]) -> list[Path]:
    files: list[Path] = []
    for t in targets:
        p = Path(t)
        if p.is_dir():
            files += sorted(q for q in p.rglob("*") if q.suffix in {".tex", ".md"} and q.is_file())
        elif p.is_file():
            files.append(p)
    return files


def main(argv: list[str] | None = None) -> int:
    targets = (argv if argv is not None else sys.argv[1:]) or DEFAULT_TARGETS
    ok = passed_claims(Path("docs/claims.md"))
    problems: list[str] = []
    files = iter_files(targets)
    for f in files:
        problems += scan_text(f.read_text(encoding="utf-8"), str(f), ok)
    print(f"check_language: {len(files)} files, {len(problems)} problems")
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
