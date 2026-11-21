"""The split registry: every (base_seed, split_id) used to generate data (audit P2 F2, D-026, D-027).

`configs/split_registry.yaml` is append-only. Rules are in `check_registry`. Both data generators
(scripts/p2_generate.py and lenser.baselines) call `check_config_against_registry` before making any image,
so a test or shift set can never reuse the random streams of training or validation images.
"""

from __future__ import annotations

from pathlib import Path

import yaml

REGISTRY = Path(__file__).resolve().parents[2] / "configs" / "split_registry.yaml"
ROLES = {"train", "val", "test", "sanity"}


def _strict_int(value, what: str) -> int:
    """Seeds and split ids must be real ints: 1.7 or "1" must not silently match 1."""
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise SystemExit(f"{what} must be a non-negative int, got {value!r}")
    return value


def check_registry(entries: list[dict]) -> None:
    """Rules (audit P2 F2 and re-check D1-D4):
    - every entry has int base_seed/split_id, a known role, and a unique (dataset, split);
    - role must equal the split name when the split is called train, val or test (or be 'sanity',
      used for throwaway checks; a sanity entry can never anchor a pairing);
    - an entry with `pairs_with` must be role test, point to an existing role-test entry with the SAME
      (base_seed, split_id); every other (base_seed, split_id) appears exactly once.
    """
    names: dict[tuple[str, str], dict] = {}
    by_key: dict[tuple[int, int], list[dict]] = {}
    for e in entries:
        key = (_strict_int(e.get("base_seed"), "base_seed"), _strict_int(e.get("split_id"), "split_id"))
        if e.get("role") not in ROLES:
            raise SystemExit(f"registry entry {e} has an unknown role")
        if e["split"] in ("train", "val", "test") and e["role"] not in (e["split"], "sanity"):
            raise SystemExit(f"registry entry {e}: role must be {e['split']!r} (or 'sanity', which can never anchor a pairing)")
        name = (e["dataset"], e["split"])
        if name in names:
            raise SystemExit(f"{name[0]}/{name[1]} is registered twice")
        names[name] = e
        by_key.setdefault(key, []).append(e)
    for e in entries:
        if "pairs_with" not in e:
            continue
        target = names.get(tuple(str(e["pairs_with"]).split("/", 1)))
        if (e["role"] != "test" or target is None or "pairs_with" in target or target["role"] != "test"
                or (target["base_seed"], target["split_id"]) != (e["base_seed"], e["split_id"])):
            raise SystemExit(f"invalid pairing {e}: must be a test split with the same (base_seed, split_id) "
                             f"as an existing, unpaired test split")
    for key, group in by_key.items():
        anchors = [e for e in group if "pairs_with" not in e]
        if len(anchors) != 1:
            raise SystemExit(f"(base_seed, split_id) = {key} is reused outside a declared pairing with a test split: {group}")


def check_config_against_registry(cfg: dict, entries: list[dict]) -> None:
    check_registry(entries)
    seed = _strict_int(cfg.get("base_seed"), "base_seed")
    for split, spec in cfg["splits"].items():
        sid = _strict_int(spec.get("split_id"), "split_id")
        match = [e for e in entries if e["dataset"] == cfg["name"] and e["split"] == split
                 and e["base_seed"] == seed and e["split_id"] == sid]
        if not match:
            raise SystemExit(f"{cfg['name']}/{split} (base_seed {seed}, split_id {sid}) is not in "
                             f"{REGISTRY.name}; register it first (append-only)")


def load_registry() -> list[dict]:
    return yaml.safe_load(REGISTRY.read_text())["entries"]




SEALED_PAIRING_PREFIX = "p4_ladder_"   # datasets whose test splits are the sealed shift ladder (pre-registration §3)


def require_prereg_tag_for_sealed(cfg: dict, repo_root: Path, entries: list[dict] | None = None) -> None:
    """Refuse a run on the SEALED ladder lenses before the pre-registration tag exists (rule 2).

    A run uses the sealed lenses if its pairing text names a p4_ladder_* split (any case) or if its
    (base_seed, split_id) is the random stream of a sealed test split in the registry: the stream, not the text,
    decides which lenses are rendered (re-audit 2026-11-21 M2, re-check row 18). Used by every script that
    re-renders lenses from seeds (information limits, oracle S/N; D-085 check L-7). Design runs are unaffected."""
    import subprocess

    entries = load_registry() if entries is None else entries
    sealed_streams = {(int(e["base_seed"]), int(e["split_id"])) for e in entries
                      if str(e["dataset"]).lower().startswith(SEALED_PAIRING_PREFIX) and e["role"] == "test"}
    pairs_with = str(cfg.get("pairs_with", "")).strip()
    try:
        stream = (int(cfg.get("base_seed", -1)), int(cfg.get("split_id", -1)))
    except (TypeError, ValueError):
        stream = None
    if not (pairs_with.lower().startswith(SEALED_PAIRING_PREFIX) or stream in sealed_streams):
        return
    tag = subprocess.run(["git", "-C", str(repo_root), "rev-parse", "-q", "--verify", "refs/tags/prereg-v1"],
                         capture_output=True, text=True)
    if tag.returncode != 0:
        raise SystemExit(f"{cfg.get('name')}: uses the sealed lenses (pairs_with={pairs_with!r}, stream={stream}); "
                         "runs only after the prereg-v1 tag exists (rule 2)")
