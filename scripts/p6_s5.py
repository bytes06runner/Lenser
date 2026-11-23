#!/usr/bin/env python3
"""P6: secondary family S5 for the fixes (pre-registration §5 S5, §8; configs/p6_s5_v1.yaml; amendment A5; D-117).

Same inputs and checks as scripts/p5_evaluate.py (its `prepare`), on every rung of the ladder. One family per fix,
two-sided paired bootstrap (10,000 resamples, A5), Holm within the family. None of these results can support an
abstract claim alone (secondary).

Fixes computed here from the frozen P5 outputs (no new model):
- fix1_temperature: each ensemble scaled after pooling with ONE temperature fitted on its R0 VALIDATION
  log-probabilities (the same temperatures P-5 used), against the uncorrected ensemble.
- fix2_ensemble: the 5-seed ensemble against the mean of its members' single-model values.
Fixes 3-5 need new inputs (new models or the val_shift renders) and are added by their own scripts.

Usage: python scripts/p6_s5.py --predict results/p5/predict_v1.json --training <final results.json> \
         --info <the six information results> --fixes fix1_temperature fix2_ensemble --out results/p6/s5_fix1_fix2_v1.json
"""

from __future__ import annotations

import argparse
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import yaml

CONFIG = Path("configs/p6_s5_v1.yaml")
AVAILABLE = ("fix1_temperature", "fix2_ensemble")


def _evaluate_module():
    spec = spec_from_file_location("p5_evaluate_s5", Path(__file__).resolve().parent / "p5_evaluate.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def pairs_for(fix: str, cfg: dict, probs: dict, probs_ts: dict, probs_seeds: dict, rungs: list[str]) -> dict:
    """(unit, rung) -> what S5 compares for this fix (see lenser.secondary.s5_family)."""
    f = cfg["fixes"][fix]
    rs = rungs if f["rungs"] == "all" else list(f["rungs"])
    out = {}
    for u in f["units"]:
        for r in rs:
            if fix == "fix1_temperature":
                out[(u, r)] = (probs[(u, r)], probs_ts[(u, r)])
            elif fix == "fix2_ensemble":
                out[(u, r)] = ("members", [probs_seeds[(u, int(s), r)] for s in f["seeds"]], probs[(u, r)])
            else:
                raise ValueError(f"{fix}: not computed by this script")
    return out


def run(d: dict, cfg: dict, fixes: list[str], log=print) -> dict:
    from lenser import evaluate as E
    from lenser import secondary as S

    idx = d["rung_index"]
    lens = np.asarray(idx["R0"]["lens"])
    y = np.asarray(idx["R0"]["labels"]).astype(int)
    for r, ix in idx.items():          # every rung holds the same lenses in the same rows
        if not (np.array_equal(ix["labels"], y) and np.array_equal(ix["lens"], lens)):
            raise ValueError(f"rung {r}: rows are not the same lenses in the same order as R0")
    st = d["store"]
    probs, probs_ts = E._unwrap(st["probs"], lens, "probs"), E._unwrap(st["probs_ts"], lens, "probs_ts")
    probs_seeds = E._unwrap(st["probs_seeds"], lens, "probs_seeds")
    out = {"families": {}, "temperatures": d["meta"]["temperatures"]}
    for fix in fixes:
        if fix not in AVAILABLE:
            raise SystemExit(f"{fix}: not computed by this script (available: {AVAILABLE})")
        log(f"S5 {fix} ...")
        fam = S.s5_family(fix, pairs_for(fix, cfg, probs, probs_ts, probs_seeds, list(d["rungs"])), y, cfg,
                          float(cfg["alpha"]), cfg["fixes"][fix].get("labels"))
        out["families"][fix] = {"rows": fam, "n_tests": len(fam), "n_significant": int(sum(r["significant"] for r in fam)),
                                "bootstrap_resamples": int(cfg["bootstrap_resamples"]),
                                "amendment": "A5 (docs/preregistration_amendments.md)"}
    return out


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--predict", required=True)
    ap.add_argument("--training", required=True)
    ap.add_argument("--training-dir", default=None)
    ap.add_argument("--info", nargs="+", required=True)
    ap.add_argument("--fixes", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    cfg = yaml.safe_load((repo / CONFIG).read_text())
    ev = _evaluate_module()
    if cfg != ev._config_at_tag(repo, str(CONFIG), tag="prereg-v1-a5"):
        raise SystemExit(f"{CONFIG} differs from its version at prereg-v1-a5")
    fixes_cfg = yaml.safe_load((repo / cfg["fixes_config"]).read_text())
    if fixes_cfg != ev._config_at_tag(repo, cfg["fixes_config"]):
        raise SystemExit(f"{cfg['fixes_config']} differs from its version at prereg-v1")
    prov = provenance.collect(seed=0, config=cfg, dataset_version="sealed ladder p4_ladder_v1 (prereg-v1)",
                              entry_point=__file__, repo_root=repo)
    code_at_start = provenance.code_fingerprint(repo)
    ladder = yaml.safe_load((repo / ev.LADDER).read_text())
    training = Path(args.training)
    d = ev.prepare(repo, Path(args.predict), training, Path(args.training_dir or training.parent),
                   [Path(p) for p in args.info], allow_dirty=args.allow_dirty, rungs=list(ladder["rungs"]))
    res = {**run(d, cfg, list(args.fixes)), **{k: v for k, v in d["meta"].items() if k != "temperatures"}}
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    for fix, f in res["families"].items():
        print(f"S5 {fix}: {f['n_significant']} of {f['n_tests']} significant after Holm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
