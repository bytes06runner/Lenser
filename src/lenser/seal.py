"""Sealed test sets and frozen models (hard rules 2 and 3).

Idea in plain words: a sealed test set is an exam paper in a sealed envelope.
The envelope may only be opened when
  (a) the marking scheme (pre-registration) was committed and git-tagged `prereg-v1`;
  (b) the students (models) were frozen and tagged `models-frozen-v1` on a LATER commit;
  (c) the models on disk are byte-for-byte the ones recorded at the freeze tag;
  (d) the exam paper has not been altered: its files match SEAL.json, and SEAL.json
      itself matches the copy committed at the pre-registration tag.

Because SEAL.json is committed (the data files are not), re-sealing a tampered set
does not help: the on-disk SEAL.json would no longer match the tagged one.

Evaluation code must call `open_sealed_set()` before reading sealed data, and load
models only through `frozen_model_path()`.

Files involved:
  data/sealed/<set>/SEAL.json    {"set_name": ..., "files": {"relpath": sha256, ...}}  (committed)
  models/FROZEN_MANIFEST.json    {"models": {"models/<file>": sha256, ...}}             (committed)
Both are read from the git tag, not from the working tree.

Ignored inside sealed folders: macOS Finder metadata files named `.DS_Store`.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path, PurePosixPath
from typing import Any

from lenser.hashing import file_sha256

DEFAULT_PREREG_TAG = "prereg-v1"
DEFAULT_FROZEN_TAG = "models-frozen-v1"
FROZEN_MANIFEST = "models/FROZEN_MANIFEST.json"
SEAL_FILE = "SEAL.json"
IGNORED_NAMES = {".DS_Store"}


class SealError(PermissionError):
    """Raised when a sealed set may not be opened."""


def _git(args: list[str], repo_root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=repo_root, capture_output=True, text=True)


def _ref(tag: str) -> str:
    """Full ref name. A bare name like "prereg-v1" could be shadowed by refs/prereg-v1
    or a branch of the same name, so tags are always addressed as refs/tags/<tag>."""
    return f"refs/tags/{tag}"


def _commit_of(ref: str, repo_root: Path) -> str:
    """Commit a FULL ref name points at, or "" if that exact ref does not exist.

    `git show-ref --verify` looks up the exact name only (no guessing), so a branch
    such as refs/heads/refs/tags/prereg-v1 cannot stand in for the real tag.
    """
    shown = _git(["show-ref", "--verify", "--hash", ref], repo_root)
    if shown.returncode != 0 or not shown.stdout.strip():
        return ""
    obj = shown.stdout.strip().splitlines()[0]
    out = _git(["rev-parse", "-q", "--verify", f"{obj}^{{commit}}"], repo_root)  # peels annotated tags
    return out.stdout.strip() if out.returncode == 0 else ""


def tag_exists(tag: str, repo_root: Path) -> bool:
    return bool(_commit_of(_ref(tag), repo_root))


def is_ancestor(older: str, newer: str, repo_root: Path) -> bool:
    """True if commit `older` is `newer` or one of its ancestors."""
    return _git(["merge-base", "--is-ancestor", older, newer], repo_root).returncode == 0


def _hash_dir(set_dir: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    for p in sorted(set_dir.rglob("*")):
        if not p.is_file() or p.name in IGNORED_NAMES:
            continue
        rel = p.relative_to(set_dir).as_posix()
        if rel == SEAL_FILE:  # only the top-level seal is excluded
            continue
        files[rel] = file_sha256(p)
    return files


def _parse_seal(text: str, where: str) -> dict[str, Any]:
    try:
        seal = json.loads(text)
    except json.JSONDecodeError as exc:
        raise SealError(f"{where}: not valid JSON ({exc})") from None
    if not isinstance(seal, dict) or not isinstance(seal.get("files"), dict) or not seal["files"]:
        raise SealError(f"{where}: must be an object with a non-empty 'files' mapping")
    return seal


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
    """Files on disk match the on-disk SEAL.json (does not consult git)."""
    set_dir = Path(set_dir)
    seal_path = set_dir / SEAL_FILE
    if not seal_path.exists():
        raise SealError(f"no {SEAL_FILE} in {set_dir}")
    seal = _parse_seal(seal_path.read_text(), str(seal_path))
    actual = _hash_dir(set_dir)
    expected = seal["files"]
    if actual != expected:
        changed = sorted(k for k in expected.keys() & actual.keys() if expected[k] != actual[k])
        missing = sorted(expected.keys() - actual.keys())
        extra = sorted(actual.keys() - expected.keys())
        raise SealError(f"seal broken: changed={changed} missing={missing} extra={extra}")
    return seal


def verify_seal_against_tag(set_dir: str | os.PathLike[str], repo_root: str | os.PathLike[str], tag: str) -> None:
    """The on-disk SEAL.json is identical to the one committed at `tag`."""
    root = Path(repo_root).resolve()
    seal_path = (Path(set_dir) / SEAL_FILE).resolve()
    try:
        rel = seal_path.relative_to(root).as_posix()
    except ValueError:
        raise SealError(f"{seal_path} is outside the repository; sealed sets live in data/sealed/") from None
    commit = _commit_of(_ref(tag), root)
    shown = _git(["show", f"{commit}:{rel}"], root) if commit else None
    if shown is None or shown.returncode != 0:
        raise SealError(f"{rel} was not committed at tag {tag!r}")
    if _parse_seal(shown.stdout, f"{tag}:{rel}") != _parse_seal(seal_path.read_text(), rel):
        raise SealError(f"{rel} differs from the copy committed at {tag!r} (re-sealed after the tag?)")


def _check_manifest_path(rel: str) -> None:
    p = PurePosixPath(rel)
    if p.is_absolute() or ".." in p.parts or not p.parts or p.parts[0] != "models":
        raise SealError(f"manifest path {rel!r} must be a relative path inside models/")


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
    prereg, frozen = _commit_of(_ref(prereg_tag), root), _commit_of(_ref(frozen_tag), root)
    if prereg == frozen:
        raise SealError(f"{prereg_tag!r} and {frozen_tag!r} are the same commit; the freeze must come after")
    if not is_ancestor(prereg, frozen, root):
        raise SealError(f"{prereg_tag!r} is not an ancestor of {frozen_tag!r}: freeze came before pre-registration")
    if not is_ancestor(frozen, "HEAD", root):
        raise SealError(f"{frozen_tag!r} is not an ancestor of HEAD")

    shown = _git(["show", f"{frozen}:{FROZEN_MANIFEST}"], root)
    if shown.returncode != 0:
        raise SealError(f"{FROZEN_MANIFEST} not found at tag {frozen_tag!r}")
    try:
        models = json.loads(shown.stdout)["models"]
    except (json.JSONDecodeError, KeyError, TypeError):
        raise SealError(f"{FROZEN_MANIFEST} at {frozen_tag!r} is malformed") from None
    if not isinstance(models, dict) or not models:
        raise SealError("frozen manifest lists no models")
    for rel, expected in models.items():
        _check_manifest_path(rel)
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
    verify_seal_against_tag(set_dir, repo_root, prereg_tag)
    return {"seal": seal, "frozen_models": models, "frozen_tag": frozen_tag, "prereg_tag": prereg_tag}


def frozen_model_path(rel: str, opened: dict[str, Any], repo_root: str | os.PathLike[str]) -> Path:
    """The only way evaluation code should get a model file: listed in the manifest and re-hashed now."""
    models = opened["frozen_models"]
    if rel not in models:
        raise SealError(f"{rel!r} is not in the frozen manifest")
    _check_manifest_path(rel)
    path = Path(repo_root) / rel
    if file_sha256(path) != models[rel]:
        raise SealError(f"model file differs from frozen manifest: {rel}")
    return path


# ------------------------------------------------------------------ models of fixes 3 and 4 (amendment A5)

DEFAULT_FIXES_TAG = "fixes-frozen-v1"
FIXES_MANIFEST = "models/FIXES_MANIFEST.json"


def require_fix_models(
    repo_root: str | os.PathLike[str],
    fixes_tag: str = DEFAULT_FIXES_TAG,
    frozen_tag: str = DEFAULT_FROZEN_TAG,
    prereg_tag: str = DEFAULT_PREREG_TAG,
) -> dict[str, str]:
    """A5: the models of fixes 3 and 4 may see a sealed set only if (a)-(c) hold for the 15 final models AND
    `fixes-frozen-v1` sits on a commit strictly after `models-frozen-v1`, is an ancestor of HEAD, and every file in
    FIXES_MANIFEST.json (read from that tag) is on disk with that hash. Returns the fix manifest {path: sha256}."""
    root = Path(repo_root)
    require_frozen_models(root, frozen_tag, prereg_tag)
    if not tag_exists(fixes_tag, root):
        raise SealError(f"fix-model tag {fixes_tag!r} does not exist")
    frozen, fixes = _commit_of(_ref(frozen_tag), root), _commit_of(_ref(fixes_tag), root)
    if frozen == fixes or not is_ancestor(frozen, fixes, root):
        raise SealError(f"{fixes_tag!r} must sit on a commit strictly after {frozen_tag!r}")
    if not is_ancestor(fixes, "HEAD", root):
        raise SealError(f"{fixes_tag!r} is not an ancestor of HEAD")
    shown = _git(["show", f"{fixes}:{FIXES_MANIFEST}"], root)
    if shown.returncode != 0:
        raise SealError(f"{FIXES_MANIFEST} not found at tag {fixes_tag!r}")
    try:
        models = json.loads(shown.stdout)["models"]
    except (json.JSONDecodeError, KeyError, TypeError):
        raise SealError(f"{FIXES_MANIFEST} at {fixes_tag!r} is malformed") from None
    if not isinstance(models, dict) or not models:
        raise SealError("fix manifest lists no models")
    for rel, expected in models.items():
        _check_manifest_path(rel)
        path = root / rel
        if not path.is_file() or file_sha256(path) != expected:
            raise SealError(f"fix model missing or differs from the fix manifest: {rel}")
    return models


def open_sealed_set_for_fixes(set_dir: str | os.PathLike[str], repo_root: str | os.PathLike[str]) -> dict[str, Any]:
    """open_sealed_set plus the A5 checks of the fix models."""
    opened = open_sealed_set(set_dir, repo_root)
    opened["fix_models"] = require_fix_models(repo_root)
    return opened


def fix_model_path(rel: str, opened: dict[str, Any], repo_root: str | os.PathLike[str]) -> Path:
    """The only way evaluation code should get a fix-3/4 model file: listed in the fix manifest, re-hashed now."""
    models = opened.get("fix_models")
    if models is None:
        raise SealError("open the set with open_sealed_set_for_fixes first")
    if rel not in models:
        raise SealError(f"{rel!r} is not in the fix manifest")
    _check_manifest_path(rel)
    path = Path(repo_root) / rel
    if file_sha256(path) != models[rel]:
        raise SealError(f"model file differs from the fix manifest: {rel}")
    return path


# ------------------------------------------------------------------ stage 2 (docs/preregistration_v2_draft.md §6; D-138)

PREREG_V2_TAG = "prereg-v2"
FROZEN_V2_TAG = "models-frozen-v2"
FROZEN_V2_MANIFEST = "models/FROZEN_MANIFEST_v2.json"


def _manifest_at(tag: str, manifest: str, root: Path) -> dict[str, str]:
    shown = _git(["show", f"{_commit_of(_ref(tag), root)}:{manifest}"], root)
    if shown.returncode != 0:
        raise SealError(f"{manifest} not found at tag {tag!r}")
    try:
        models = json.loads(shown.stdout)["models"]
    except (json.JSONDecodeError, KeyError, TypeError):
        raise SealError(f"{manifest} at {tag!r} is malformed") from None
    if not isinstance(models, dict) or not models:
        raise SealError(f"{manifest} lists no models")
    for rel, expected in models.items():
        _check_manifest_path(rel)
        path = root / rel
        if not path.is_file() or file_sha256(path) != expected:
            raise SealError(f"model missing or differs from {manifest}: {rel}")
    return models


def require_stage2(repo_root: str | os.PathLike[str]) -> dict[str, dict[str, str]]:
    """Stage-2 order of events: the stage-1 chain holds (prereg-v1 < models-frozen-v1); `prereg-v2` sits on a commit
    strictly after `models-frozen-v1`; `models-frozen-v2` sits strictly after `prereg-v2`; both are ancestors of HEAD;
    every model of both manifests is on disk as recorded at its tag. Returns {"stage1": ..., "stage2": ...}."""
    root = Path(repo_root)
    stage1 = require_frozen_models(root)
    for t in (PREREG_V2_TAG, FROZEN_V2_TAG):
        if not tag_exists(t, root):
            raise SealError(f"tag {t!r} does not exist")
    f1, p2, f2 = (_commit_of(_ref(t), root) for t in (DEFAULT_FROZEN_TAG, PREREG_V2_TAG, FROZEN_V2_TAG))
    if f1 == p2 or not is_ancestor(f1, p2, root):
        raise SealError(f"{PREREG_V2_TAG!r} must sit on a commit strictly after {DEFAULT_FROZEN_TAG!r}")
    if p2 == f2 or not is_ancestor(p2, f2, root):
        raise SealError(f"{FROZEN_V2_TAG!r} must sit on a commit strictly after {PREREG_V2_TAG!r}")
    if not is_ancestor(f2, "HEAD", root):
        raise SealError(f"{FROZEN_V2_TAG!r} is not an ancestor of HEAD")
    return {"stage1": stage1, "stage2": _manifest_at(FROZEN_V2_TAG, FROZEN_V2_MANIFEST, root)}


def open_sealed_set_stage2(set_dir: str | os.PathLike[str], repo_root: str | os.PathLike[str]) -> dict[str, Any]:
    """Gatekeeper for stage-2 evaluation: require_stage2, then the set's files match its SEAL.json and SEAL.json
    matches the copy committed at `prereg-v2`. `frozen_models` holds the stage-1 manifest (so frozen_model_path works
    for them), `stage2_models` the stage-2 one."""
    models = require_stage2(repo_root)
    seal = verify_seal(set_dir)
    verify_seal_against_tag(set_dir, repo_root, PREREG_V2_TAG)
    return {"seal": seal, "frozen_models": models["stage1"], "stage2_models": models["stage2"],
            "frozen_tag": DEFAULT_FROZEN_TAG, "prereg_tag": PREREG_V2_TAG}


def stage2_model_path(rel: str, opened: dict[str, Any], repo_root: str | os.PathLike[str]) -> Path:
    """The only way stage-2 evaluation code should get a stage-2 model file (M5, K1, K2)."""
    models = opened.get("stage2_models")
    if models is None:
        raise SealError("open the set with open_sealed_set_stage2 first")
    if rel not in models:
        raise SealError(f"{rel!r} is not in the stage-2 manifest")
    _check_manifest_path(rel)
    path = Path(repo_root) / rel
    if file_sha256(path) != models[rel]:
        raise SealError(f"model file differs from the stage-2 manifest: {rel}")
    return path
