"""Repo-level guards: required files exist, handoff template intact, and the
commit-identity rule from CLAUDE.md (rule 14) holds."""

import re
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
    "kaggle/jobs/README.md", "kaggle/jobs/_template/launch.py", "kaggle/jobs/_template/job.py",
    "kaggle/jobs/_template/kernel-metadata.json",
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

REQUIRED_IDENTITY = "bytes06runner <cybrobasics@gmail.com>"
# The repository's very first commit was created on github.com by the owner (real name, same email).
ALLOWED_EXCEPTIONS = {"ff8644cff74ce761477ba41fbee90f0d2898814b"}

# AI-vendor / product names that must not appear. Built by concatenation so this file
# does not match itself. The rules file name "CLAUDE.md" is allowed (the tool needs it).
_NAME = "clau" + "de"
BANNED = re.compile(rf"\b{_NAME}\b(?!\.md)|anthro" + "pic", re.IGNORECASE)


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


def test_banned_pattern_behaves():
    assert BANNED.search("a separate " + _NAME + " session")
    assert BANNED.search(_NAME.upper() + " Code")
    assert not BANNED.search("read CLAUDE.md first")


@pytest.mark.skipif(not _in_git_repo(), reason="not a git checkout")
def test_no_ai_product_names_in_tracked_files():
    files = [f for f in _git("ls-files", "-z").stdout.split("\0") if f]
    hits = []
    for rel in files:
        try:
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if BANNED.search(line):
                hits.append(f"{rel}:{n}")
    assert hits == []


@pytest.mark.skipif(not _in_git_repo(), reason="not a git checkout")
def test_commit_messages_have_no_attribution():
    log = _git("log", "--format=%H%n%B%n----").stdout
    assert not BANNED.search(log)
    assert "co-authored-by" not in log.lower()
    assert "generated with" not in log.lower()


@pytest.mark.skipif(not _in_git_repo(), reason="not a git checkout")
def test_commit_identity():
    bad = []
    for line in _git("log", "--format=%H|%P|%an <%ae>|%cn <%ce>").stdout.splitlines():
        sha, parents, author, committer = line.split("|")
        if sha in ALLOWED_EXCEPTIONS or len(parents.split()) > 1:
            continue  # initial github.com commit; merge commits made by GitHub for PR CI
        if author != REQUIRED_IDENTITY or committer != REQUIRED_IDENTITY:
            bad.append(f"{sha[:10]} author={author} committer={committer}")
    assert bad == []
