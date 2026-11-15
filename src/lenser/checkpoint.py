"""Resumable chunked work for long jobs (hard rule 9).

A long Kaggle job is split into named chunks (for example "train_seed0",
"eval_R1_part3"). After each chunk finishes, its result is saved as
<root>/<chunk_id>.json. If the session dies, the next run sees which chunks
are done and only computes the rest, like a bookmark in a long book.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Iterable

_CHUNK_ID = re.compile(r"^[A-Za-z0-9_.-]+$")


class ChunkCheckpoint:
    def __init__(self, root: str | os.PathLike[str]):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, chunk_id: str) -> Path:
        if not _CHUNK_ID.match(chunk_id):
            raise ValueError(f"bad chunk id {chunk_id!r} (letters, digits, _ . - only)")
        return self.root / f"{chunk_id}.json"

    def is_done(self, chunk_id: str) -> bool:
        return self._path(chunk_id).exists()

    def pending(self, chunk_ids: Iterable[str]) -> list[str]:
        return [c for c in chunk_ids if not self.is_done(c)]

    def save(self, chunk_id: str, payload: Any) -> Path:
        path = self._path(chunk_id)
        fd, tmp = tempfile.mkstemp(dir=self.root, prefix=".tmp_", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, sort_keys=True, allow_nan=False)
            os.replace(tmp, path)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
        return path

    def load(self, chunk_id: str) -> Any:
        with open(self._path(chunk_id), encoding="utf-8") as fh:
            return json.load(fh)
