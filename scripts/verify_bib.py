#!/usr/bin/env python3
"""Check every reference in paper/refs.bib really exists (hard rule 5).

Each BibTeX entry must carry an arXiv ID (field `eprint`) or a DOI (field `doi`).

  offline (default): checks the fields exist and are well formed.
  --online         : also asks arXiv / Crossref whether the ID resolves, whether
                     the returned title matches the bib title (normalized, >=95%
                     similar) and whether the first author's surname matches.

NASA ADS needs a personal API token, so ADS bibcodes are not checked here;
every entry must still have an arXiv ID or DOI that is checked.

Usage:
  python scripts/verify_bib.py [paper/refs.bib] [--online]
Exit code 0 = all entries pass, 1 = at least one failure.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import time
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


def _fetch(url: str, tries: int = 3) -> str:
    """GET with retries (arXiv and Crossref occasionally time out)."""
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except OSError:
            if attempt == tries:
                raise
            time.sleep(5 * attempt)
    raise AssertionError("unreachable")


def _arxiv_title_from_xml(xml: str) -> str | None:
    # The Atom feed's first <title> is the feed title; the entry title is inside <entry>.
    m = re.search(r"<entry>.*?<title>(.*?)</title>", xml, flags=re.S)
    if not m or "<id>http://arxiv.org/api/errors" in xml:
        return None
    return " ".join(m.group(1).split())


def arxiv_title(arxiv_id: str, fetch: Callable[[str], str] = _fetch) -> str | None:
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": arxiv_id})
    return _arxiv_title_from_xml(fetch(url))


def doi_title(doi: str, fetch: Callable[[str], str] = _fetch) -> str | None:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    try:
        data = json.loads(fetch(url))
    except Exception:
        return None
    titles = data.get("message", {}).get("title") or []
    return titles[0] if titles else None


def titles_match(bib_title: str, remote_title: str, min_ratio: float = 0.95) -> bool:
    """Normalized titles must be equal or nearly equal (tolerates small punctuation/version edits)."""
    a, b = normalize_title(bib_title), normalize_title(remote_title)
    if not a or not b:
        return False
    if a == b or difflib.SequenceMatcher(None, a, b).ratio() >= min_ratio:
        return True
    # Journals sometimes drop a lead-in before a colon ("One never walks alone: The effect ...").
    # Accept only when the remainder after the colon matches exactly.
    def after_colon(t: str) -> str:
        return normalize_title(t.split(":", 1)[1]) if ":" in t else ""
    bib_rest, remote_rest = after_colon(bib_title), after_colon(remote_title)
    return (bool(bib_rest) and bib_rest == b) or (bool(remote_rest) and remote_rest == a)


def surnames_match(bib_surname: str, remote_surname: str) -> bool:
    """Equal, or one is the last whole word(s) of the other (compound surnames such as
    'Diaz Rivero' vs 'Rivero'); 'smith' never matches 'goldsmith'."""
    a, b = bib_surname.strip(), remote_surname.strip()
    return a == b or a.endswith(" " + b) or b.endswith(" " + a)


def first_author_surname(bib_author: str) -> str | None:
    """'Alexander, Stephon and others' -> 'alexander'; 'Stephon Alexander and ...' -> 'alexander'."""
    first = bib_author.split(" and ")[0].strip()
    if not first:
        return None
    surname = first.split(",")[0] if "," in first else first.split()[-1]
    return normalize_title(surname) or None


def arxiv_first_author(xml: str) -> str | None:
    m = re.search(r"<entry>.*?<author>\s*<name>(.*?)</name>", xml, flags=re.S)
    return normalize_title(m.group(1).split()[-1]) if m else None


def doi_first_author(data: dict) -> str | None:
    authors = data.get("message", {}).get("author") or []
    family = authors[0].get("family") if authors else None
    return normalize_title(family) if family else None


def online_problems(entry: dict[str, str], fetch: Callable[[str], str] = _fetch) -> list[str]:
    problems: list[str] = []
    title = entry.get("title", "")
    surname = first_author_surname(entry.get("author", ""))
    if entry.get("eprint"):
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": entry["eprint"]})
        xml = fetch(url)
        remote = _arxiv_title_from_xml(xml)
        if remote is None:
            problems.append(f"arXiv:{entry['eprint']} did not resolve")
        else:
            if not titles_match(title, remote):
                problems.append(f"arXiv title mismatch: bib={title!r} arXiv={remote!r}")
            remote_author = arxiv_first_author(xml)
            if surname and remote_author and not surnames_match(surname, remote_author):
                problems.append(f"arXiv first author mismatch: bib={surname!r} arXiv={remote_author!r}")
    if entry.get("doi"):
        try:
            data = json.loads(fetch("https://api.crossref.org/works/" + urllib.parse.quote(entry["doi"])))
        except Exception:
            data = {}
        titles = data.get("message", {}).get("title") or []
        if not titles:
            problems.append(f"doi:{entry['doi']} did not resolve on Crossref")
        else:
            if not titles_match(title, titles[0]):
                problems.append(f"DOI title mismatch: bib={title!r} crossref={titles[0]!r}")
            remote_author = doi_first_author(data)
            if surname and remote_author and not surnames_match(surname, remote_author):
                problems.append(f"DOI first author mismatch: bib={surname!r} crossref={remote_author!r}")
    return problems


def verify(path: Path, online: bool, fetch: Callable[[str], str] = _fetch, pause: float = 3.0) -> dict[str, list[str]]:
    """pause: seconds between online entries (arXiv asks clients to wait 3 s between calls)."""
    entries = parse_bib(path.read_text(encoding="utf-8")) if path.exists() else []
    report: dict[str, list[str]] = {}
    seen: set[str] = set()
    first_online = True
    for e in entries:
        problems = offline_problems(e)
        if e["ID"] in seen:
            problems.append("duplicate key")
        seen.add(e["ID"])
        if online and not problems:
            if not first_online:
                time.sleep(pause)
            first_online = False
            try:
                problems += online_problems(e, fetch)
            except OSError as exc:  # network failure after retries: report, do not crash
                problems.append(f"network error, could not check: {exc}")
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
