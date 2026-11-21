"""Shared test helpers."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def load_module(relpath: str, name: str):
    """Import a script (scripts/*.py, kaggle/jobs/*/job.py) that is not part of the package."""
    return load_module_from(REPO_ROOT / relpath, name)


def load_module_from(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def git(repo: Path, *args: str) -> str:
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "test",
        "GIT_AUTHOR_EMAIL": "test@example.invalid",
        "GIT_COMMITTER_NAME": "test",
        "GIT_COMMITTER_EMAIL": "test@example.invalid",
    }
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True, env=env).stdout.strip()


def commit_all(repo: Path, msg: str) -> str:
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", msg)
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def tmp_repo(tmp_path: Path) -> Path:
    """A throwaway git repo with one commit holding a tracked entry-point script."""
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    (repo / "README").write_text("x\n")
    (repo / "scripts" / "run.py").write_text("# entry point used by tests\n")
    commit_all(repo, "init")
    return repo


@pytest.fixture
def entry(tmp_repo: Path) -> Path:
    return tmp_repo / "scripts" / "run.py"


# Tests that need the optional simulator stack skip cleanly on a base install (`make setup`, CI: `.[dev]`),
# instead of failing with ModuleNotFoundError (fresh-clone test before the prereg-v1 tag, D-090).
SIM_MODULES = ("lenstronomy", "astropy", "scipy", "matplotlib")
sim_extra = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in SIM_MODULES), reason="needs the sim extra")
