"""P1 documents vs evidence (hard rule 5): every quote in docs/related_work.md and
docs/novelty_check.md must appear verbatim in a committed source text, every cited
bib key must exist in paper/refs.bib, and every quote must be under 15 words."""

import json
import re

import pytest

from conftest import REPO_ROOT

DOCS = ["docs/related_work.md", "docs/novelty_check.md"]
LIT = REPO_ROOT / "results/p1/lit_search.json"
SCAN = REPO_ROOT / "results/p1/fulltext_scan.json"
pytestmark = pytest.mark.skipif(not LIT.exists() or not SCAN.exists(), reason="P1 results not committed yet")


def _norm(text: str) -> str:
    text = text.replace("’", "'").replace("“", '"').replace("”", '"')
    return " ".join(text.split()).lower()


def _corpus() -> str:
    lit = json.loads(LIT.read_text())["results"]["papers"]
    scan = json.loads(SCAN.read_text())["results"]["papers"]
    parts = [p["abstract"] for p in lit.values()] + [p["title"] for p in lit.values()]
    for paper in scan.values():
        for m in paper["matches"].values():
            parts += m["snippets"]
    return _norm(" \n ".join(parts))


def _quotes(text: str) -> list[str]:
    # straight double quotes, at least 4 words; skip code spans
    text = re.sub(r"`[^`]*`", "", text)
    return [q for q in re.findall(r'"([^"\n]{10,})"', text) if len(q.split()) >= 4]


def _bib_keys() -> set[str]:
    return set(re.findall(r"@\w+\{([^,]+),", (REPO_ROOT / "paper/refs.bib").read_text()))


@pytest.mark.parametrize("doc", DOCS)
def test_quotes_are_verbatim_and_short(doc):
    path = REPO_ROOT / doc
    if not path.exists():
        pytest.skip(f"{doc} not written yet")
    corpus = _corpus()
    quotes = _quotes(path.read_text())
    if doc == "docs/related_work.md":  # the evidence document must actually quote its sources
        assert quotes, f"no quotes found in {doc}"
    missing = [q for q in quotes if _norm(q) not in corpus]
    too_long = [q for q in quotes if len(q.split()) >= 15]
    assert missing == [], f"quotes not found in committed sources: {missing}"
    assert too_long == [], f"quotes of 15+ words: {too_long}"


@pytest.mark.parametrize("doc", DOCS)
def test_cited_keys_exist(doc):
    path = REPO_ROOT / doc
    if not path.exists():
        pytest.skip(f"{doc} not written yet")
    cited = set(re.findall(r"`([a-z]+\d{4}[a-z]?)`", path.read_text()))
    assert cited, f"no bib keys cited in {doc}"
    assert cited - _bib_keys() == set()
