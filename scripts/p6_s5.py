#!/usr/bin/env python3
"""P6: secondary family S5 for the fixes (pre-registration §5 S5, §8; configs/p6_s5_v1.yaml; amendment A5; D-117).

Same inputs and checks as scripts/p5_evaluate.py (its `prepare`), on every rung of the ladder. One family per fix,
two-sided paired bootstrap (10,000 resamples, A5), Holm within the family. None of these results can support an
abstract claim alone (secondary).

Fixes computed here from the frozen P5 outputs (no new model):
- fix1_temperature: each ensemble scaled after pooling with ONE temperature fitted on its R0 VALIDATION
  log-probabilities (the same temperatures P-5 used), against the uncorrected ensemble.
- fix2_ensemble: the 5-seed ensemble against the mean of its members' single-model values.
- fix5_condition_temperature (D-121): each ensemble scaled after pooling with its condition-aware temperature
  log T = a + b ln(psf/0.087) + c ln(sigma/0.01), (a, b, c) from the committed fit (scripts/p6_fix5.py fit, on the
  registered val_shift images, never a sealed lens) and (psf, sigma) the rung's own settings, against the uncorrected
  ensemble, on the 17 registered rungs (instrument rungs are outside the form's domain).
- fix3_augmentation, fix4_dann (D-124): the ensemble of the fix's frozen models (fix-3: 5 seeds; fix-4: 3 seeds;
  predictions from scripts/p6_predict_fixes.py, i.e. only after `fixes-frozen-v1`) against the ensemble of the
  ORIGINAL frozen resnet18_pt models with the SAME seeds, so that ensemble size is not mistaken for the fix.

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
AVAILABLE = ("fix1_temperature", "fix2_ensemble", "fix3_augmentation", "fix4_dann", "fix5_condition_temperature")
FIX_OF_CHUNK = {"fix3_augmentation": lambda c: not c.startswith("dann_"), "fix4_dann": lambda c: c.startswith("dann_")}


def fix_ensembles(record: dict, repo: Path, lens, cfg: dict, log=print) -> dict:
    """(fix, rung) -> Rows of the mean probabilities of that fix's registered seeds, every file re-hashed against the
    prediction record and every row's lens id kept for the sealed-order check."""
    from lenser import evaluate as E
    from lenser import metrics
    from lenser.hashing import file_sha256

    members: dict = {}
    for key, f in record["files"].items():
        p = repo / f["path"]
        if file_sha256(p) != f["sha256"]:
            raise SystemExit(f"{p}: differs from the prediction record")
        r, cid = key.split("/")
        fix = f["fix"]
        if not FIX_OF_CHUNK[fix](cid):
            raise SystemExit(f"{key}: chunk name does not belong to {fix}")
        with np.load(p) as z:
            members.setdefault((fix, r), {})[int(cid.rsplit("__s", 1)[1])] = (metrics.softmax(z["logits"]), z["lens"])
    out = {}
    for (fix, r), ms in members.items():
        seeds = [int(s) for s in cfg["fixes"][fix]["seeds"]]
        if sorted(ms) != sorted(seeds):
            raise SystemExit(f"{fix}/{r}: seeds {sorted(ms)} differ from the registered {seeds}")
        ls = ms[seeds[0]][1]
        if any(not np.array_equal(m[1], ls) for m in ms.values()):
            raise SystemExit(f"{fix}/{r}: members disagree on the row order")
        out[(fix, r)] = E.Rows(np.mean([ms[s][0] for s in seeds], axis=0), ls)
    return out


def _evaluate_module():
    spec = spec_from_file_location("p5_evaluate_s5", Path(__file__).resolve().parent / "p5_evaluate.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _fix5_module():
    spec = spec_from_file_location("p6_fix5_s5", Path(__file__).resolve().parent / "p6_fix5.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def condition_scaled(probs: dict, fit: dict, ladder: dict, rungs: list[str], form: dict) -> dict:
    """(unit, rung) -> the ensemble scaled with its condition-aware temperature at the rung's own conditions."""
    f5 = _fix5_module()
    rc = f5.rung_conditions(ladder, rungs)
    out = {}
    for (u, r), p in probs.items():
        if r in rc and u in fit:
            lt = f5.log_temperature(fit[u]["ensemble"]["theta"], *rc[r], form)
            out[(u, r)] = f5.apply(p, lt, is_log_probs=True)
    return out


def pairs_for(fix: str, cfg: dict, probs: dict, probs_ts: dict, probs_seeds: dict, rungs: list[str],
              probs_ct: dict | None = None, probs_fix: dict | None = None) -> dict:
    """(unit, rung) -> what S5 compares for this fix (see lenser.secondary.s5_family)."""
    f = cfg["fixes"][fix]
    rs = rungs if f["rungs"] == "all" else list(f["rungs"])
    out = {}
    for u in f["units"]:
        for r in rs:
            if fix == "fix1_temperature":
                out[(u, r)] = (probs[(u, r)], probs_ts[(u, r)])
            elif fix in ("fix3_augmentation", "fix4_dann"):
                base = np.mean([probs_seeds[(u, int(s), r)] for s in f["seeds"]], axis=0)   # same seeds (D-124)
                out[(u, r)] = (base, probs_fix[(fix, r)])
            elif fix == "fix5_condition_temperature":
                out[(u, r)] = (probs[(u, r)], probs_ct[(u, r)])
            elif fix == "fix2_ensemble":
                out[(u, r)] = ("members", [probs_seeds[(u, int(s), r)] for s in f["seeds"]], probs[(u, r)])
            else:
                raise ValueError(f"{fix}: not computed by this script")
    return out


def run(d: dict, cfg: dict, fixes: list[str], log=print, fix5: dict | None = None, fix_probs: dict | None = None) -> dict:
    """fix5: {"fit": the fit results' units, "ladder": the ladder config, "form": the registered form}.
    fix_probs: (fix, rung) -> Rows of the fix-3/4 ensembles (fix_ensembles)."""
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
    probs_ct = None
    if "fix5_condition_temperature" in fixes:
        if fix5 is None:
            raise SystemExit("fix5_condition_temperature needs --fix5 (the committed fit)")
        rs5 = list(cfg["fixes"]["fix5_condition_temperature"]["rungs"])
        probs_ct = condition_scaled(probs, fix5["fit"], fix5["ladder"], rs5, fix5["form"])
    probs_fix = None
    if {"fix3_augmentation", "fix4_dann"} & set(fixes):
        if fix_probs is None:
            raise SystemExit("fix3_augmentation / fix4_dann need --fix-predict (scripts/p6_predict_fixes.py)")
        probs_fix = E._unwrap(fix_probs, lens, "fix_probs")
    for fix in fixes:
        if fix not in AVAILABLE:
            raise SystemExit(f"{fix}: not computed by this script (available: {AVAILABLE})")
        log(f"S5 {fix} ...")
        fam = S.s5_family(fix, pairs_for(fix, cfg, probs, probs_ts, probs_seeds, list(d["rungs"]), probs_ct, probs_fix), y, cfg,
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
    ap.add_argument("--fix-predict", default=None, help="results of scripts/p6_predict_fixes.py (fixes 3 and 4)")
    ap.add_argument("--fix5", default=None, help="results of scripts/p6_fix5.py fit (for fix5_condition_temperature)")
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
    fix5 = None
    if args.fix5:
        from lenser.results_io import read_results

        fr = read_results(Path(args.fix5))
        if fr["provenance"].get("git_dirty"):
            raise SystemExit(f"{args.fix5} is marked dirty")
        fix5 = {"fit": fr["results"]["units"], "ladder": ladder, "form": fixes_cfg["condition_temperature"]["form"]}
    fix_probs = None
    if args.fix_predict:
        from lenser.results_io import read_results

        fp = read_results(Path(args.fix_predict))
        if fp["provenance"].get("git_dirty"):
            raise SystemExit(f"{args.fix_predict} is marked dirty")
        fix_probs = fix_ensembles(fp["results"], repo, np.asarray(d["rung_index"]["R0"]["lens"]), cfg)
    res = {**run(d, cfg, list(args.fixes), fix5=fix5, fix_probs=fix_probs), **{k: v for k, v in d["meta"].items() if k != "temperatures"}}
    if args.fix5:
        res["fix5_fit"] = str(args.fix5)
    if args.fix_predict:
        res["fix_predictions"] = str(args.fix_predict)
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
