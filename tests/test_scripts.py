"""Tests for scripts/verify_bib.py, scripts/make_macros.py, scripts/check_language.py
and the Kaggle job template (run locally)."""

import json
import os

import pytest

from lenser import provenance
from lenser.results_io import read_results, write_results

from conftest import REPO_ROOT, commit_all, load_module, load_module_from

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
    entry_short = dict(entry, title="Dark Matter")  # a substring of the real title must not pass
    assert len(vb.online_problems(entry_short, fake_fetch)) == 2


def test_online_first_author_must_match():
    title = "Deep Learning the Morphology of Dark Matter Substructure"
    feed = (f"<feed><title>q</title><entry><title>{title}</title>"
            "<author><name>Stephon Alexander</name></author></entry></feed>")
    crossref = json.dumps({"message": {"title": [title], "author": [{"family": "Alexander"}]}})

    def fake_fetch(url):
        return feed if "arxiv" in url else crossref

    entry = vb.parse_bib(BIB)[0]  # author = {Alexander, Stephon and others}
    assert vb.online_problems(entry, fake_fetch) == []
    wrong = dict(entry, author="Smith, John")
    assert len(vb.online_problems(wrong, fake_fetch)) == 2
    assert vb.first_author_surname("Stephon Alexander and B. C") == "alexander"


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

def _write(repo, entry, rel, macros, dirty=False):
    prov = provenance.collect(seed=0, config={}, dataset_version="v0", entry_point=entry, repo_root=repo)
    prov["git_dirty"] = dirty
    path = repo / rel
    write_results(path, results={"r": 1}, provenance=prov, macros=macros, allow_dirty=dirty)
    return path


def test_macros_generated(tmp_repo, entry):
    _write(tmp_repo, entry, "results/a.json", {"AccRZero": {"value": 0.93456, "fmt": ".3f"}, "NTest": 3000})
    _write(tmp_repo, entry, "results/b.json", {"ModelName": "ResNet_18 a{b}^c~"})
    commit_all(tmp_repo, "results")
    out = tmp_repo / "m.tex"
    assert mm.main(["--results", str(tmp_repo / "results"), "--out", str(out), "--repo", str(tmp_repo)]) == 0
    text = out.read_text()
    assert "\\newcommand{\\AccRZero}{0.935}" in text
    assert "\\newcommand{\\NTest}{3000}" in text
    assert r"\newcommand{\ModelName}{ResNet\_18 a\{b\}\textasciicircum{}c\textasciitilde{}}" in text
    assert text.startswith("% AUTO-GENERATED")


def test_macros_refuse_uncommitted_or_edited_results(tmp_repo, entry):
    path = _write(tmp_repo, entry, "results/a.json", {"X": 1})
    with pytest.raises(mm.MacroError, match="not committed"):
        mm.collect(tmp_repo / "results", tmp_repo)
    commit_all(tmp_repo, "results")
    path.write_text(path.read_text().replace('"X": 1', '"X": 2'))
    with pytest.raises(mm.MacroError, match="uncommitted edits"):
        mm.collect(tmp_repo / "results", tmp_repo)


def test_macros_refuse_unknown_commit(tmp_repo, entry):
    path = _write(tmp_repo, entry, "results/a.json", {"X": 1})
    doc = json.loads(path.read_text())
    doc["provenance"]["git_commit"] = "0" * 40
    path.write_text(json.dumps(doc))
    commit_all(tmp_repo, "results with fake commit")
    with pytest.raises(mm.MacroError, match="does not exist"):
        mm.collect(tmp_repo / "results", tmp_repo)


def test_macros_refuse_dirty_results(tmp_repo, entry):
    _write(tmp_repo, entry, "results/a.json", {"X": 1}, dirty=True)
    commit_all(tmp_repo, "dirty results")
    with pytest.raises(mm.MacroError, match="dirty"):
        mm.collect(tmp_repo / "results", tmp_repo)


@pytest.mark.parametrize(
    "macros,match",
    [({"X": 0.5}, "format"), ({"Acc1": 1}, "letters only"), ({"X": {"value": None, "fmt": ".3f"}}, "number or string")],
)
def test_macros_refuse_bad_specs(tmp_repo, entry, macros, match):
    _write(tmp_repo, entry, "results/a.json", macros)
    commit_all(tmp_repo, "results")
    with pytest.raises(mm.MacroError, match=match):
        mm.collect(tmp_repo / "results", tmp_repo)


def test_macros_refuse_duplicates(tmp_repo, entry):
    _write(tmp_repo, entry, "results/a.json", {"X": 1})
    _write(tmp_repo, entry, "results/b.json", {"X": 2})
    commit_all(tmp_repo, "results")
    with pytest.raises(mm.MacroError, match="both"):
        mm.collect(tmp_repo / "results", tmp_repo)


def test_macros_refuse_hand_written_results(tmp_path):
    (tmp_path / "r").mkdir()
    (tmp_path / "r" / "hand.json").write_text(json.dumps({"macros": {"X": 1}}))
    with pytest.raises(ValueError):
        mm.collect(tmp_path / "r", tmp_path)


# ---------------- check_language ----------------

def test_forbidden_phrases_fail():
    problems = cl.scan_text("This method solves lensing perfectly.\nfine line\n", "t.tex", set())
    assert len(problems) == 2
    assert cl.scan_text("The dissolved gas and resolves aliases; we solve for theta.", "t.tex", set()) == []


def test_phrases_split_across_lines_are_caught():
    problems = cl.scan_text("This is state of the\nart work.\n", "t.tex", set())
    assert len(problems) == 1 and problems[0].startswith("t.tex:2:")
    assert len(cl.scan_text("we definitively\n", "t.tex", set())) == 1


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


def test_latex_ties_and_soft_hyphens_do_not_hide_phrases():
    assert len(cl.scan_text("a state~of~the~art result", "t.tex", set())) == 1
    assert len(cl.scan_text("it out\\-performs the rest", "t.tex", set())) == 1
    assert len(cl.scan_text("it out-performs the rest", "t.tex", set())) == 1
    assert len(cl.scan_text("it out{}performs the rest", "t.tex", set())) == 1
    assert len(cl.scan_text("a state\\ of\\ the\\ art result", "t.tex", set())) == 1


def test_repo_paper_and_readme_are_clean(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    assert cl.main([]) == 0


# ---------------- Kaggle template ----------------

job = load_module("kaggle/jobs/_template/job.py", "kaggle_template_job")


def test_kaggle_template_runs_locally_and_resumes(tmp_path):
    out = tmp_path / "out"
    assert job.main(["--out", str(out), "--allow-dirty"]) == 0
    doc = read_results(out / "results.json")
    assert doc["results"]["n_total"] == 3000
    assert doc["provenance"]["entry_point"]["path"] == "kaggle/jobs/_template/job.py"
    first_mean = doc["results"]["mean_total"]

    # Simulate a crash after chunk001: delete chunk002 and the results file, re-run.
    (out / "checkpoints" / "chunk002.json").unlink()
    (out / "results.json").unlink()
    assert job.main(["--out", str(out), "--allow-dirty"]) == 0
    assert read_results(out / "results.json")["results"]["mean_total"] == first_mean


def test_kaggle_template_refuses_stale_checkpoints(tmp_path, monkeypatch):
    from lenser.checkpoint import StaleCheckpointError

    out = tmp_path / "out"
    assert job.main(["--out", str(out), "--allow-dirty"]) == 0
    monkeypatch.setitem(job.CONFIG, "n_per_chunk", 10)  # config changed, same output folder
    with pytest.raises(StaleCheckpointError):
        job.main(["--out", str(out), "--allow-dirty"])


def test_kaggle_restore_copies_only_matching_stamps(tmp_path):
    from lenser.checkpoint import ChunkCheckpoint, make_stamp

    good = make_stamp(config_sha256="a" * 64, seed=0, git_commit="b" * 40, worktree="clean", dataset_version="v0")
    bad = dict(good, seed=1)
    ChunkCheckpoint(tmp_path / "input" / "prev1" / "checkpoints", good).save("chunk000", {"n": 1})
    ChunkCheckpoint(tmp_path / "input" / "prev2" / "checkpoints", bad).save("chunk001", {"n": 1})
    target = ChunkCheckpoint(tmp_path / "new" / "checkpoints", good)
    assert job.restore_checkpoints(tmp_path / "input", target.root, good) == (1, 1)
    assert target.pending(["chunk000", "chunk001"]) == ["chunk001"]


def test_kaggle_launcher_keeps_token_out_of_files_and_logs():
    text = (REPO_ROOT / "kaggle/jobs/_template/launch.py").read_text()
    assert 'CLONE_DIR = Path("/tmp/Lenser")' in text  # clone is not saved as kernel output
    assert "@github.com" not in text  # token not in a URL
    assert '"GIT_CONFIG_VALUE_0"' in text  # token passed via environment, not argv
    assert '"-c"' not in text  # no `git -c <secret>` on the command line
    assert "check=True" not in text.split("def main")[1].split("checkout")[0]  # clone errors never echo the command


def test_kaggle_template_does_not_reuse_dirty_chunks(tmp_path, tmp_repo):
    """Chunks computed with uncommitted edits must not be reused after the edit is reverted."""
    import shutil
    from conftest import commit_all

    (tmp_repo / "kaggle" / "jobs" / "_template").mkdir(parents=True)
    shutil.copytree(REPO_ROOT / "src", tmp_repo / "src")
    job_file = tmp_repo / "kaggle" / "jobs" / "_template" / "job.py"
    shutil.copy(REPO_ROOT / "kaggle/jobs/_template/job.py", job_file)
    commit_all(tmp_repo, "job")
    local = load_module_from(job_file, "tmp_job_clean")
    out = tmp_path / "out"

    original = job_file.read_text()
    job_file.write_text(original + "\n# uncommitted edit\n")
    assert local.main(["--repo", str(tmp_repo), "--out", str(out), "--allow-dirty"]) == 0
    job_file.write_text(original)  # revert: tree is clean again
    from lenser.checkpoint import StaleCheckpointError
    with pytest.raises(StaleCheckpointError):
        local.main(["--repo", str(tmp_repo), "--out", str(out)])


def test_kaggle_metadata_is_valid():
    meta = json.loads((REPO_ROOT / "kaggle/jobs/_template/kernel-metadata.json").read_text())
    for key in ("id", "title", "code_file", "language", "kernel_type", "is_private", "enable_gpu", "enable_internet"):
        assert key in meta
    assert meta["id"].startswith("srijeetbanerjee/lenser-")
    assert meta["is_private"] is True
    assert meta["code_file"] == "launch.py"
    assert (REPO_ROOT / "kaggle/jobs/_template" / meta["code_file"]).exists()


def test_title_match_allows_dropped_lead_in_but_not_fragments():
    arxiv = "One never walks alone: the effect of the perturber population on subhalo measurements"
    journal = "The effect of the perturber population on subhalo measurements"
    assert vb.titles_match(arxiv, journal)
    assert not vb.titles_match("Dark Matter", "Deep Learning the Morphology of Dark Matter Substructure")
    assert not vb.titles_match("Prefix: Dark Matter", "Deep Learning the Morphology of Dark Matter Substructure")


def test_compound_surnames():
    assert vb.surnames_match("rivero", "diaz rivero")
    assert vb.surnames_match("anau montel", "montel")
    assert not vb.surnames_match("smith", "goldsmith")


def test_resume_receipts_are_metadata_and_cannot_supply_macros(tmp_path):
    from lenser.results_io import ResultsError
    path = tmp_path / "kaggle" / "job" / "v1" / "verification.json"
    path.parent.mkdir(parents=True)
    receipt = dict(kaggle_kernel="a/b", version=1, git_commit="abc",
                   log_sha256="log", workers={"first": {}})
    path.write_text(json.dumps(receipt))
    assert mm.collect(tmp_path) == []
    path.write_text(json.dumps(dict(receipt, macros={"Bogus": 9})))
    with pytest.raises(ResultsError):
        mm.collect(tmp_path)
    path.write_text("{}")
    with pytest.raises(ResultsError):
        mm.collect(tmp_path)



def test_local_partial_checkpoint_is_not_a_results_file(tmp_path):
    chunks = tmp_path / "example.json.chunks"
    chunks.mkdir()
    (chunks / "part.json").write_text(json.dumps({"stamp": {}, "payload": {}}))
    assert mm.collect(tmp_path) == []
