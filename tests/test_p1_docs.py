"""P1 documents vs evidence (hard rule 5).

For docs/related_work.md and docs/novelty_check.md:
  - every double-quoted phrase, straight or curly (also across line breaks), is evidence and must
    appear verbatim in the source of THE PAPER IT IS ATTRIBUTED TO: the bib keys cited in
    the same table row (tables) or the same paragraph (prose). Source = that paper's arXiv
    abstract/title (results/p1/lit_search_v6.json) or its stored full-text snippets
    (results/p1/fulltext_scan_v2.json, keyed by the same bib key);
  - quotes inside a Markdown blockquote (> ...) must come from the project brief;
  - every quote is under 15 words; every cited bib key exists in paper/refs.bib.
Emphasis must use *italics*, never double quotes.
"""

import json
import re

import pytest

from conftest import REPO_ROOT

DOCS = ["docs/related_work.md", "docs/novelty_check.md"]
LIT = REPO_ROOT / "results/p1/lit_search_v6.json"
SCAN = REPO_ROOT / "results/p1/fulltext_scan_v2.json"
BRIEF = REPO_ROOT / "docs/brief/kickoff.md"
KEY = re.compile(r"`([a-z]+\d{4}[a-z]?)`")
pytestmark = pytest.mark.skipif(not LIT.exists() or not SCAN.exists(), reason="P1 results not committed yet")


def _norm(text: str) -> str:
    text = text.replace("’", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"^\s*>\s?", "", text, flags=re.M)  # blockquote markers
    return " ".join(text.split()).lower()


def _bib() -> dict[str, str]:
    """bib key -> arXiv ID."""
    text = (REPO_ROOT / "paper/refs.bib").read_text()
    out = {}
    for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", text, flags=re.S):
        e = re.search(r"eprint = \{([^}]+)\}", m.group(2))
        out[m.group(1)] = e.group(1) if e else ""
    return out


def _sources() -> dict[str, str]:
    """bib key -> normalized text we may quote from."""
    lit = json.loads(LIT.read_text())["results"]["papers"]
    scan = json.loads(SCAN.read_text())["results"]["papers"]
    out = {}
    for key, eprint in _bib().items():
        parts = []
        if eprint in lit:
            parts += [lit[eprint]["title"], lit[eprint]["abstract"]]
        if key in scan:
            for m in scan[key]["matches"].values():
                parts += m["snippets"]
        out[key] = _norm(" \n ".join(parts))
    return out


def _records(text: str) -> list[str]:
    """Table rows are records; other text is split into paragraphs."""
    text = re.sub(r"`[^`]*`", lambda m: m.group(0) if KEY.fullmatch(m.group(0)) else "", text)
    records, para = [], []
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            if para:
                records.append("\n".join(para)); para = []
            records.append(line)
        elif line.strip() == "":
            if para:
                records.append("\n".join(para)); para = []
        else:
            para.append(line)
    if para:
        records.append("\n".join(para))
    return records


def _quotes(record: str) -> list[str]:
    """Every straight or curly double-quoted phrase, any length."""
    record = record.replace("\u201c", '"').replace("\u201d", '"')
    return [q for q in re.findall(r'"([^"]+?)"', record) if q.strip()]


def _check_text(text: str) -> tuple[list[str], int]:
    """(problems, number of quotes checked) for a Markdown text."""
    sources, brief = _sources(), _norm(BRIEF.read_text())
    problems, n = [], 0
    for rec in _records(text):
        quotes = _quotes(rec)
        if not quotes:
            continue
        is_blockquote = all(l.lstrip().startswith(">") for l in rec.splitlines() if l.strip())
        keys = KEY.findall(rec)
        for q in quotes:
            n += 1
            nq = _norm(q)
            if len(q.split()) >= 15:
                problems.append(f"15+ words: {q!r}")
            if is_blockquote:
                if nq not in brief:
                    problems.append(f"blockquote not in the project brief: {q!r}")
            elif not keys:
                problems.append(f"quote with no bib key in its row/paragraph: {q!r}")
            elif not any(nq in sources.get(k, "") for k in keys):
                problems.append(f"not found in the sources of {keys}: {q!r}")
    return problems, n


@pytest.mark.parametrize("doc", DOCS)
def test_quotes_are_verbatim_attributed_and_short(doc):
    problems, n = _check_text((REPO_ROOT / doc).read_text())
    if doc == "docs/related_work.md":
        assert n > 0, "the evidence document must quote its sources"
    assert problems == []


@pytest.mark.parametrize("doc", DOCS)
def test_cited_keys_exist(doc):
    cited = set(KEY.findall((REPO_ROOT / doc).read_text()))
    assert cited, f"no bib keys cited in {doc}"
    assert cited - set(_bib()) == set()


def test_fulltext_keys_match_bib_entries():
    """A key used in the full-text scan names the same paper as in refs.bib (audit D3)."""
    bib = _bib()
    scan = json.loads(SCAN.read_text())["results"]["papers"]
    wrong = [k for k, p in scan.items() if "arxiv" in p["source"] and bib.get(k) != p["source"]["arxiv"]]
    assert wrong == []


def test_checker_catches_misattribution_and_unattributed_quotes():
    real = "exhibit significant biases when confronted with slight deviations"  # from filipp2024
    ok, _ = _check_text(f'| `filipp2024` | x | "{real}" |')
    wrong, _ = _check_text(f'| `guo2017` | x | "{real}" |')
    orphan, _ = _check_text(f'As someone said, "{real}".')
    split, _ = _check_text('| `filipp2024` | "exhibit significant\nbiases when confronted" |')
    assert ok == [] and split == []
    assert wrong and "guo2017" in wrong[0]
    assert orphan and "no bib key" in orphan[0]
    curly, _ = _check_text("| `filipp2024` | \u201cbiases when confronted with large deviations\u201d |")
    long_quote, _ = _check_text("| `filipp2024` | \"" + " ".join(["word"] * 80) + "\" |")
    assert curly and long_quote  # curly misquote and an 80-word quote are both caught
