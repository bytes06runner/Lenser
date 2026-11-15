"""Resumable chunked work for long jobs (hard rule 9).

A long Kaggle job is split into named chunks (for example "train_seed0",
"eval_R1_part3"). After each chunk finishes, its result is saved as
<root>/<chunk_id>.json together with a *stamp*: the config hash, seed, commit,
uncommitted-edits fingerprint and dataset version that produced it. If the session dies, the next run sees which chunks are done
and only computes the rest, like a bookmark in a long book.

A chunk saved under a different stamp (config, seed, code or data changed) is never
reused: `is_done` raises StaleCheckpointError, so old pieces cannot silently mix
with new settings. Use a fresh output folder after changing anything.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Iterable, Mapping

_CHUNK_ID = re.compile(r"^[A-Za-z0-9_.-]+$")


class StaleCheckpointError(RuntimeError):
    """A saved chunk was produced with a different config, seed, commit, code state or dataset version."""


def make_stamp(
    *, config_sha256: str, seed: int, git_commit: str, worktree: str, dataset_version: str
) -> dict[str, Any]:
    """Everything that, if changed, makes an old chunk invalid.

    worktree: provenance.worktree_fingerprint() ("clean" or a hash of uncommitted edits),
    so chunks computed with uncommitted code are never reused by a clean run.
    """
    return {
        "config_sha256": config_sha256,
        "seed": seed,
        "git_commit": git_commit,
        "worktree": worktree,
        "dataset_version": dataset_version,
    }


def read_stamp(path: str | os.PathLike[str]) -> Any:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh).get("stamp")


class ChunkCheckpoint:
    def __init__(self, root: str | os.PathLike[str], stamp: Mapping[str, Any]):
        self.root = Path(root)
        self.stamp = dict(stamp)
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, chunk_id: str) -> Path:
        if not _CHUNK_ID.match(chunk_id):
            raise ValueError(f"bad chunk id {chunk_id!r} (letters, digits, _ . - only)")
        return self.root / f"{chunk_id}.json"

    def is_done(self, chunk_id: str) -> bool:
        path = self._path(chunk_id)
        if not path.exists():
            return False
        if read_stamp(path) != self.stamp:
            raise StaleCheckpointError(
                f"{path} was saved with a different config/seed/commit/code state/dataset version; use a new output folder"
            )
        return True

    def pending(self, chunk_ids: Iterable[str]) -> list[str]:
        return [c for c in chunk_ids if not self.is_done(c)]

    def save(self, chunk_id: str, payload: Any) -> Path:
        path = self._path(chunk_id)
        fd, tmp = tempfile.mkstemp(dir=self.root, prefix=".tmp_", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump({"stamp": self.stamp, "payload": payload}, fh, sort_keys=True, allow_nan=False)
            os.replace(tmp, path)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
        return path

    def load(self, chunk_id: str) -> Any:
        if not self.is_done(chunk_id):
            raise FileNotFoundError(chunk_id)
        with open(self._path(chunk_id), encoding="utf-8") as fh:
            return json.load(fh)["payload"]
