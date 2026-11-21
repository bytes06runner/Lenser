#!/usr/bin/env python3
"""P5 step 3: secondary families S1-S4 (pre-registration §5; amendment A1; configs/p5_secondary_v1.yaml; D-095).

Same inputs and the same checks as scripts/p5_evaluate.py (its `prepare`), on every rung of the ladder. None of these
results can support an abstract claim alone; each family is Holm-corrected within itself. S1 is computed with the
amended 10,000 resamples (A1); with the pre-registered 2,000 it could not reject by construction, which is reported.

Usage: python scripts/p5_secondary.py --predict results/p5/predict_v1.json \
         --training results/kaggle/p4_final_v1/<run>/results.json --info <six information results> \
         --out results/p5/secondary_v1.json
"""

from __future__ import annotations

import argparse
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import yaml

CONFIG = Path("configs/p5_secondary_v1.yaml")


def _evaluate_module():
    spec = spec_from_file_location("p5_evaluate_shared", Path(__file__).resolve().parent / "p5_evaluate.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(d: dict, cfg: dict, log=print) -> dict:
    """All four families on prepared inputs (see p5_evaluate.prepare)."""
    import numpy as np

    from lenser import secondary as S

    family, s, idx, info = d["family"], d["store"], d["rung_index"], d["info"]
    from lenser import evaluate as E

    lens = np.asarray(idx["R0"]["lens"])
    unwrap = lambda store: E._unwrap(store, lens, "secondary")     # noqa: E731 (same row check as run_family)
    probs, probs_ts, inf = unwrap(s["probs"]), unwrap(s["probs_ts"]), unwrap(info)
    y = np.asarray(idx["R0"]["labels"]).astype(int)
    for r, ix in idx.items():         # every rung holds the same lenses in the same rows (QA D092 L-6)
        if not (np.array_equal(ix["labels"], y) and np.array_equal(ix["lens"], lens)):
            raise ValueError(f"rung {r}: rows are not the same lenses in the same order as R0")
    units, rungs, alpha = list(family["model_units"]), list(d["rungs"]), float(cfg["alpha"])
    out = {}
    log("S1 ...")
    out["S1"] = S.s1(probs, y, units, rungs, cfg["S1"], alpha, cfg["reference_rung"])
    log("S2 ...")
    out["S2"] = S.s2(probs, y, units, rungs, cfg["S2"], alpha)
    log("S3 ...")
    out["S3"] = S.s3(family, cfg["S3"], probs, probs_ts, y, lens, inf, alpha)
    out["S4"] = S.s4(family, cfg["S4"], inf, y, alpha)
    B0, m1 = int(cfg["S1"]["bootstrap_resamples_preregistered"]), len(units) * (len(rungs) - 1)
    out["S1_note"] = {"preregistered_resamples": B0, "smallest_two_sided_p_preregistered": 2 / (B0 + 1),
                      "first_holm_level": alpha / m1, "amendment": "A1 (docs/preregistration_amendments.md)"}
    return out


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--predict", required=True)
    ap.add_argument("--training", required=True)
    ap.add_argument("--training-dir", default=None)
    ap.add_argument("--info", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    cfg = yaml.safe_load((repo / CONFIG).read_text())
    ev = _evaluate_module()
    if cfg != ev._config_at_tag(repo, str(CONFIG), tag="prereg-v1-a1"):      # QA D092 M-4: resamples etc. as tagged
        raise SystemExit(f"{CONFIG} differs from its version at prereg-v1-a1")
    prov = provenance.collect(seed=0, config=cfg, dataset_version="sealed ladder p4_ladder_v1 (prereg-v1, A1)",
                              entry_point=__file__, repo_root=repo)
    code_at_start = provenance.code_fingerprint(repo)
    ladder = yaml.safe_load((repo / ev.LADDER).read_text())
    training = Path(args.training)
    d = ev.prepare(repo, Path(args.predict), training, Path(args.training_dir or training.parent),
                   [Path(p) for p in args.info], allow_dirty=args.allow_dirty, rungs=list(ladder["rungs"]),
                   extra_measures=(cfg["S3"]["p3_better"], cfg["S3"]["p6_nonlinearity_measure"]))
    res = {**run(d, cfg), **d["meta"]}
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    for fam in ("S2", "S3", "S4"):
        print(f"{fam}: {sum(r['significant'] for r in res[fam])} of {len(res[fam])} significant after Holm")
    for m, rows in res["S1"].items():
        print(f"S1 {m}: {sum(r['significant'] for r in rows)} of {len(rows)} significant after Holm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
