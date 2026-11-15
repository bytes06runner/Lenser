"""Sealed test sets and frozen models (hard rules 2 and 3).

Idea in plain words: a sealed test set is an exam paper in a sealed envelope.
The envelope may only be opened when
  (a) the marking scheme (pre-registration) was committed and git-tagged, and
  (b) the students (models) were frozen and git-tagged AFTER that, and
  (c) the models on disk are byte-for-byte the ones recorded at the freeze tag, and
  (d) the exam paper itself has not been altered since sealing.

Evaluation code must call `open_sealed_set()` before reading any sealed data.

Files involved:
  <set_dir>/SEAL.json            {"set_name": ..., "files": {"relpath": sha256, ...}}
  models/FROZEN_MANIFEST.json    {"models": {"repo-relative path": sha256, ...}}
                                 read from the frozen tag, not from the working tree.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

from lenser.hashing import file_sha256

DEFAULT_PREREG_TAG = "prereg-v1"
DEFAULT_FROZEN_TAG = "models-frozen-v1"
FROZEN_MANIFEST = "models/FROZEN_MANIFEST.json"
SEAL_FILE = "SEAL.json"


class SealError(PermissionError):
    """Raised when a sealed set may not be opened."""


def _git(args: list[str], repo_root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=repo_root, capture_output=True, text=True)


def tag_exists(tag: str, repo_root: Path) -> bool:
    return _git(["rev-parse", "-q", "--verify", f"refs/tags/{tag}"], repo_root).returncode == 0


def is_ancestor(older: str, newer: str, repo_root: Path) -> bool:
    """True if commit `older` is `newer` or one of its ancestors."""
    return _git(["merge-base", "--is-ancestor", older, newer], repo_root).returncode == 0


def _hash_dir(set_dir: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    for p in sorted(set_dir.rglob("*")):
        if p.is_file() and p.name != SEAL_FILE:
            files[p.relative_to(set_dir).as_posix()] = file_sha256(p)
    return files


def write_seal(set_dir: str | os.PathLike[str], set_name: str) -> Path:
    set_dir = Path(set_dir)
    files = _hash_dir(set_dir)
    if not files:
        raise SealError(f"nothing to seal in {set_dir}")
    out = set_dir / SEAL_FILE
    if out.exists():
        raise SealError(f"{out} already exists; a set is sealed once")
    out.write_text(json.dumps({"set_name": set_name, "files": files}, indent=2, sort_keys=True) + "\n")
    return out


def verify_seal(set_dir: str | os.PathLike[str]) -> dict[str, Any]:
    set_dir = Path(set_dir)
    seal_path = set_dir / SEAL_FILE
    if not seal_path.exists():
        raise SealError(f"no {SEAL_FILE} in {set_dir}")
    seal = json.loads(seal_path.read_text())
    actual = _hash_dir(set_dir)
    expected = seal["files"]
    if actual != expected:
        changed = sorted(k for k in expected.keys() & actual.keys() if expected[k] != actual[k])
        missing = sorted(expected.keys() - actual.keys())
        extra = sorted(actual.keys() - expected.keys())
        raise SealError(f"seal broken: changed={changed} missing={missing} extra={extra}")
    return seal


def require_frozen_models(
    repo_root: str | os.PathLike[str],
    frozen_tag: str = DEFAULT_FROZEN_TAG,
    prereg_tag: str = DEFAULT_PREREG_TAG,
) -> dict[str, str]:
    """Check conditions (a)-(c). Returns the frozen model manifest {path: sha256}."""
    root = Path(repo_root)
    if not tag_exists(prereg_tag, root):
        raise SealError(f"pre-registration tag {prereg_tag!r} does not exist")
    if not tag_exists(frozen_tag, root):
        raise SealError(f"frozen-model tag {frozen_tag!r} does not exist")
    if not is_ancestor(prereg_tag, frozen_tag, root):
        raise SealError(f"{prereg_tag!r} is not an ancestor of {frozen_tag!r}: freeze came before pre-registration")
    if not is_ancestor(frozen_tag, "HEAD", root):
        raise SealError(f"{frozen_tag!r} is not an ancestor of HEAD")

    shown = _git(["show", f"{frozen_tag}:{FROZEN_MANIFEST}"], root)
    if shown.returncode != 0:
        raise SealError(f"{FROZEN_MANIFEST} not found at tag {frozen_tag!r}")
    models: dict[str, str] = json.loads(shown.stdout)["models"]
    if not models:
        raise SealError("frozen manifest lists no models")
    for rel, expected in models.items():
        path = root / rel
        if not path.is_file():
            raise SealError(f"frozen model missing on disk: {rel}")
        if file_sha256(path) != expected:
            raise SealError(f"model file differs from frozen manifest: {rel}")
    return models


def open_sealed_set(
    set_dir: str | os.PathLike[str],
    repo_root: str | os.PathLike[str],
    frozen_tag: str = DEFAULT_FROZEN_TAG,
    prereg_tag: str = DEFAULT_PREREG_TAG,
) -> dict[str, Any]:
    """Gatekeeper for evaluation code. Raises SealError unless (a)-(d) all hold."""
    models = require_frozen_models(repo_root, frozen_tag, prereg_tag)
    seal = verify_seal(set_dir)
    return {"seal": seal, "frozen_models": models, "frozen_tag": frozen_tag, "prereg_tag": prereg_tag}
