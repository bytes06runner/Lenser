"""Provenance: the "where did this number come from" stamp (hard rule 7).

Every results file must record the git commit, whether the code had uncommitted
changes, which script produced it, the random seed, the full config, the dataset
version, the Python version and the versions of key packages. With that stamp,
anyone can check out the same commit, install the same versions and re-run.

"Dirty" (uncommitted) means any of:
  - a tracked file has edits that are not committed;
  - there is an untracked file inside a code folder (src/, scripts/, kaggle/, configs/, notebooks/);
  - the entry-point script itself is untracked or edited.
Untracked files elsewhere (e.g. the new results file being written) do not count.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import subprocess
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any, Iterable, Mapping

REQUIRED_KEYS: tuple[str, ...] = (
    "git_commit",
    "git_dirty",
    "entry_point",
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

# Untracked files in these folders make the tree dirty (new code that is not committed).
CODE_DIRS: tuple[str, ...] = ("src", "scripts", "kaggle", "configs", "notebooks")

COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")


def _git(args: list[str], repo_root: Path | None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=repo_root, capture_output=True, text=True)


def _git_out(args: list[str], repo_root: Path | None) -> str:
    out = _git(args, repo_root)
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {out.stderr.strip()}")
    return out.stdout.strip()


def repo_toplevel(repo_root: Path | None = None) -> Path:
    return Path(_git_out(["rev-parse", "--show-toplevel"], repo_root))


def git_commit(repo_root: Path | None = None) -> str:
    """Full 40-character hash of HEAD."""
    return _git_out(["rev-parse", "HEAD"], repo_root)


def git_is_dirty(repo_root: Path | None = None) -> bool:
    """True if tracked files are edited or a code folder holds untracked files."""
    if _git_out(["status", "--porcelain", "--untracked-files=no"], repo_root):
        return True
    top = repo_toplevel(repo_root)
    dirs = [d for d in CODE_DIRS if (top / d).exists()]
    if dirs:
        untracked = _git_out(["ls-files", "--others", "--exclude-standard", "--", *dirs], top)
        if untracked:
            return True
    return False


def worktree_fingerprint(repo_root: Path | None = None) -> str:
    """'clean', or a SHA-256 of the uncommitted changes (diff of tracked files plus
    the contents of untracked code files). Two different uncommitted edits give
    different fingerprints, so work done under one is never mistaken for the other."""
    if not git_is_dirty(repo_root):
        return "clean"
    top = repo_toplevel(repo_root)
    h = hashlib.sha256()
    diff = subprocess.run(["git", "diff", "HEAD", "--binary"], cwd=top, capture_output=True, check=True)
    h.update(diff.stdout)
    dirs = [d for d in CODE_DIRS if (top / d).exists()]
    if dirs:
        listed = _git(["ls-files", "-z", "--others", "--exclude-standard", "--", *dirs], top).stdout
        for rel in sorted(f for f in listed.split("\0") if f):
            path = top / rel
            h.update(rel.encode())
            # A dangling symlink has no content to hash; record that it exists.
            h.update(_sha256_file(path).encode() if path.is_file() else b"<not a regular file>")
    return "dirty:" + h.hexdigest()


def code_fingerprint(repo_root: Path | None = None, paths: tuple[str, ...] | None = None) -> str:
    """SHA-256 over the committed blob ids of every tracked file in the code folders (src/, scripts/, kaggle/,
    configs/, notebooks/) plus the uncommitted-edit fingerprint. Unlike the commit hash it does NOT change when only
    documentation or results are committed, so resumable runs survive docs-only commits (QA F3), while any change to
    code or configs changes it (QA F1)."""
    top = repo_toplevel(repo_root)
    # `paths` narrows the fingerprint to the code a job actually runs (D-060: sealed-set blocks depend on the
    # simulator and the generator only, not on unrelated configs or scripts)
    dirs = [d for d in (paths if paths is not None else CODE_DIRS) if (top / d).exists()]
    if not dirs:
        return hashlib.sha256(b"").hexdigest()
    h = hashlib.sha256(_git_out(["ls-files", "-s", "--", *dirs], top).encode())
    # uncommitted edits, restricted to the code folders (an uncommitted docs edit must not count; recheck)
    h.update(subprocess.run(["git", "diff", "HEAD", "--binary", "--", *dirs], cwd=top, capture_output=True,
                            check=True).stdout)
    listed = _git(["ls-files", "-z", "--others", "--exclude-standard", "--", *dirs], top).stdout
    for rel in sorted(f for f in listed.split("\0") if f):
        path = top / rel
        h.update(rel.encode())
        h.update(_sha256_file(path).encode() if path.is_file() else b"<not a regular file>")
    return h.hexdigest()


def entry_point_info(script: str | os.PathLike[str], repo_root: Path | None = None) -> dict[str, Any]:
    """Repo-relative path, SHA-256 and git status of the script that produced a result."""
    top = repo_toplevel(repo_root)
    path = Path(script).resolve()
    try:
        rel = path.relative_to(top.resolve()).as_posix()
    except ValueError:
        return {"path": str(path), "sha256": _sha256_file(path), "tracked": False, "clean": False}
    tracked = _git(["ls-files", "--error-unmatch", "--", rel], top).returncode == 0
    clean = tracked and _git(["diff", "--quiet", "HEAD", "--", rel], top).returncode == 0
    return {"path": rel, "sha256": _sha256_file(path), "tracked": tracked, "clean": clean}


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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
    entry_point: str | os.PathLike[str],
    packages: Iterable[str] = DEFAULT_PACKAGES,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Build the provenance block for one run.

    entry_point: the script producing the result; pass `__file__` from that script.
    """
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an int")
    if not dataset_version:
        raise ValueError("dataset_version must be a non-empty string")
    config = dict(config)
    entry = entry_point_info(entry_point, repo_root)
    return {
        "git_commit": git_commit(repo_root),
        "git_dirty": git_is_dirty(repo_root) or not entry["clean"],
        "entry_point": entry,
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


def type_problems(provenance: Mapping[str, Any]) -> list[str]:
    """Checks that values are real, not placeholders (catches hand-copied provenance)."""
    p = provenance
    problems: list[str] = []
    if not isinstance(p.get("git_commit"), str) or not COMMIT_RE.match(p["git_commit"]):
        problems.append("git_commit must be a 40-character hex hash")
    if not isinstance(p.get("git_dirty"), bool):
        problems.append("git_dirty must be true/false")
    seed = p.get("seed")
    if not isinstance(seed, int) or isinstance(seed, bool):
        problems.append("seed must be an int")
    if not isinstance(p.get("config"), Mapping):
        problems.append("config must be a mapping")
    elif p.get("config_sha256") != config_sha256(p["config"]):
        problems.append("config_sha256 does not match config")
    if not isinstance(p.get("dataset_version"), str) or not p["dataset_version"]:
        problems.append("dataset_version must be a non-empty string")
    entry = p.get("entry_point")
    if not isinstance(entry, Mapping) or not {"path", "sha256", "tracked", "clean"} <= set(entry):
        problems.append("entry_point must have path, sha256, tracked, clean")
    if not isinstance(p.get("packages"), Mapping):
        problems.append("packages must be a mapping")
    for key in ("python_version", "created_utc"):
        if not isinstance(p.get(key), str) or not p[key]:
            problems.append(f"{key} must be a non-empty string")
    return problems
