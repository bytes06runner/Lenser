#!/usr/bin/env python3
"""Stage 2 leakage check (docs/preregistration_v2_draft.md §2; rule 4; D-142): before the prereg-v2 tag, every stage-2
set is compared with every other set used anywhere in the project, by content hash and by real-galaxy id.

Groups (images within one group may repeat by design, e.g. the rungs of one ladder re-render the same lenses and
share the classes a rung does not change):
- stage 1: the final training and validation splits, the fix data (augmented train/val, DANN target, val_shift), the
  v1 sealed ladder (all rungs);
- stage 2: M5 train, M5 val, the fresh val_shift, each K1 family's train and val, K2 train, val and test, the v2 sealed
  ladder (all rungs).
Content hashes: every pair of groups must be disjoint (lenser.hashing.assert_disjoint).
Galaxy ids: the v2 test galaxies (COSMOS bucket 8) must not occur in any training or validation set (K1's real-galaxy
sets, the DANN target) nor in the v1 test galaxies (bucket 9); K1's galaxies must not occur in any test set.

Every record is read as committed; the sealed ladders' hashes come from their block sidecars (after each set's seal
is verified).

Usage: python scripts/p6_stage2_leakage.py results/p6/stage2_leakage_v1.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RECORDS_STAGE1 = {"final": "results/p4/final_data_hashes_v1.json", "fix": "results/p4/fix_data_hashes_v1.json"}
RECORDS_STAGE2 = ["results/p6/stage2_data_mac_hashes_v1.json", "results/p6/stage2_data_val_shift_v1.json",
                  "results/p6/stage2_data_k2_v1.json", "results/p6/stage2_data_k1_real_v1.json"]
DANN_RENDER = "results/p6/fix_data_render_v1.json"


def ladder_hashes_and_galaxies(repo: Path, prefix: str) -> tuple[set, set, int]:
    from lenser.seal import verify_seal

    hashes, gal, n = set(), set(), 0
    for d in sorted((repo / "data/sealed").glob(f"{prefix}__*")):
        verify_seal(d)
        n += 1
        for b in sorted(d.glob("block_*.json")):
            doc = json.loads(b.read_text())
            hashes.update(doc["hashes"])
            gal.update(int(m["source_galaxy"]) for m in doc["meta"] if "source_galaxy" in m)
    return hashes, gal, n


def run(repo: Path, log=print) -> dict:
    from lenser.hashing import assert_disjoint
    from lenser.results_io import read_results

    groups, galaxies = {}, {}
    rec = read_results(repo / RECORDS_STAGE1["final"])["results"]["splits"]
    for k, v in rec.items():
        groups[f"stage1_final_{k}"] = set(v["hashes"])
    fix = read_results(repo / RECORDS_STAGE1["fix"])["results"]["splits"]
    vs = set()
    for k, v in fix.items():
        if k.startswith("val_shift__"):
            vs.update(v["hashes"])
        elif k in ("aug_train", "aug_val"):
            # fix 3 re-renders the SAME final lenses with per-image conditions; images whose drawn conditions equal
            # R0's are identical to the final ones by design, so they belong to the same group
            groups[f"stage1_final_{k[4:]}"].update(v["hashes"])
        else:
            groups[f"stage1_fix_{k}"] = set(v["hashes"])
    groups["stage1_fix_val_shift"] = vs
    import numpy as np

    dt = read_results(repo / DANN_RENDER)["results"]["sets"]["dann_target"]
    with np.load(repo / dt["path"]) as z:
        galaxies["stage1_dann_target"] = {int(g) for g in z["source_galaxy"] if g >= 0}
    h1, g1, n1 = ladder_hashes_and_galaxies(repo, "p4_ladder_v1")
    groups["stage1_ladder_v1"], galaxies["stage1_ladder_v1_test"] = h1, g1
    for path in RECORDS_STAGE2:
        doc = read_results(repo / path)
        if doc["provenance"].get("git_dirty"):
            raise SystemExit(f"{path} is marked dirty")
        sets = doc["results"]["sets"]
        merged = {}
        for name, v in sets.items():
            key = "stage2_val_shift" if name.startswith("val_shift__") else f"stage2_{name}"
            merged.setdefault(key, set()).update(v["hashes"])
            if v.get("galaxies"):
                galaxies.setdefault(key, set()).update(int(g) for g in v["galaxies"])
        groups.update(merged)
    h2, g2, n2 = ladder_hashes_and_galaxies(repo, "p6_ladder_v2")
    groups["stage2_ladder_v2"], galaxies["stage2_ladder_v2_test"] = h2, g2
    assert_disjoint({k: [str(x) for x in v] for k, v in groups.items()})
    log(f"content hashes: {len(groups)} groups pairwise disjoint ({sum(len(v) for v in groups.values())} hashes)")
    train_like = {k: v for k, v in galaxies.items() if not k.endswith("_test")}
    checks = {"v2_test_vs_training": {"stage2_ladder_v2_test": galaxies["stage2_ladder_v2_test"], **train_like},
              "v2_test_vs_v1_test": {"stage2_ladder_v2_test": galaxies["stage2_ladder_v2_test"],
                                     "stage1_ladder_v1_test": galaxies["stage1_ladder_v1_test"]},
              "v1_test_vs_training": {"stage1_ladder_v1_test": galaxies["stage1_ladder_v1_test"], **train_like}}
    for name, g in checks.items():
        others = {k: v for k, v in g.items() if not k.endswith("_test")}
        tests = {k: v for k, v in g.items() if k.endswith("_test")}
        union_train = set().union(*others.values()) if others else set()
        pairs = {**{k: [str(x) for x in v] for k, v in tests.items()}}
        if union_train:
            pairs["training_and_validation_galaxies"] = [str(x) for x in union_train]
        assert_disjoint(pairs)
    log("galaxy ids: v2 test galaxies disjoint from every training/validation set and from the v1 test galaxies")
    return {"groups": {k: len(v) for k, v in groups.items()}, "galaxies": {k: len(v) for k, v in galaxies.items()},
            "ladder_sets_verified": {"p4_ladder_v1": n1, "p6_ladder_v2": n2}, "disjoint": True,
            "records": {**RECORDS_STAGE1, "stage2": RECORDS_STAGE2, "dann_render": DANN_RENDER}}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    prov = provenance.collect(seed=0, config={"name": "p6_stage2_leakage_v1", "decision": "D-142"},
                              dataset_version="all stage-1 and stage-2 sets", entry_point=__file__, repo_root=repo)
    res = run(repo)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"p6_stage2_leakage: wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
