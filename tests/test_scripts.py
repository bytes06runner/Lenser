"""Tests for scripts/verify_bib.py, scripts/make_macros.py, scripts/check_language.py
and the Kaggle job template (run locally)."""

import json
import os

import pytest

from lenser import provenance
from lenser.results_io import read_results, write_results

from conftest import REPO_ROOT, load_module

vb = load_module("scripts/verify_bib.py", "verify_bib")
mm = load_module("scripts/make_macros.py", "make_macros")
cl = load_module("scripts/check_language.py", "check_language")

BIB = r"""
@comment{ignored}
@article{alexander2020,
  title = {Deep Learning the Morphology of Dark Matter Substructure},
  author = {Alexander, Stephon and others},
  eprint = {1909.07346},
  doi = {10.3847/1538-4357/ab7925},
  year = 2020
}
@misc{nolink, title = "A paper with {nested {braces}}", year = 2021}
@misc{badid, title = {X}, eprint = {19.07346}}
"""


# ---------------- verify_bib ----------------

def test_parse_bib():
    entries = {e["ID"]: e for e in vb.parse_bib(BIB)}
    assert set(entries) == {"alexander2020", "nolink", "badid"}
    assert entries["alexander2020"]["eprint"] == "1909.07346"
    assert entries["alexander2020"]["year"] == "2020"
    assert entries["nolink"]["title"] == "A paper with {nested {braces}}"


def test_offline_checks():
    entries = {e["ID"]: e for e in vb.parse_bib(BIB)}
    assert vb.offline_problems(entries["alexander2020"]) == []
    assert "no eprint (arXiv ID) and no doi" in vb.offline_problems(entries["nolink"])
    assert any("malformed arXiv" in p for p in vb.offline_problems(entries["badid"]))
    assert vb.ARXIV_OLD.match("astro-ph/0601001")


def test_online_with_fake_network():
    title = "Deep Learning the Morphology of Dark Matter Substructure"
    feed = f"<feed><title>arXiv Query</title><entry><id>x</id><title>{title}</title></entry></feed>"

    def fake_fetch(url):
        if "arxiv" in url:
            return feed
        return json.dumps({"message": {"title": [title]}})

    entry = vb.parse_bib(BIB)[0]
    assert vb.online_problems(entry, fake_fetch) == []
    entry_wrong = dict(entry, title="Some Other Paper Entirely")
    assert len(vb.online_problems(entry_wrong, fake_fetch)) == 2


def test_online_unresolved_arxiv():
    entry = {"ID": "x", "title": "T", "eprint": "9999.99999"}
    assert vb.online_problems(entry, lambda url: "<feed><title>q</title></feed>") == [
        "arXiv:9999.99999 did not resolve"
    ]


def test_verify_flags_duplicates(tmp_path):
    p = tmp_path / "r.bib"
    p.write_text("@misc{a, title={T}, eprint={2001.00001}}\n@misc{a, title={T}, eprint={2001.00001}}\n")
    # dict keeps one key; the duplicate is reported on it
    assert vb.verify(p, online=False)["a"] == ["duplicate key"]


def test_empty_repo_bib_passes():
    assert vb.main([str(REPO_ROOT / "paper" / "refs.bib")]) == 0


@pytest.mark.network
@pytest.mark.skipif(os.environ.get("LENSER_NETWORK_TESTS") != "1", reason="network tests disabled")
def test_real_arxiv_lookup():
    assert vb.titles_match(
        "Deep Learning the Morphology of Dark Matter Substructure", vb.arxiv_title("1909.07346")
    )


# ---------------- make_macros ----------------

def _write(tmp_repo, path, macros, dirty=False):
    prov = provenance.collect(seed=0, config={}, dataset_version="v0", repo_root=tmp_repo)
    prov["git_dirty"] = dirty
    write_results(path, results={"r": 1}, provenance=prov, macros=macros, allow_dirty=dirty)


def test_macros_generated(tmp_repo, tmp_path):
    res = tmp_path / "results"
    _write(tmp_repo, res / "a.json", {"AccRZero": {"value": 0.93456, "fmt": ".3f"}, "NTest": 3000})
    _write(tmp_repo, res / "b.json", {"ModelName": "ResNet_18"})
    out = tmp_path / "m.tex"
    assert mm.main(["--results", str(res), "--out", str(out)]) == 0
    text = out.read_text()
    assert "\\newcommand{\\AccRZero}{0.935}" in text
    assert "\\newcommand{\\NTest}{3000}" in text
    assert "\\newcommand{\\ModelName}{ResNet\\_18}" in text
    assert text.startswith("% AUTO-GENERATED")


def test_macros_refuse_dirty_results(tmp_repo, tmp_path):
    _write(tmp_repo, tmp_path / "r" / "a.json", {"X": 1}, dirty=True)
    with pytest.raises(mm.MacroError, match="dirty"):
        mm.collect(tmp_path / "r")


def test_macros_refuse_bare_float_bad_name_and_duplicates(tmp_repo, tmp_path):
    _write(tmp_repo, tmp_path / "f" / "a.json", {"X": 0.5})
    with pytest.raises(mm.MacroError, match="format"):
        mm.collect(tmp_path / "f")
    _write(tmp_repo, tmp_path / "n" / "a.json", {"Acc1": 1})
    with pytest.raises(mm.MacroError, match="letters only"):
        mm.collect(tmp_path / "n")
    _write(tmp_repo, tmp_path / "d" / "a.json", {"X": 1})
    _write(tmp_repo, tmp_path / "d" / "b.json", {"X": 2})
    with pytest.raises(mm.MacroError, match="both"):
        mm.collect(tmp_path / "d")


def test_macros_refuse_hand_written_results(tmp_path):
    (tmp_path / "r").mkdir()
    (tmp_path / "r" / "hand.json").write_text(json.dumps({"macros": {"X": 1}}))
    with pytest.raises(ValueError):
        mm.collect(tmp_path / "r")


# ---------------- check_language ----------------

def test_forbidden_phrases_fail():
    problems = cl.scan_text("This method solves lensing perfectly.\nfine line\n", "t.tex", set())
    assert len(problems) == 2
    assert cl.scan_text("The dissolved gas and resolves aliases.", "t.tex", set()) == []


def test_gated_phrase_needs_passed_claim():
    line = "Our ensemble outperforms the baseline."
    assert len(cl.scan_text(line, "t.tex", set())) == 1
    assert len(cl.scan_text(line + " % claim:C001", "t.tex", set())) == 1
    assert cl.scan_text(line + " % claim:C001", "t.tex", {"C001"}) == []


def test_passed_claims_parser(tmp_path):
    p = tmp_path / "claims.md"
    p.write_text(
        "| ID | Claim | Evidence | Audit |\n|---|---|---|---|\n"
        "| C001 | x | f.json | PASS |\n| C002 | y | g.json | FAIL |\n| C003 | z | h.json | UNCLEAR |\n"
    )
    assert cl.passed_claims(p) == {"C001"}


def test_repo_paper_and_readme_are_clean():
    os.chdir(REPO_ROOT)
    assert cl.main([]) == 0


# ---------------- Kaggle template ----------------

def test_kaggle_template_runs_locally_and_resumes(tmp_path):
    job = load_module("kaggle/jobs/_template/run.py", "kaggle_template_run")
    out = tmp_path / "out"
    assert job.main(["--local", "--out", str(out), "--allow-dirty"]) == 0
    doc = read_results(out / "template" / "results.json")
    assert doc["results"]["n_total"] == 3000
    first_mean = doc["results"]["mean_total"]

    # Simulate a crash after chunk001: delete chunk002 and the results file, re-run.
    (out / "template" / "checkpoints" / "chunk002.json").unlink()
    (out / "template" / "results.json").unlink()
    assert job.main(["--local", "--out", str(out), "--allow-dirty"]) == 0
    assert read_results(out / "template" / "results.json")["results"]["mean_total"] == first_mean


def test_kaggle_metadata_is_valid():
    meta = json.loads((REPO_ROOT / "kaggle/jobs/_template/kernel-metadata.json").read_text())
    for key in ("id", "title", "code_file", "language", "kernel_type", "is_private", "enable_gpu", "enable_internet"):
        assert key in meta
    assert meta["id"].startswith("srijeetbanerjee/lenser-")
    assert meta["is_private"] is True
    assert (REPO_ROOT / "kaggle/jobs/_template" / meta["code_file"]).exists()
