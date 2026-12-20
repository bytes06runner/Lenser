"""README results section is generated from committed files (scripts/make_readme.py, D-152)."""
import importlib.util
import re

from conftest import REPO_ROOT


def _mod():
    spec = importlib.util.spec_from_file_location("make_readme", REPO_ROOT / "scripts" / "make_readme.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_readme_section_matches_results_files():
    assert _mod().main(["--repo", str(REPO_ROOT), "--check"]) == 0


def test_readme_figures_exist():
    m = _mod()
    for fig in (m.FIG_ACC, m.FIG_SEL):
        assert (REPO_ROOT / fig).is_file(), fig


def test_only_pass_claims_are_written_out():
    m = _mod()
    text = "\n".join([
        "| ID | Claim | Evidence | Audit |", "|---|---|---|---|",
        "| C001 | ok claim | `a.json` | PASS |",
        "| C002 | post hoc claim | `b.json` | PASS (post hoc) |",
        "| C003 | open claim | `c.json` | UNCLEAR (waiting) |",
        "| C004 | wrong claim | `d.json` | FAIL |",
    ])
    ok, other = m.pass_claims(text)
    assert [c[0] for c in ok] == ["C001", "C002"] and ok[1][2] == "PASS (post hoc)" and ok[0][1] == "ok claim"
    assert other == ["C003", "C004"]


def test_stale_section_is_detected(tmp_path):
    m = _mod()
    readme = (REPO_ROOT / "README.md").read_text()
    assert m.BEGIN in readme and m.END in readme
    edited = readme.replace("supported.", "supported (edited by hand).", 1)
    assert edited != readme
    assert m.replace(edited, m.section(REPO_ROOT)) != edited


def test_classification_and_localization_are_separate():
    lines = _mod().comparison(REPO_ROOT)
    headings = [line for line in lines if line.startswith("### ")]
    assert len(headings) == 2
    assert "classification" in headings[0] and "locate" in headings[1]
    text = "\n".join(lines)
    assert "unpaired" in text and "post hoc" in text
    assert "without an injection" in text and "Simulation-only" in text
    for line in lines:
        for path in re.findall(r"\]\((docs/[^)]+)\)", line):
            assert (REPO_ROOT / path).is_file(), path
