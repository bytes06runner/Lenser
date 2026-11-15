"""Repo-level guards: required files exist, handoff template intact, and the
commit-identity rule from CLAUDE.md holds (no AI-tool attribution anywhere)."""

import subprocess

import pytest

from conftest import REPO_ROOT

REQUIRED = [
    "CLAUDE.md", "README.md", "LICENSE", "pyproject.toml", "Makefile", ".gitignore",
    ".github/workflows/tests.yml",
    "docs/HANDOFF.md", "docs/HANDOFF_LOG.md", "docs/decisions.md", "docs/claims.md",
    "docs/glossary.md", "docs/later.md", "docs/data_cards.md",
    "docs/upstream/README.md", "docs/upstream/issue_drafts.md",
    "docs/upstream/email_drafts.md", "docs/upstream/pr_drafts.md",
    "docs/brief/kickoff.md", "docs/brief/overview.md",
    "kaggle/jobs/README.md", "kaggle/jobs/_template/run.py", "kaggle/jobs/_template/kernel-metadata.json",
    "paper/main.tex", "paper/refs.bib",
    "scripts/verify_bib.py", "scripts/make_macros.py", "scripts/check_language.py",
    "configs/README.md", "data/README.md", "results/README.md",
]
HANDOFF_HEADINGS = [
    "# HANDOFF",
    "## Done this session",
    "## In progress",
    "## Next 3 steps",
    "## Open questions for Srijeet",
    "## Kaggle jobs",
    "## Verification status",
    "## Risks / things the next session must not forget",
    "## Resume commands",
]
# Built by concatenation so this file does not match its own search.
TOOL_NAME = "claude" + " code"


def _git(*args):
    return subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, text=True)


def _in_git_repo():
    return _git("rev-parse", "--is-inside-work-tree").returncode == 0


@pytest.mark.parametrize("rel", REQUIRED)
def test_required_file_exists(rel):
    assert (REPO_ROOT / rel).exists(), rel


def test_handoff_follows_template():
    text = (REPO_ROOT / "docs/HANDOFF.md").read_text()
    pos = [text.find(h) for h in HANDOFF_HEADINGS]
    assert all(p >= 0 for p in pos), [h for h, p in zip(HANDOFF_HEADINGS, pos) if p < 0]
    assert pos == sorted(pos), "headings out of order"
    assert "Account:" in text and "Phase:" in text and "Last commit:" in text


def test_claude_md_has_all_hard_rules():
    text = (REPO_ROOT / "CLAUDE.md").read_text()
    for n in range(1, 15):
        assert f"\n{n}. " in text, f"hard rule {n} missing"


@pytest.mark.skipif(not _in_git_repo(), reason="not a git checkout")
def test_no_tool_name_in_tracked_files():
    files = _git("ls-files").stdout.split()
    hits = []
    for rel in files:
        p = REPO_ROOT / rel
        try:
            text = p.read_text(encoding="utf-8").lower()
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        if TOOL_NAME in text:
            hits.append(rel)
    assert hits == []


@pytest.mark.skipif(not _in_git_repo(), reason="not a git checkout")
def test_no_ai_attribution_in_commits():
    log = _git("log", "--format=%an <%ae>%n%cn <%ce>%n%B%n----").stdout.lower()
    for bad in ("anthropic", "claude", "generated with"):
        assert bad not in log, f"commit history contains {bad!r}"
