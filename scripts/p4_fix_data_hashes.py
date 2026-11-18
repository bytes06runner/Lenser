#!/usr/bin/env python3
"""Content hashes of the training-side images of fixes 3-5 (configs/p4_fix_data_v1.yaml, D-078), before the tag.

Renders every image once (nothing is stored but the hashes) through the same code paths the P6 jobs will use:
`lenser.data` with a per-image condition rule for the augmented train/validation sets (fix 3), and the ladder's
render path (`lenser.ladder.render_block`: instrument grid -> R0 grid) for the DANN target (fix 4) and the
validation-shift sets (fix 5). Hashes are of the image as the models see it before min-max scaling, the same hash
space as the sealed ladder and the final training hashes, so `p4_ladder.py disjoint` can compare them.

Usage: python scripts/p4_fix_data_hashes.py configs/p4_fix_data_v1.yaml results/p4/fix_data_hashes_v1.json
"""

from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml


def registry_view(cfg: dict) -> dict:
    splits = {sp["split"]: {"split_id": int(sp["split_id"])} for sp in cfg["augment"]["splits"].values()}
    for key in ("dann_target", "val_shift"):
        splits[cfg[key]["split"]] = {"split_id": int(cfg[key]["split_id"])}
    return {"name": cfg["name"], "base_seed": cfg["base_seed"], "splits": splits}


def ladder_like(cfg: dict) -> dict:
    """A ladder-shaped config whose 'rungs' are the DANN target and the validation-shift conditions."""
    rungs = {"dann_target": dict(cfg["dann_target"]["settings"])}
    rungs.update({f"val_shift__{k}": dict(v or {}) for k, v in cfg["val_shift"]["conditions"].items()})
    return {"preset": cfg["preset"], "overrides": cfg.get("overrides") or {}, "base_seed": int(cfg["base_seed"]),
            "rungs": rungs}


def _blocks(n: int, block: int, n_classes: int, split_id: int):
    return [(split_id, c, s, min(s + block, n)) for c in range(n_classes) for s in range(0, n, block)]


def ladder_hashes(lcfg: dict, rung_name: str, split_id: int, n: int, block: int, workers: int) -> list[str]:
    from lenser import ladder as L
    from lenser.sim.deeplense_like import CLASSES

    jobs = _blocks(n, block, len(CLASSES), split_id)
    if workers <= 1:
        L.worker_init(lcfg, rung_name)
        out = [L.render_block(j) for j in jobs]
    else:
        from lenser.parallel import prewarm_caches

        prewarm_caches()
        with ProcessPoolExecutor(max_workers=workers, initializer=L.worker_init, initargs=(lcfg, rung_name)) as ex:
            out = list(ex.map(L.render_block, jobs))
    out.sort(key=lambda r: (r["class_id"], r["start"]))
    return [h for r in out for h in r["hashes"]]


def augment_hashes(settings_dict: dict, base_seed: int, split_id: int, n: int, rule: dict, block: int,
                   workers: int) -> list[str]:
    from lenser.data import generate_sim_split

    _, _, h = generate_sim_split(settings_dict, base_seed, split_id, n, workers=workers, block=block, conditions=rule)
    return h


def run(cfg: dict, log=print) -> dict:
    from lenser.data import digest
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    block, workers = int(cfg["block"]), int(cfg["workers"])
    settings = SimSettings.from_dict(cfg.get("overrides") or {}, base=PRESETS[cfg["preset"]]).to_dict()
    lcfg = ladder_like(cfg)
    groups = {}
    for name, sp in cfg["augment"]["splits"].items():
        groups[name] = (int(sp["split_id"]), int(sp["n_per_class"]),
                        lambda sp=sp: augment_hashes(settings, int(cfg["base_seed"]), int(sp["split_id"]),
                                                     int(sp["n_per_class"]), cfg["augment"]["rule"], block, workers))
    dt = cfg["dann_target"]
    groups["dann_target"] = (int(dt["split_id"]), int(dt["n_per_class"]),
                             lambda: ladder_hashes(lcfg, "dann_target", int(dt["split_id"]), int(dt["n_per_class"]),
                                                   block, workers))
    vs = cfg["val_shift"]
    for cond in vs["conditions"]:
        groups[f"val_shift__{cond}"] = (int(vs["split_id"]), int(vs["n_per_class"]),
                                        lambda cond=cond: ladder_hashes(lcfg, f"val_shift__{cond}", int(vs["split_id"]),
                                                                        int(vs["n_per_class"]), block, workers))
    splits = {}
    for name, (split_id, n, fn) in groups.items():
        h = fn()
        splits[name] = {"split_id": split_id, "n_per_class": n, "n": len(h), "n_distinct": len(set(h)),
                        "digest": digest(h), "hashes": h}
        log(f"  {name}: {len(h)} images, {len(set(h))} distinct, digest {splits[name]['digest'][:16]}")
    return {"name": cfg["name"], "splits": splits}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.registry import check_config_against_registry, load_registry
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    check_config_against_registry(registry_view(cfg), load_registry())
    prov = provenance.collect(seed=int(cfg["base_seed"]), config=cfg, dataset_version=f"{cfg['name']} fix data (hashes only)",
                              entry_point=__file__, packages=(*provenance.DEFAULT_PACKAGES, "astropy", "scipy"))
    res = run(cfg)
    write_results(args.out, results=res, provenance=prov)
    print(f"p4_fix_data_hashes: wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
