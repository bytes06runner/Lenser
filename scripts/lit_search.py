#!/usr/bin/env python3
"""Reproducible literature search on the arXiv API (P1 novelty check).

Reads a YAML config with
  queries:   list of {id, q}   arXiv search_query strings (see arxiv.org/help/api/user-manual)
  known_ids: list of arXiv IDs that must be fetched directly (required papers, general refs)
  max_results: per query
and writes a results file (lenser.results_io, with provenance) containing, per query,
the total hit count arXiv reports and the returned papers, plus metadata (title,
authors, date, categories, abstract) for every paper seen. arXiv metadata, including
abstracts, is released by arXiv under CC0.

Searches are dated: arXiv changes daily, so the file records when it was run.
The script waits 3 s between requests, as the arXiv API terms ask.

Usage:
  python scripts/lit_search.py configs/p1_lit_search_v2.yaml results/p1/lit_search_v2.json
  python scripts/lit_search.py CONFIG OUT --allow-dirty     # trial run, cannot reach docs
"""

from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Callable

import yaml

from lenser import provenance
from lenser.results_io import write_results

API = "https://export.arxiv.org/api/query?"
ATOM = "{http://www.w3.org/2005/Atom}"
OPENSEARCH = "{http://a9.com/-/spec/opensearch/1.1/}"
ARXIV = "{http://arxiv.org/schemas/atom}"
USER_AGENT = "lenser-lit-search/0.1 (research literature search)"
PAUSE_S = 3.0


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8")


def _text(el, tag: str) -> str:
    found = el.find(tag)
    return " ".join(found.text.split()) if found is not None and found.text else ""


def parse_feed(xml: str) -> tuple[int, list[dict]]:
    """Total hit count and paper records from an arXiv Atom feed."""
    root = ET.fromstring(xml)
    total_text = _text(root, f"{OPENSEARCH}totalResults")
    if not total_text:
        raise ValueError("arXiv response has no totalResults (not a search feed?)")
    total = int(total_text)
    papers = []
    for entry in root.findall(f"{ATOM}entry"):
        raw_id = _text(entry, f"{ATOM}id")
        if "api/errors" in raw_id:
            raise ValueError(f"arXiv API error: {_text(entry, f'{ATOM}summary')}")
        arxiv_id = re.sub(r"v\d+$", "", raw_id.rsplit("/abs/", 1)[-1])
        primary = entry.find(f"{ARXIV}primary_category")
        papers.append(
            {
                "arxiv_id": arxiv_id,
                "title": _text(entry, f"{ATOM}title"),
                "authors": [_text(a, f"{ATOM}name") for a in entry.findall(f"{ATOM}author")],
                "published": _text(entry, f"{ATOM}published")[:10],
                "primary_category": primary.get("term") if primary is not None else "",
                "doi": _text(entry, f"{ARXIV}doi"),
                "journal_ref": _text(entry, f"{ARXIV}journal_ref"),
                "abstract": _text(entry, f"{ATOM}summary"),
            }
        )
    return total, papers


def run(config: dict, get: Callable[[str], str] = fetch, pause: float = PAUSE_S) -> dict:
    max_results = int(config.get("max_results", 50))
    papers: dict[str, dict] = {}
    queries = []
    first = True
    for item in config.get("queries", []):
        if not first:
            time.sleep(pause)
        first = False
        url = API + urllib.parse.urlencode(
            {"search_query": item["q"], "start": 0, "max_results": max_results,
             "sortBy": "relevance", "sortOrder": "descending"}
        )
        total, found = parse_feed(get(url))
        for p in found:
            papers.setdefault(p["arxiv_id"], p)
        queries.append({"id": item["id"], "q": item["q"], "total_results": total,
                        "n_returned": len(found), "ids": [p["arxiv_id"] for p in found]})
    known = [str(i) for i in config.get("known_ids", [])]
    missing_known: list[str] = []
    for start in range(0, len(known), 50):
        batch = known[start : start + 50]
        if not first:
            time.sleep(pause)
        first = False
        _, found = parse_feed(get(API + urllib.parse.urlencode({"id_list": ",".join(batch), "max_results": len(batch)})))
        got = {p["arxiv_id"] for p in found}
        missing_known += [i for i in batch if i not in got]
        for p in found:
            papers.setdefault(p["arxiv_id"], p)
    return {
        "queries": queries,
        "known_ids": known,
        "missing_known_ids": missing_known,
        "n_queries": len(queries),
        "n_unique_papers": len(papers),
        "papers": dict(sorted(papers.items())),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    config = yaml.safe_load(Path(args.config).read_text())
    prov = provenance.collect(
        seed=0, config=config, dataset_version=f"arXiv API, queried {time.strftime('%Y-%m-%d', time.gmtime())} UTC",
        entry_point=__file__,
    )
    results = run(config)
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"lit_search: {results['n_queries']} queries, {results['n_unique_papers']} unique papers, "
          f"missing known IDs: {results['missing_known_ids']}")
    for q in results["queries"]:
        print(f"  {q['id']}: total={q['total_results']} returned={q['n_returned']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
