"""Content hashes and overlap checks between data splits (hard rule 4).

A content hash (SHA-256) is a fingerprint of the exact bytes of an image or
file: identical content always gives the identical hash, and any change gives
a different one. If the same image appears in both train and test, their
hashes collide and assert_disjoint() raises.

Limitation: this catches EXACT duplicates only. Near-duplicates (same lens
with one pixel changed) are prevented by generating splits from disjoint
seeds and source-galaxy IDs; assert_disjoint() is also used on those ID lists.
"""

from __future__ import annotations

import hashlib
import os
from itertools import combinations
from typing import Iterable, Mapping

import numpy as np


class LeakageError(AssertionError):
    """Raised when two splits share an item."""


def array_sha256(arr: np.ndarray) -> str:
    """Hash of an array's dtype, shape and values (memory layout does not matter)."""
    a = np.ascontiguousarray(arr)
    h = hashlib.sha256()
    h.update(str(a.dtype).encode("ascii"))
    h.update(repr(a.shape).encode("ascii"))
    h.update(a.tobytes())
    return h.hexdigest()


def file_sha256(path: str | os.PathLike[str], chunk_size: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk_size), b""):
            h.update(block)
    return h.hexdigest()


def find_overlap(splits: Mapping[str, Iterable[str]]) -> dict[tuple[str, str], set[str]]:
    """For every pair of splits, the set of items they share (only non-empty pairs)."""
    sets = {name: set(items) for name, items in splits.items()}
    overlap: dict[tuple[str, str], set[str]] = {}
    for a, b in combinations(sorted(sets), 2):
        common = sets[a] & sets[b]
        if common:
            overlap[(a, b)] = common
    return overlap


def assert_disjoint(splits: Mapping[str, Iterable[str]], max_examples: int = 5) -> None:
    overlap = find_overlap(splits)
    if overlap:
        lines = [
            f"{a} & {b}: {len(c)} shared, e.g. {sorted(c)[:max_examples]}"
            for (a, b), c in overlap.items()
        ]
        raise LeakageError("splits overlap:\n" + "\n".join(lines))
