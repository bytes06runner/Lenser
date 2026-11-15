#!/usr/bin/env python3
"""Full-text keyword scan of candidate papers (P1 novelty check).

For each source in the config (an arXiv ID or a direct PDF URL) this script
  1. downloads the PDF into data/cache/p1_pdfs/ (gitignored; re-used if present),
  2. records its SHA-256 and page count,
  3. extracts the text with pypdf and counts case-insensitive matches of every
     keyword pattern in the config,
  4. stores up to `max_snippets` short context snippets per pattern (so a reader can
     check what each match is about without re-downloading).

A zero count is evidence that a paper does not discuss a topic in words we searched
for; it is not proof (text extraction can miss figures, tables and equations).

Usage:
  python scripts/fulltext_scan.py configs/p1_fulltext_scan.yaml results/p1/fulltext_scan.json
Requires the optional dependency: uv pip install -e ".[lit]"
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import io
import logging
import re
import sys
import time
import urllib.request
from pathlib import Path

import yaml

from lenser import provenance
from lenser.results_io import write_results

USER_AGENT = "lenser-fulltext-scan/0.1 (research literature check)"
CACHE = Path("data/cache/p1_pdfs")
PAUSE_S = 3.0


def pdf_url(source: dict) -> str:
    if "arxiv" in source:
        return f"https://export.arxiv.org/pdf/{source['arxiv']}"
    return source["url"]


def fetch_bytes(url: str, tries: int = 3) -> bytes:
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = resp.read()
            if not data.startswith(b"%PDF"):
                raise ValueError(f"{url} did not return a PDF")
            return data
        except (OSError, ValueError, http.client.HTTPException):
            if attempt == tries:
                raise
            time.sleep(PAUSE_S * attempt)
    raise AssertionError("unreachable")


def extract_text(data: bytes) -> tuple[str, int]:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    pages = [(page.extract_text() or "") for page in reader.pages]
    text = " ".join(" ".join(pages).split())  # collapse whitespace and line breaks
    text = re.sub(r"(\w)- (\w)", r"\1\2", text)  # re-join words hyphenated across lines
    return text, len(reader.pages)


def scan(text: str, patterns: dict[str, str], max_snippets: int, width: int = 70) -> dict:
    out = {}
    for name, pat in patterns.items():
        matches = list(re.finditer(pat, text, flags=re.I))
        snippets = []
        for m in matches[:max_snippets]:
            a, b = max(0, m.start() - width), min(len(text), m.end() + width)
            snippets.append(text[a:b])
        out[name] = {"count": len(matches), "snippets": snippets}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    logging.getLogger("pypdf").setLevel(logging.ERROR)  # font-encoding warnings are noise here
    config = yaml.safe_load(Path(args.config).read_text())
    patterns: dict[str, str] = config["patterns"]
    max_snippets = int(config.get("max_snippets", 3))
    CACHE.mkdir(parents=True, exist_ok=True)

    papers = {}
    for src in config["sources"]:
        key = src["key"]
        cached = CACHE / f"{key}.pdf"
        if not cached.exists():
            time.sleep(PAUSE_S)
            cached.write_bytes(fetch_bytes(pdf_url(src)))
        data = cached.read_bytes()
        text, n_pages = extract_text(data)
        papers[key] = {
            "source": src,
            "url": pdf_url(src),
            "pdf_sha256": hashlib.sha256(data).hexdigest(),
            "n_pages": n_pages,
            "n_chars": len(text),
            "matches": scan(text, patterns, max_snippets),
        }
        hits = {k: v["count"] for k, v in papers[key]["matches"].items() if v["count"]}
        print(f"{key}: {n_pages} pages, hits={hits}")

    prov = provenance.collect(
        seed=0, config=config,
        dataset_version="PDFs listed in config; per-file SHA-256 recorded in results",
        entry_point=__file__, packages=provenance.DEFAULT_PACKAGES + ("pypdf",),
    )
    write_results(args.out, results={"patterns": patterns, "papers": papers}, provenance=prov,
                  allow_dirty=args.allow_dirty)
    print(f"fulltext_scan: {len(papers)} papers -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
