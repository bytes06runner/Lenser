"""Provenance: the "where did this number come from" stamp (hard rule 7).

Every results file must record the git commit, whether the working tree had
uncommitted changes, the random seed, the full config, the dataset version,
the Python version and the versions of key packages. With that stamp, anyone
can check out the same commit, install the same versions and re-run.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any, Iterable, Mapping

REQUIRED_KEYS: tuple[str, ...] = (
    "git_commit",
    "git_dirty",
    "seed",
    "config",
    "config_sha256",
    "dataset_version",
    "python_version",
    "packages",
    "created_utc",
)

# Packages whose versions we always record. Missing ones are stored as None.
DEFAULT_PACKAGES: tuple[str, ...] = (
    "lenser",
    "numpy",
    "pyyaml",
    "torch",
    "lenstronomy",
    "pyHalo",
)

# On Kaggle or in a pip-installed copy there may be no .git folder; the job
# script then exports the pinned commit in this variable.
COMMIT_ENV_VAR = "LENSER_GIT_COMMIT"


def _git(args: list[str], repo_root: Path | None) -> str:
    out = subprocess.run(
        ["git", *args],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    )
    return out.stdout.strip()


def git_commit(repo_root: Path | None = None) -> str:
    """Full 40-character hash of HEAD (or the value of LENSER_GIT_COMMIT)."""
    env = os.environ.get(COMMIT_ENV_VAR)
    if env:
        return env
    return _git(["rev-parse", "HEAD"], repo_root)


def git_is_dirty(repo_root: Path | None = None) -> bool:
    """True if tracked files have uncommitted changes.

    Untracked files are ignored on purpose: a fresh results file is itself
    untracked at the moment it is written.
    """
    if os.environ.get(COMMIT_ENV_VAR):
        return False
    status = _git(["status", "--porcelain", "--untracked-files=no"], repo_root)
    return bool(status)


def package_versions(names: Iterable[str] = DEFAULT_PACKAGES) -> dict[str, str | None]:
    versions: dict[str, str | None] = {}
    for name in names:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def canonical_json(obj: Any) -> str:
    """JSON with sorted keys and no extra spaces, so equal dicts give equal text."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def config_sha256(config: Mapping[str, Any]) -> str:
    return hashlib.sha256(canonical_json(config).encode("utf-8")).hexdigest()


def collect(
    *,
    seed: int,
    config: Mapping[str, Any],
    dataset_version: str,
    packages: Iterable[str] = DEFAULT_PACKAGES,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Build the provenance block for one run."""
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an int")
    if not dataset_version:
        raise ValueError("dataset_version must be a non-empty string")
    config = dict(config)
    return {
        "git_commit": git_commit(repo_root),
        "git_dirty": git_is_dirty(repo_root),
        "seed": seed,
        "config": config,
        "config_sha256": config_sha256(config),
        "dataset_version": dataset_version,
        "python_version": platform.python_version(),
        "packages": package_versions(packages),
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def missing_keys(provenance: Mapping[str, Any]) -> list[str]:
    return [k for k in REQUIRED_KEYS if k not in provenance]
