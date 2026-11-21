#!/usr/bin/env python3
"""Does this environment reproduce the recorded training-image hashes? (D-080)

Renders the first `n_per_class` images of each class of each split of the source config's simulator settings
(same registered seeds as the training data) and compares each image's content hash with the hash recorded for
the same image in `recorded_hashes`. Recorded hashes are stored class by class: index c * N + i is image i of
class c, with N the split's full per-class count.

Usage: python scripts/p4_render_probe.py configs/p4_render_probe_v1.yaml results/p4/render_probe_<env>.json
Exit code 0 if every probed image matches, 1 otherwise.
"""

from __future__ import annotations

import argparse
import platform
import sys
import time
from pathlib import Path

import yaml

from lenser import provenance
from lenser.data import generate_sim_split
from lenser.results_io import read_results, write_results
from lenser.sim.deeplense_like import CLASSES, PRESETS, SimSettings

STAMPED = ("numpy", "scipy", "astropy", "lenstronomy", "pyHalo", "torch")


def compare(recorded: dict, probed: list[str], n_full: int, n_probe: int) -> dict:
    """Per-class counts of matching hashes; the first mismatching index per class."""
    out = {}
    for c, label in enumerate(CLASSES):
        rec = recorded["hashes"][c * n_full: c * n_full + n_probe]
        got = probed[c * n_probe: (c + 1) * n_probe]
        if len(rec) != n_probe or len(got) != n_probe:
            raise ValueError(f"{label}: expected {n_probe} hashes, got recorded {len(rec)}, probed {len(got)}")
        same = [a == b for a, b in zip(rec, got)]
        out[label] = {"n": n_probe, "n_match": int(sum(same)),
                      "first_mismatch_index": next((i for i, s in enumerate(same) if not s), None)}
    return out


def run(cfg: dict, repo: Path) -> dict:
    src = yaml.safe_load((repo / cfg["source_config"]).read_text())["sim"]
    rec = read_results(repo / cfg["recorded_hashes"])["results"]["splits"]
    settings = SimSettings.from_dict(src.get("overrides") or {}, base=PRESETS[src["preset"]]).to_dict()
    n_probe, splits, t0 = int(cfg["n_per_class"]), {}, time.time()
    for split in cfg["splits"]:
        spec = src["splits"][split]
        if int(rec[split]["split_id"]) != int(spec["split_id"]) or int(rec[split]["n_per_class"]) != int(spec["n_per_class"]):
            raise SystemExit(f"{split}: source config and recorded hashes disagree on split id or size")
        _, _, hashes = generate_sim_split(settings, int(src["base_seed"]), int(spec["split_id"]), n_probe,
                                          workers=int(cfg.get("workers", 1)))
        splits[split] = compare(rec[split], hashes, int(spec["n_per_class"]), n_probe)
    all_match = all(c["n_match"] == c["n"] for s in splits.values() for c in s.values())
    return {"splits": splits, "all_match": all_match, "seconds": time.time() - t0,
            "environment": {"python": platform.python_version(), "platform": platform.platform(),
                            "packages": provenance.package_versions(STAMPED)}}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    cfg = yaml.safe_load((repo / args.config).read_text())
    prov = provenance.collect(seed=0, config=cfg, dataset_version=f"probe of {cfg['recorded_hashes']}",
                              entry_point=Path(__file__), repo_root=repo,
                              packages=(*provenance.DEFAULT_PACKAGES, "scipy", "astropy"))
    res = run(cfg, repo)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    for split, s in res["splits"].items():
        print(split, {k: f"{v['n_match']}/{v['n']}" for k, v in s.items()})
    print("ALL MATCH" if res["all_match"] else "MISMATCH", res["environment"])
    return 0 if res["all_match"] else 1


if __name__ == "__main__":
    sys.exit(main())
