"""Tests for the P1 literature scripts (no network: arXiv responses are faked)."""

import json

import pytest

from conftest import REPO_ROOT, load_module

ls = load_module("scripts/lit_search.py", "lit_search")
fs = load_module("scripts/fulltext_scan.py", "fulltext_scan")
us = load_module("scripts/upstream_scan.py", "upstream_scan")
rp = load_module("scripts/p1_report.py", "p1_report")


def _feed(entries, total=None):
    body = "".join(
        f"""<entry><id>http://arxiv.org/abs/{i}v2</id><published>2020-01-0{n + 1}T00:00:00Z</published>
        <title>Title {i}</title><summary>Abstract  of {i}</summary>
        <author><name>Ada Lovelace</name></author><author><name>B Two</name></author>
        <arxiv:primary_category term="astro-ph.CO"/><arxiv:doi>10.1/x{n}</arxiv:doi></entry>"""
        for n, i in enumerate(entries)
    )
    return (
        '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" '
        f'xmlns:arxiv="http://arxiv.org/schemas/atom"><title>q</title>'
        f"<opensearch:totalResults>{total if total is not None else len(entries)}</opensearch:totalResults>{body}</feed>"
    )


# ---------------- lit_search ----------------

def test_parse_feed_strips_version_and_reads_fields():
    total, papers = ls.parse_feed(_feed(["2001.00001", "astro-ph/0101001"], total=7))
    assert total == 7
    assert [p["arxiv_id"] for p in papers] == ["2001.00001", "astro-ph/0101001"]
    p = papers[0]
    assert p["title"] == "Title 2001.00001"
    assert p["abstract"] == "Abstract of 2001.00001"
    assert p["authors"] == ["Ada Lovelace", "B Two"]
    assert p["primary_category"] == "astro-ph.CO" and p["doi"] == "10.1/x0"


def test_run_dedupes_and_reports_missing_known_ids():
    def fake_get(url):
        if "id_list" in url:
            return _feed(["2001.00002"])  # 9999.99999 does not come back
        return _feed(["2001.00001", "2001.00002"], total=40)

    config = {"queries": [{"id": "a", "q": "x"}, {"id": "b", "q": "y"}], "known_ids": ["2001.00002", "9999.99999"]}
    out = ls.run(config, get=fake_get, pause=0)
    assert out["n_queries"] == 2
    assert out["n_unique_papers"] == 2
    assert out["queries"][0]["total_results"] == 40
    assert out["missing_known_ids"] == ["9999.99999"]


def test_parse_feed_raises_on_api_error_and_non_feed():
    err = ('<feed xmlns="http://www.w3.org/2005/Atom" xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/">'
           "<opensearch:totalResults>1</opensearch:totalResults><entry><id>http://arxiv.org/api/errors#bad</id>"
           "<summary>malformed query</summary></entry></feed>")
    with pytest.raises(ValueError, match="malformed query"):
        ls.parse_feed(err)
    with pytest.raises(ValueError, match="totalResults"):
        ls.parse_feed('<feed xmlns="http://www.w3.org/2005/Atom"></feed>')


# ---------------- fulltext_scan ----------------

def test_scan_counts_and_snippets():
    text = "We report the expected calibration error (ECE). ECE is low. No abstention."
    res = fs.scan(text, {"ece": r"expected calibration error|\bECE\b", "abst": r"abstention", "none": r"zzz"}, max_snippets=2)
    assert res["ece"]["count"] == 3 and len(res["ece"]["snippets"]) == 2
    assert res["abst"]["count"] == 1
    assert res["none"] == {"count": 0, "snippets": []}


def test_scan_handles_line_break_hyphens_both_ways():
    text = "is calibra- tion fine on out-of- distribution data and risk- coverage curves"
    res = fs.scan(text, {"cal": r"\bcalibrat\w*", "ood": r"out-of-distribution", "rc": r"risk-coverage"}, 1)
    assert res["cal"]["count"] == 1 and res["ood"]["count"] == 1 and res["rc"]["count"] == 1


def test_pdf_url():
    assert fs.pdf_url({"arxiv": "2001.00001"}) == "https://export.arxiv.org/pdf/2001.00001"
    assert fs.pdf_url({"url": "https://x.org/a.pdf"}) == "https://x.org/a.pdf"


def test_fetch_rejects_non_pdf(monkeypatch):
    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b"<html>not a pdf</html>"

    monkeypatch.setattr(fs.urllib.request, "urlopen", lambda *a, **k: Resp())
    monkeypatch.setattr(fs, "PAUSE_S", 0)
    with pytest.raises(ValueError, match="did not return a PDF"):
        fs.fetch_bytes("https://x.org/a.pdf", tries=2)


# ---------------- upstream_scan ----------------

def test_notebook_text_reads_sources_and_text_outputs_not_images():
    nb = {"cells": [
        {"cell_type": "code", "source": ["print('ECE')\n"], "outputs": [
            {"output_type": "stream", "text": ["ECE = 0.1\n"]},
            {"output_type": "display_data", "data": {"image/png": "RUNFIGNBU0U=", "text/plain": "<Figure>"}},
        ]},
        {"cell_type": "markdown", "source": "temperature scaling"},
    ]}
    text = us.notebook_text(json.dumps(nb))
    assert "print('ECE')" in text and "ECE = 0.1" in text and "temperature scaling" in text
    assert "RUNFIGNBU0U=" not in text
    assert us.notebook_text("not json") == ""


def test_scan_checkout_counts_per_folder(tmp_path):
    (tmp_path / "ProjA").mkdir()
    (tmp_path / "ProjA" / "train.py").write_text("# deep ensemble\nloss = nll_loss(x)\n")
    (tmp_path / "ProjB" / "sub").mkdir(parents=True)
    (tmp_path / "ProjB" / "sub" / "README.md").write_text("Out-of-distribution test")
    (tmp_path / "ProjB" / "data.csv").write_text("ECE")  # not a scanned suffix
    (tmp_path / "README.md").write_text("ECE at root is not a project")
    res = us.scan_checkout(tmp_path, {"ens": r"deep[ _-]ensemble", "ood": r"out[ _-]of[ _-]distribution", "ece": r"\bECE\b"})
    assert res["ProjA"]["counts"] == {"ens": 1}
    assert res["ProjB"] == {"n_files": 1, "counts": {"ood": 1}, "files": {"ood": ["ProjB/sub/README.md"]}}


# ---------------- p1_report ----------------

def _doc(results):
    return {"provenance": {"git_commit": "a" * 40, "dataset_version": "test"}, "results": results}


def _fixtures():
    lit = _doc({
        "n_queries": 1, "n_unique_papers": 2, "known_ids": ["2001.00002"], "missing_known_ids": [],
        "queries": [{"id": "q1", "q": "x", "total_results": 5, "n_returned": 2, "ids": ["2001.00001", "2001.00002"]}],
        "papers": {
            "2001.00001": {"title": "A | pipe", "authors": ["Ada Lovelace"], "published": "2020-01-01"},
            "2001.00002": {"title": "B", "authors": ["Bo Two"], "published": "2021-01-01"},
        },
    })
    scan = _doc({"patterns": {"ece": "x"}, "papers": {"p1": {"n_pages": 3, "matches": {"ece": {"count": 0, "snippets": []}}}}})
    up = _doc({"upstream_repo": "r", "upstream_commit": "c" * 40, "n_folders": 1, "n_files": 2,
               "totals": {"shift": 1}, "folders": {"F": {"n_files": 2, "counts": {"shift": 1}, "files": {}}}})
    screening = {"papers": {"2001.00002": {"category": "closest", "why": "w"}}}
    return lit, scan, up, screening


def test_render_contains_counts_and_off_topic_list():
    text = rp.render(*_fixtures())
    assert "AUTO-GENERATED" in text
    assert "| `q1` | 5 | 2 |" in text
    assert "| closest | 1 |" in text and "| off-topic on title screen | 1 |" in text
    assert "A \\| pipe" in text  # table-safe escaping
    assert "| `F` | 2 | 0 | 0 | 0 | 0 | 1 | 0 |" in text


def test_render_rejects_unknown_screening_ids_and_categories():
    lit, scan, up, screening = _fixtures()
    with pytest.raises(rp.ReportError, match="not returned"):
        rp.render(lit, scan, up, {"papers": {"9999.99999": {"category": "closest", "why": ""}}})
    with pytest.raises(rp.ReportError, match="category"):
        rp.render(lit, scan, up, {"papers": {"2001.00001": {"category": "maybe", "why": ""}}})


@pytest.mark.skipif(not (REPO_ROOT / "results/p1/lit_search_v5.json").exists(), reason="P1 results not committed yet")
def test_committed_evidence_page_is_up_to_date(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    assert rp.main(["--check"]) == 0


mb = load_module("scripts/make_bib.py", "make_bib")


def test_make_bib_keys_and_fields():
    lit = {"results": {"papers": {
        "2001.00001": {"arxiv_id": "2001.00001", "title": "T & one", "authors": ["Aleksandra Ćiprijanović", "B"],
                       "published": "2020-01-01", "primary_category": "astro-ph.CO", "doi": "10.1/x", "journal_ref": ""},
        "2002.00002": {"arxiv_id": "2002.00002", "title": "T two", "authors": ["Zed Ćiprijanović"],
                       "published": "2020-02-01", "primary_category": "cs.LG", "doi": "", "journal_ref": "ApJ 1"},
        "2003.00003": {"arxiv_id": "2003.00003", "title": "skip", "authors": ["X Y"],
                       "published": "2020-03-01", "primary_category": "cs.LG", "doi": "", "journal_ref": ""},
    }}}
    screening = {"papers": {"2001.00001": {"category": "closest"}, "2002.00002": {"category": "method"}}}
    text = mb.render(lit, screening)
    assert "@article{ciprijanovic2020a," in text and "@article{ciprijanovic2020b," in text
    assert "2003.00003" not in text  # not screened in, not cited
    assert r"T \& one" in text and "doi = {10.1/x}" in text and "note = {ApJ 1}" in text


@pytest.mark.skipif(not (REPO_ROOT / "results/p1/lit_search_v5.json").exists(), reason="P1 results not committed yet")
def test_committed_bib_is_up_to_date(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    assert mb.main(["--check"]) == 0


def test_explicit_bib_key_keeps_existing_keys_stable():
    """D-067: a later paper with the same first author and year must not rename an existing key."""
    from conftest import load_module

    mb = load_module("scripts/make_bib.py", "make_bib_keys")
    lit = {"results": {"papers": {
        "1": {"authors": ["A. Smith"], "published": "2020-01-01", "title": "t1"},
        "2": {"authors": ["B. Smith"], "published": "2020-05-01", "title": "t2"}}}}
    one = {"papers": {"1": {"category": "related"}}}
    assert [k for k, _ in mb.entries(lit, one)] == ["smith2020"]
    two = {"papers": {"1": {"category": "related"}, "2": {"category": "related", "key": "smithlater2020"}}}
    assert sorted(k for k, _ in mb.entries(lit, two)) == ["smith2020", "smithlater2020"]
    with pytest.raises(SystemExit):
        mb.entries(lit, {"papers": {"1": {"category": "related", "key": "Bad Key"}}})
