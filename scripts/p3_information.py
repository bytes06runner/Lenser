#!/usr/bin/env python3
"""Oracle, linearised-marginalised and refit-marginalised substructure S/N for a registered test split (U3).

For every cdm and axion image of the paired TEST split (same base_seed and split_id as the trained models'
test set, so image i of class c lines up with the test logits) and for every simulator VARIANT in the config
(the recipe as coded, and e.g. the subhalo slope from DeepLenseSim's own docstring, or a pyHalo population),
it computes (optional config key `classes` restricts the classes, default both):

  snr_oracle        lens and source known exactly (lenser.oracle definition; cross-checked against
                    results/p3/oracle_snr_v1.json for the as-coded variant)
  snr_linear        after projecting out small changes of the nuisance parameters (lenser.information)
  snr_refit         after a non-linear least-squares refit of the nuisance parameters (lenser.information)
  snr_prior         only with config key `prior_aware: true`: for an observer who knows the population of the
                    nuisance parameters (variances read from the settings; D-052, pre-registration §4)

Runs in parallel worker processes. Descriptive in P3; the confirmatory use is fixed in the P4 pre-registration.

Usage: python scripts/p3_information.py configs/p3_information_v1.yaml results/p3/information_v1.json
"""

from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import yaml

THRESHOLDS = (1.0, 3.0, 5.0)


def _nuisance(cfg: dict):
    return tuple((n["block"], int(n["index"]), n["param"], float(n["step"]), n["kind"]) for n in cfg["nuisance"])


def summarise(values: np.ndarray) -> dict:
    """Quantiles and shares below the thresholds; None for an empty array (e.g. every image flagged; QA of D-057)."""
    from lenser.oracle import quantiles

    values = np.asarray(values, dtype=np.float64)
    if values.size == 0:
        return {"quantiles": None, "share_below": None, "n": 0}
    return {"quantiles": quantiles(values),
            "share_below": {f"{t}": float(np.mean(values < t)) for t in THRESHOLDS}}


# Keys that do not change the numbers or the chunk layout, so they are left out of the chunk stamp. checkpoint_block
# stays IN the stamp: chunk ids hold only the start index, so a different block size must not reuse old chunks.
RUN_ONLY_KEYS = ("workers",)


def nan_to_none(rows: list[dict]) -> list[dict]:
    """Chunks are strict JSON: NaN or infinity (e.g. an undefined condition number, a flagged t*) is stored as null
    (QA F5, D-057)."""
    return [{k: (None if isinstance(v, float) and not np.isfinite(v) else v) for k, v in r.items()} for r in rows]


def finite_list(a: np.ndarray) -> list:
    """Per-image values for the results file (strict JSON): non-finite values become null."""
    return [float(x) if np.isfinite(x) else None for x in np.asarray(a, dtype=np.float64)]


def validate_config(cfg: dict) -> None:
    """Fail BEFORE any work on settings that would only fail later (QA F4)."""
    import re

    from lenser.oracle import SUBSTRUCTURE_CLASSES

    if int(cfg["n_per_class"]) < 1:
        raise SystemExit("n_per_class must be at least 1")
    if int(cfg.get("checkpoint_block", 250)) < 1:
        raise SystemExit("checkpoint_block must be at least 1")
    unknown = set(cfg.get("classes", SUBSTRUCTURE_CLASSES)) - set(SUBSTRUCTURE_CLASSES)
    if unknown:
        raise SystemExit(f"unknown classes {sorted(unknown)}; choose from {SUBSTRUCTURE_CLASSES}")
    bad = [n for n in cfg["variants"] if not re.fullmatch(r"[A-Za-z0-9_.-]+", n)]
    if bad:
        raise SystemExit(f"variant names must use letters, digits, _ . - only: {bad}")
    for name, ov in cfg["variants"].items():
        try:
            settings, vcfg, _, _ = variant_settings(cfg, ov)   # catches bad settings and instrument names now
        except (ValueError, KeyError, TypeError) as e:
            raise SystemExit(f"variant {name}: {e}") from e
        m = int(vcfg.get("los_samples", 0))
        if 0 < m < LOS_SAMPLES_MIN or m < 0:
            raise SystemExit(f"variant {name}: los_samples must be 0 (off) or at least {LOS_SAMPLES_MIN} "
                             "(the convergence check uses M/2, and the cross-fit needs 8 held-out samples per fold)")
        if m and not cfg.get("prior_aware", False):
            raise SystemExit(f"variant {name}: los_samples needs prior_aware: true")
        if m and settings.pyhalo_los_normalization == 0:
            print(f"note: variant {name}: los_samples has no effect without a line of sight", flush=True)


LOS_SAMPLES_MIN = 16


# Variant keys that are not simulator settings (D-055): `instrument` renders the rung on that instrument's grid
# (lenser.sim.deeplense_like.instrument_rung_settings); `los_samples` sets the number of line-of-sight samples for
# the prior-aware limit of that variant (overrides the config-level value).
SPECIAL_VARIANT_KEYS = ("instrument", "los_samples")


def variant_settings(cfg: dict, overrides: dict | None):
    """(SimSettings, run config for this variant, instrument record or None, recorded overrides)."""
    from lenser.sim.deeplense_like import PRESETS, SimSettings, instrument_rung_settings

    merged = {**(cfg.get("overrides") or {}), **(overrides or {})}   # config-level overrides may hold them too
    special = {k: merged.pop(k) for k in SPECIAL_VARIANT_KEYS if k in merged}
    settings = SimSettings.from_dict(merged, base=PRESETS[cfg["preset"]])
    record = None
    if "instrument" in special:
        settings, record = instrument_rung_settings(str(special["instrument"]), settings)
    vcfg = {**cfg, **({"los_samples": int(special["los_samples"])} if "los_samples" in special else {})}
    return settings, vcfg, record, {**merged, **special}


LOS_CONVERGENCE_TOLERANCE = 0.05   # pre-stated rule (D-056): median |S(M) - S(M/2)| / S(M) below this = converged


def los_convergence(arr: dict) -> dict:
    """Convergence of the unknown-line-of-sight limit in the number of samples: median relative change between the
    largest nested sample size M and M/2 (same images, nested samples). Converged if below the tolerance; otherwise
    the value at M is reported as optimistic (an upper bound) and later runs use more samples (D-056)."""
    ms = sorted(int(k[len("snr_prior_los_m"):]) for k in arr if k.startswith("snr_prior_los_m"))
    if len(ms) < 2:
        return {"checked": False}
    big, half = arr[f"snr_prior_los_m{ms[-1]}"], arr[f"snr_prior_los_m{ms[-2]}"]
    ok = np.isfinite(big) & np.isfinite(half) & (big > 0)
    rel = np.abs(big[ok] - half[ok]) / big[ok]
    med = float(np.median(rel)) if len(rel) else float("nan")
    return {"checked": True, "m": ms[-1], "m_half": ms[-2], "median_rel_change": med,
            "tolerance": LOS_CONVERGENCE_TOLERANCE, "converged": bool(med < LOS_CONVERGENCE_TOLERANCE)}


# D-057 rule (replaces D-056's for the corrected estimator; D-056's metric is still reported): on images with a finite
# t*, the inflated estimate is converged if (i) t* is finite for at least LOS_TSTAR_FINITE_MIN of the images, (ii) the
# SIGNED median relative change of the inflated estimate from M/2 to M is below LOS_INFL_TOLERANCE in size, and (iii)
# cross-fit <= inflated <= plug-in holds for the CLASS MEDIANS (D-058: replaced the per-image share, which a correct
# estimator can fail through cross-fit noise; changed before the re-run). LOS_ORDER_MIN: share still reported.
LOS_TSTAR_FINITE_MIN = 0.95
LOS_INFL_TOLERANCE = 0.02
LOS_ORDER_MIN = 0.90


def los_convergence_corrected(arr: dict, m: int) -> dict:
    """The D-057 convergence rule for the inflated line-of-sight estimate (see the constants above)."""
    infl, infl_half = arr.get("snr_prior_los_infl"), arr.get(f"snr_prior_los_infl_m{m // 2}")
    if infl is None or infl_half is None:
        return {"checked": False}
    plug, cf = arr["snr_prior_los"], arr["snr_prior_los_cf"]
    finite = np.isfinite(infl)
    both = finite & np.isfinite(infl_half) & (infl > 0)
    signed = float(np.median((infl[both] - infl_half[both]) / infl[both])) if both.any() else float("nan")
    order = float(np.mean((cf[finite] <= infl[finite] + 1e-12) & (infl[finite] <= plug[finite] + 1e-12))) \
        if finite.any() else float("nan")
    share_finite = float(np.mean(finite))
    meds = [float(np.nanmedian(x[finite])) if finite.any() else float("nan") for x in (cf, infl, plug)]
    ordered = bool(meds[0] <= meds[1] + 1e-12 and meds[1] <= meds[2] + 1e-12) if finite.any() else False
    ok = (share_finite >= LOS_TSTAR_FINITE_MIN and np.isfinite(signed) and abs(signed) < LOS_INFL_TOLERANCE
          and ordered)
    clean = lambda v: v if (v is None or np.isfinite(v)) else None              # noqa: E731  strict JSON
    return {"checked": True, "m": m, "share_t_star_finite": share_finite, "signed_median_rel_change": clean(signed),
            "share_ordered_cf_infl_plugin": clean(order), "medians_cf_infl_plugin": [clean(v) for v in meds],
            "medians_ordered": ordered, "rule": {"t_star_finite_min": LOS_TSTAR_FINITE_MIN,
            "tolerance": LOS_INFL_TOLERANCE, "criterion_iii": "class medians: cross-fit <= inflated <= plug-in"},
            "converged": bool(ok)}


def run_variant(cfg: dict, settings_dict: dict, workers: int, ckpt=None, variant: str = "v") -> dict:
    """All images of one variant. With `ckpt` (a lenser.checkpoint.ChunkCheckpoint) the work is done in blocks of
    `checkpoint_block` images (config, default 250), each saved when finished and skipped on a restart (D-048):
    a stopped run resumes instead of starting over. The result is identical either way (same order)."""
    from lenser.oracle import SUBSTRUCTURE_CLASSES

    n = int(cfg["n_per_class"])
    classes = [c for c in SUBSTRUCTURE_CLASSES if c in cfg.get("classes", SUBSTRUCTURE_CLASSES)]
    from lenser import information as I

    init_args = (settings_dict, int(cfg["base_seed"]), int(cfg["split_id"]), _nuisance(cfg), float(cfg["rcond"]),
                 int(cfg["refit_max_nfev"]), bool(cfg.get("prior_aware", False)), int(cfg.get("los_samples", 0)))
    from lenser.parallel import prewarm_caches

    prewarm_caches()   # create colossus cache folders before the workers race to (D-045)
    block = int(cfg.get("checkpoint_block", 250))
    blocks = [(label, start, min(start + block, n)) for label in classes for start in range(0, n, block)]
    rows = []
    with ProcessPoolExecutor(max_workers=workers, initializer=I.batch_init, initargs=init_args) as ex:
        for label, start, stop in blocks:
            cid = f"{variant}__{label}__{start:06d}"
            if ckpt is not None and ckpt.is_done(cid):
                loaded = ckpt.load(cid)
                if len(loaded) != stop - start:
                    raise SystemExit(f"chunk {cid} holds {len(loaded)} images, expected {stop - start}; "
                                     "use a new checkpoint folder")
                rows += loaded
                continue
            jobs = [(label, i) for i in range(start, stop)]
            part = list(ex.map(I.batch_one, jobs, chunksize=max(1, len(jobs) // (4 * workers) or 1)))
            if ckpt is not None:
                ckpt.save(cid, nan_to_none(part))
            rows += part
            print(f"  {cid}: {stop - start} images", flush=True)
    out = {}
    for k, label in enumerate(classes):
        r = rows[k * n:(k + 1) * n]
        arr = {key: np.array([np.nan if x[key] is None else x[key] for x in r], dtype=np.float64) for key in r[0]}
        measures = ("snr_oracle", "snr_linear", "snr_refit") + tuple(
            m for m in ("snr_prior", "snr_prior_los", "snr_prior_los_infl", "snr_prior_los_cf") if m in arr)
        los_extra = tuple(sorted(k for k in arr if k.startswith(("snr_prior_los_m", "snr_prior_los_infl_m",
                                                                  "snr_prior_los_cf_m", "los_t_star")))) + \
            (("los_projection_kurtosis",) if "los_projection_kurtosis" in arr else ())
        ratio = np.divide(arr["snr_refit"], arr["snr_linear"], out=np.full(n, np.nan), where=arr["snr_linear"] > 0)
        out[label] = {
            "n": n,
            "per_image": {k2: finite_list(arr[k2]) for k2 in measures + ("fraction_absorbed_linear", "condition_number")
                          + (("prior_nonlinearity_max",) if "prior_nonlinearity_max" in arr else ()) + los_extra
                          + tuple(k3 for k3 in ("refit_nfev", "refit_shift_steps") if k3 in arr)},
            "refit_shift_steps_quantiles": (summarise(arr["refit_shift_steps"])["quantiles"]
                                            if "refit_shift_steps" in arr else None),
            "summary": {k2: summarise(arr[k2][np.isfinite(arr[k2])]) for k2 in measures},
            **({"n_los_flagged": int(np.sum(~np.isfinite(arr["snr_prior_los_infl"])))}
               if "snr_prior_los_infl" in arr else {}),
            "fraction_absorbed_linear_quantiles": summarise(arr["fraction_absorbed_linear"])["quantiles"],
            "refit_over_linear_quantiles": summarise(ratio[np.isfinite(ratio)])["quantiles"],
            "condition_number_max": (float(np.nanmax(arr["condition_number"]))
                                     if np.isfinite(arr["condition_number"]).any() else None),
            **({"prior_nonlinearity_quantiles": summarise(arr["prior_nonlinearity_max"])["quantiles"]}
               if "prior_nonlinearity_max" in arr else {}),
            **({"los_convergence_corrected": los_convergence_corrected(arr, int(cfg.get("los_samples", 0)))}
               if "snr_prior_los_infl" in arr else {}),
            **({"los_convergence": los_convergence(arr), "los_kurtosis_quantiles":
                summarise(arr["los_projection_kurtosis"][np.isfinite(arr["los_projection_kurtosis"])])["quantiles"]}
               if "snr_prior_los" in arr else {}),
            "effective_rank_min": int(arr["effective_rank"].min()),
            "refit_status_counts": {str(int(s)): int(np.sum(arr["refit_status"] == s))
                                    for s in np.unique(arr["refit_status"])},
        }
    return out


def cross_check_oracle(variant_out: dict, oracle_path: Path) -> dict:
    """Max relative difference between this run's oracle S/N and the committed oracle results (same images)."""
    from lenser.results_io import read_results

    ref = read_results(oracle_path)["results"]["classes"]
    diffs = {}
    for label, v in variant_out.items():
        a = np.asarray(v["per_image"]["snr_oracle"])
        b = np.asarray(ref[label]["snr"][: len(a)])
        diffs[label] = float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-12)))
    return diffs


SEALED_PAIRING_PREFIX = "p4_ladder_"   # datasets whose test splits are the sealed shift ladder (pre-registration §3)


def require_prereg_tag_for_sealed(cfg: dict, repo_root: Path) -> None:
    """Information runs on the SEALED ladder lenses (pairs_with a p4_ladder_* test split) re-render those lenses from
    their seeds and compute confirmatory statistics (C2 on F5, P-3 and P-6 inputs). They may run only after the
    pre-registration tag exists (rule 2; re-audit 2026-11-21 M2). Other runs (P3/P3b design runs) are unaffected."""
    import subprocess

    from lenser.registry import load_registry

    sealed_streams = {(int(e["base_seed"]), int(e["split_id"])) for e in load_registry()
                      if str(e["dataset"]).startswith(SEALED_PAIRING_PREFIX) and e["role"] == "test"}
    uses_sealed = (str(cfg.get("pairs_with", "")).strip().startswith(SEALED_PAIRING_PREFIX)
                   or (int(cfg.get("base_seed", -1)), int(cfg.get("split_id", -1))) in sealed_streams)
    if not uses_sealed:     # keyed on the random streams, not only on the pairing text (re-check 2026-11-21 row 18)
        return
    tag = subprocess.run(["git", "-C", str(repo_root), "rev-parse", "-q", "--verify", "refs/tags/prereg-v1"],
                         capture_output=True, text=True)
    if tag.returncode != 0:
        raise SystemExit(f"{cfg.get('name')}: pairs with the sealed set {cfg['pairs_with']}; runs only after the "
                         "prereg-v1 tag exists (rule 2)")


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.registry import check_config_against_registry, load_registry
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    ap.add_argument("--checkpoint-dir", default=None,
                    help="save finished blocks here and resume from them (default: <out>.chunks)")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    require_prereg_tag_for_sealed(cfg, Path(__file__).resolve().parents[1])
    check_config_against_registry({"name": cfg["name"], "base_seed": cfg["base_seed"],
                                   "splits": {cfg["split"]: {"split_id": cfg["split_id"]}}}, load_registry())
    validate_config(cfg)
    results, t0 = {"pairs_with": cfg["pairs_with"], "variants": {}}, time.time()
    from lenser.checkpoint import ChunkCheckpoint, make_stamp

    packages = (*provenance.DEFAULT_PACKAGES, "astropy", "scipy", "colossus", "mcfit")
    dataset_version = f"lenser.sim:{cfg['preset']}:{cfg['pairs_with']}"
    # Provenance is taken at the START: that is the code the workers import (QA F1).
    prov = provenance.collect(seed=int(cfg["base_seed"]), config=cfg, dataset_version=dataset_version,
                              entry_point=__file__, packages=packages)
    code_at_start = provenance.code_fingerprint()
    # Chunk stamp: config without run-only settings, code fingerprint, Python and package versions (QA F2, F3).
    stamp_cfg = {k: v for k, v in cfg.items() if k not in RUN_ONLY_KEYS}
    versions = provenance.canonical_json({"python": prov["python_version"], "packages": prov["packages"]})
    stamp = make_stamp(config_sha256=provenance.config_sha256(stamp_cfg), seed=int(cfg["base_seed"]),
                       git_commit=code_at_start,   # code fingerprint, not the commit: docs-only commits keep chunks (F3)
                       worktree="in code fingerprint",
                       dataset_version=dataset_version + "|" + versions)
    ckpt = ChunkCheckpoint(Path(args.checkpoint_dir or (str(args.out) + ".chunks")), stamp)
    for name, overrides in cfg["variants"].items():
        settings, vcfg, record, recorded = variant_settings(cfg, overrides)
        v = run_variant(vcfg, settings.to_dict(), int(cfg["workers"]), ckpt=ckpt, variant=name)
        results["variants"][name] = {"overrides": recorded, "classes": v, "los_samples": int(vcfg.get("los_samples", 0)),
                                     "grid": {"num_pix": settings.num_pix, "pix_scale": settings.pix_scale},
                                     **({"instrument": record} if record else {})}
        print(f"variant {name}: done ({time.time() - t0:.0f} s)", flush=True)
    if cfg.get("cross_check_oracle"):
        cc = cfg["cross_check_oracle"]
        results["oracle_cross_check_max_rel_diff"] = cross_check_oracle(
            results["variants"][cc["variant"]]["classes"], Path(cc["path"]))
    results["seconds"] = time.time() - t0
    code_changed = provenance.code_fingerprint() != code_at_start
    if code_changed:
        # Code or configs changed while the run was going: the recorded provenance would not describe all of it.
        # The numbers are still written (hours of work), but marked dirty so make_macros.py keeps them out of the paper.
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty and cannot reach the paper")
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty or code_changed)
    print(f"p3_information: wrote {args.out} in {results['seconds']:.0f} s; "
          f"oracle cross-check {results.get('oracle_cross_check_max_rel_diff')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
