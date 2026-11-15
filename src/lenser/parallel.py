"""Helpers for running simulator work in parallel worker processes.

`prewarm_caches()` must be called in the PARENT process before a process pool starts. colossus (a pyHalo
dependency) creates its cache folders with os.makedirs without exist_ok; when several workers start at the same
time, all but one fail with FileExistsError (this crashed the first pyHalo Kaggle run, D-045). Creating the folders
once in the parent removes the race. The folder names are discovered from the installed colossus source (every
`StorageUser('<name>'` it contains), so a colossus update cannot silently add an uncovered one. No-op without colossus.
"""

from __future__ import annotations

import re
from pathlib import Path

_STORAGE_USER = re.compile(r"StorageUser\(\s*['\"]([^'\"]+)['\"]")


def colossus_cache_modules() -> list[str]:
    try:
        import colossus
    except ImportError:
        return []
    names = set()
    for path in Path(colossus.__file__).parent.rglob("*.py"):
        names.update(_STORAGE_USER.findall(path.read_text(encoding="utf-8", errors="replace")))
    return sorted(names)


def prewarm_caches() -> list[str]:
    try:
        from colossus.utils import storage
    except ImportError:
        return []
    made = []
    for module in colossus_cache_modules():
        try:
            made.append(storage.getCacheDir(module=module))
        except FileExistsError:  # created concurrently by someone else: fine
            pass
    return made
