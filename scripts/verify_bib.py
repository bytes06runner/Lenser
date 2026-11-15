#!/usr/bin/env python3
"""Check every reference in paper/refs.bib really exists (hard rule 5).

Each BibTeX entry must carry an arXiv ID (field `eprint`) or a DOI (field `doi`).

  offline (default): checks the fields exist and are well formed.
  --online         : also asks arXiv / Crossref whether the ID resolves and
                     whether the returned title matches the bib title.

NASA ADS needs a personal API token, so ADS bibcodes are not checked here;
every entry must still have an arXiv ID or DOI that is checked.

Usage:
  python scripts/verify_bib.py [paper/refs.bib] [--online]
Exit code 0 = all entries pass, 1 = at least one failure.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable

ARXIV_NEW = re.compile(r"^\d{4}\.\d{4,5}(v\d+)?$")
ARXIV_OLD = re.compile(r"^[a-z\-]+(\.[A-Z]{2})?/\d{7}(v\d+)?$")
DOI = re.compile(r"^10\.\d{4,9}/\S+$")
USER_AGENT = "lenser-verify-bib/0.1 (research bibliography check)"


def parse_bib(text: str) -> list[dict[str, str]]:
    """Minimal BibTeX parser: @type{key, field = {value} or "value", ...}.

    Handles nested braces in values. Comments (@comment) and @string are skipped.
    """
    entries: list[dict[str, str]] = []
    i = 0
    while True:
        at = text.find("@", i)
        if at < 0:
            break
        m = re.match(r"@(\w+)\s*\{", text[at:])
        if not m:
            i = at + 1
            continue
        etype = m.group(1).lower()
        start = at + m.end()
        depth, j = 1, start
        while j < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        body = text[start : j - 1]
        i = j
        if etype in {"comment", "string", "preamble"}:
            continue
        key, _, rest = body.partition(",")
        entry = {"ENTRYTYPE": etype, "ID": key.strip()}
        for fm in re.finditer(r"(\w+)\s*=\s*", rest):
            name = fm.group(1).lower()
            k = fm.end()
            if k < len(rest) and rest[k] == "{":
                d, e = 1, k + 1
                while e < len(rest) and d:
                    d += {"{": 1, "}": -1}.get(rest[e], 0)
                    e += 1
                value = rest[k + 1 : e - 1]
            elif k < len(rest) and rest[k] == '"':
                e = rest.find('"', k + 1)
                value = rest[k + 1 : e]
            else:
                value = re.match(r"[^,\s]*", rest[k:]).group(0)
            entry.setdefault(name, " ".join(value.split()))
        entries.append(entry)
    return entries


def normalize_title(title: str) -> str:
    t = re.sub(r"\\[a-zA-Z]+", " ", title)  # drop LaTeX commands
    t = re.sub(r"[^a-z0-9]+", " ", t.lower())
    return " ".join(t.split())


def offline_problems(entry: dict[str, str]) -> list[str]:
    problems: list[str] = []
    eprint = entry.get("eprint", "").strip()
    doi = entry.get("doi", "").strip()
    if not eprint and not doi:
        problems.append("no eprint (arXiv ID) and no doi")
    if eprint and not (ARXIV_NEW.match(eprint) or ARXIV_OLD.match(eprint)):
        problems.append(f"malformed arXiv ID {eprint!r}")
    if doi and not DOI.match(doi):
        problems.append(f"malformed DOI {doi!r}")
    if not entry.get("title"):
        problems.append("no title")
    return problems


def _fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def arxiv_title(arxiv_id: str, fetch: Callable[[str], str] = _fetch) -> str | None:
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": arxiv_id})
    xml = fetch(url)
    # The Atom feed's first <title> is the feed title; the entry title is inside <entry>.
    m = re.search(r"<entry>.*?<title>(.*?)</title>", xml, flags=re.S)
    if not m or "<id>http://arxiv.org/api/errors" in xml:
        return None
    return " ".join(m.group(1).split())


def doi_title(doi: str, fetch: Callable[[str], str] = _fetch) -> str | None:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    try:
        data = json.loads(fetch(url))
    except Exception:
        return None
    titles = data.get("message", {}).get("title") or []
    return titles[0] if titles else None


def titles_match(bib_title: str, remote_title: str) -> bool:
    a, b = normalize_title(bib_title), normalize_title(remote_title)
    return bool(a) and (a == b or a in b or b in a)


def online_problems(entry: dict[str, str], fetch: Callable[[str], str] = _fetch) -> list[str]:
    problems: list[str] = []
    title = entry.get("title", "")
    if entry.get("eprint"):
        remote = arxiv_title(entry["eprint"], fetch)
        if remote is None:
            problems.append(f"arXiv:{entry['eprint']} did not resolve")
        elif not titles_match(title, remote):
            problems.append(f"arXiv title mismatch: bib={title!r} arXiv={remote!r}")
    if entry.get("doi"):
        remote = doi_title(entry["doi"], fetch)
        if remote is None:
            problems.append(f"doi:{entry['doi']} did not resolve on Crossref")
        elif not titles_match(title, remote):
            problems.append(f"DOI title mismatch: bib={title!r} crossref={remote!r}")
    return problems


def verify(path: Path, online: bool, fetch: Callable[[str], str] = _fetch) -> dict[str, list[str]]:
    entries = parse_bib(path.read_text(encoding="utf-8")) if path.exists() else []
    report: dict[str, list[str]] = {}
    seen: set[str] = set()
    for e in entries:
        problems = offline_problems(e)
        if e["ID"] in seen:
            problems.append("duplicate key")
        seen.add(e["ID"])
        if online and not problems:
            problems += online_problems(e, fetch)
        report[e["ID"]] = problems
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bib", nargs="?", default="paper/refs.bib")
    ap.add_argument("--online", action="store_true")
    args = ap.parse_args(argv)
    report = verify(Path(args.bib), args.online)
    failed = {k: v for k, v in report.items() if v}
    mode = "online" if args.online else "offline"
    print(f"verify_bib ({mode}): {len(report)} entries, {len(failed)} failing")
    for key, problems in failed.items():
        for p in problems:
            print(f"  FAIL {key}: {p}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
