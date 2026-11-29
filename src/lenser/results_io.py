"""The only sanctioned way to write and read a results JSON (hard rules 1 and 7).

A results file looks like:

    {
      "schema": "lenser.results/v1",
      "provenance": {...see provenance.REQUIRED_KEYS...},
      "results": {...numbers produced by the script...},
      "macros": {"AccRZeroResnet": {"value": 0.9342, "fmt": ".3f"}, ...}   # optional
    }

Only the optional "macros" block can reach the paper, via scripts/make_macros.py.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Mapping

from lenser.provenance import missing_keys, type_problems

SCHEMA = "lenser.results/v1"


class ResultsError(ValueError):
    """Raised when a results payload breaks the project's rules."""


def _validate(doc: Mapping[str, Any]) -> None:
    if doc.get("schema") != SCHEMA:
        raise ResultsError(f"schema must be {SCHEMA!r}, got {doc.get('schema')!r}")
    prov = doc.get("provenance")
    if not isinstance(prov, Mapping):
        raise ResultsError("missing provenance block")
    missing = missing_keys(prov)
    if missing:
        raise ResultsError(f"provenance is missing keys: {missing}")
    bad = type_problems(prov)
    if bad:
        raise ResultsError(f"provenance values are invalid: {bad}")
    if prov["git_dirty"] is False and not prov["entry_point"]["clean"]:
        raise ResultsError("entry_point is not committed but git_dirty is false")
    if not isinstance(doc.get("results"), Mapping):
        raise ResultsError("missing results block")
    macros = doc.get("macros", {})
    if not isinstance(macros, Mapping):
        raise ResultsError("macros must be a mapping")


def _plain(o: Any) -> Any:
    """json.dumps fallback: a numpy scalar (numpy.bool, numpy.float64, numpy.int64, ...) becomes the same plain
    Python value (D-154). Anything else is refused as before. A NaN still fails, because allow_nan=False."""
    if type(o).__module__ == "numpy" and hasattr(o, "item") and getattr(o, "ndim", None) == 0:
        return o.item()
    raise TypeError(f"Object of type {type(o).__name__} is not JSON serializable")


def write_results(
    path: str | os.PathLike[str],
    *,
    results: Mapping[str, Any],
    provenance: Mapping[str, Any],
    macros: Mapping[str, Any] | None = None,
    allow_dirty: bool = False,
) -> Path:
    """Validate and atomically write a results file.

    Refuses to write if the git tree was dirty when provenance was collected,
    unless allow_dirty=True (for debugging). Dirty results are still marked
    git_dirty=true and make_macros.py will refuse to put them in the paper.
    """
    doc: dict[str, Any] = {
        "schema": SCHEMA,
        "provenance": dict(provenance),
        "results": dict(results),
    }
    if macros:
        doc["macros"] = dict(macros)
    _validate(doc)
    if doc["provenance"]["git_dirty"] and not allow_dirty:
        raise ResultsError(
            "working tree has uncommitted changes; commit first "
            "(or pass allow_dirty=True for a throwaway debug run)"
        )

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(doc, indent=2, sort_keys=True, allow_nan=False, default=_plain) + "\n"
    # Write to a temp file in the same folder, then rename: a crash can never
    # leave a half-written results file behind.
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp_", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return path


def read_results(path: str | os.PathLike[str]) -> dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    _validate(doc)
    return doc
