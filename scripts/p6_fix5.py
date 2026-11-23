#!/usr/bin/env python3
"""P6 fix 5: condition-aware temperature (pre-registration §8; configs/p6_fixes_v1.yaml `condition_temperature`;
D-078, D-121).

The idea in plain words: fix 1 divides every model's confidence by ONE number (a temperature) fitted on clean
validation images. Fix 5 lets that number depend on how the image was observed: its blur (PSF width) and its noise
level, which an observer knows from the telescope. The registered form is

    log T = a + b ln(psf / 0.087) + c ln(sigma / 0.01)

so at the training conditions (psf 0.087", sigma 0.01) T = exp(a). (a, b, c) are fitted on the registered
`val_shift` images (split 3 of p4_final_v1, never a sealed lens): the same 3,000 lenses per class rendered at R0 and
at the three F1 and three F2 settings, each condition weighted equally, by L-BFGS-B from (0, 0, 0) with gtol 1e-8
and at most 500 iterations. One fit per model and one per 5-seed ensemble (the ensemble on the log of its pooled
probabilities, as fix 1). The form is checked by leave-one-condition-out (fit on 6 conditions, NLL on the 7th).

Two steps:
  predict  run the 15 frozen models (loaded only through lenser.seal.frozen_model_path) on the 7 val_shift sets
           (each file checked against the committed render record and the hashes recorded before the tag);
  fit      fit (a, b, c) from those logits and run the leave-one-condition-out check.

Usage:
  python scripts/p6_fix5.py predict results/p6/fix_data_render_v1.json results/p6/val_shift_logits \
      results/p6/val_shift_predict_v1.json
  python scripts/p6_fix5.py fit results/p6/val_shift_predict_v1.json results/p6/fix5_fit_v1.json
"""

from __future__ import annotations

import argparse
import sys
import time
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import yaml

FIXES = Path("configs/p6_fixes_v1.yaml")
FIX_DATA = Path("configs/p4_fix_data_v1.yaml")
HASHES = Path("results/p4/fix_data_hashes_v1.json")
UNITS = ("resnet18_scratch", "resnet18_pt", "vit_tiny")
UNIT_OF_MODEL = {"resnet18": "resnet18_scratch", "resnet18_pt": "resnet18_pt", "vit_tiny": "vit_tiny"}  # as P5


def _predict_module():
    spec = spec_from_file_location("p5_predict_fix5", Path(__file__).resolve().parent / "p5_predict.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------ conditions


def condition_values(repo: Path) -> dict[str, tuple[float, float]]:
    """(psf_fwhm, background_rms) of each val_shift condition: the preset's R0 values with the condition's
    overrides, read through the same settings code that rendered the images."""
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    cfg = yaml.safe_load((repo / FIX_DATA).read_text())
    out = {}
    for cond, over in cfg["val_shift"]["conditions"].items():
        s = SimSettings.from_dict({**(cfg.get("overrides") or {}), **(over or {})}, base=PRESETS[cfg["preset"]])
        out[cond] = (float(s.psf_fwhm), float(s.background_rms))
    return out


def rung_conditions(ladder: dict, rungs: list[str]) -> dict[str, tuple[float, float]]:
    """(psf_fwhm, background_rms) of each ladder rung the fix applies to (its effective settings)."""
    from lenser import ladder as L

    out = {}
    for r in rungs:
        g = L.rung(ladder, r)
        if g.instrument:
            raise ValueError(f"{r}: instrument rungs are outside the registered domain of fix 5")
        out[r] = (float(g.settings.psf_fwhm), float(g.settings.background_rms))
    return out


def features(psf: float, sigma: float, form: dict) -> np.ndarray:
    return np.array([1.0, np.log(psf / float(form["psf_reference"])), np.log(sigma / float(form["noise_reference"]))])


def log_temperature(theta, psf: float, sigma: float, form: dict) -> float:
    return float(features(psf, sigma, form) @ np.asarray(theta, float))


# ------------------------------------------------------------------ the fit


def _nll_and_dlogt(z: np.ndarray, y: np.ndarray, log_t: float) -> tuple[float, float]:
    """Mean NLL of softmax(z / T) and its derivative with respect to log T."""
    beta = np.exp(-log_t)
    s = beta * z
    s = s - s.max(axis=1, keepdims=True)
    lse = np.log(np.exp(s).sum(axis=1))
    p = np.exp(s - lse[:, None])
    nll = float(np.mean(lse - s[np.arange(len(y)), y]))
    # d NLL / d beta = mean(E_p[z] - z_y); d beta / d log T = -beta
    d_beta = float(np.mean((p * z).sum(axis=1) - z[np.arange(len(y)), y]))
    return nll, -beta * d_beta


def fit_condition_temperature(data: dict, conds: dict, cfg: dict) -> dict:
    """data[cond] = (z, y): logits (or log pooled probabilities) and labels. Equal weight per condition."""
    from scipy.optimize import minimize

    form, opt = cfg["form"], cfg["optimizer"]
    if cfg["weights"] != "equal_per_condition" or opt["method"] != "L-BFGS-B":
        raise ValueError("only the registered weights and optimizer are implemented")
    names = sorted(data)
    X = {c: features(*conds[c], form) for c in names}

    def f(theta):
        tot, grad = 0.0, np.zeros(3)
        for c in names:
            nll, d = _nll_and_dlogt(*data[c], float(X[c] @ theta))
            tot += nll / len(names)
            grad += d * X[c] / len(names)
        return tot, grad

    res = minimize(f, np.asarray(opt["start"], float), jac=True, method="L-BFGS-B",
                   options={"gtol": float(opt["gtol"]), "maxiter": int(opt["max_iter"])})
    theta = res.x
    return {"theta": [float(t) for t in theta], "objective": float(res.fun), "converged": bool(res.success),
            "message": str(res.message), "n_iterations": int(res.nit), "conditions": names,
            "temperatures": {c: float(np.exp(X[c] @ theta)) for c in names},
            "nll_by_condition": {c: _nll_and_dlogt(*data[c], float(X[c] @ theta))[0] for c in names},
            "nll_by_condition_uncorrected": {c: _nll_and_dlogt(*data[c], 0.0)[0] for c in names}}


def leave_one_condition_out(data: dict, conds: dict, cfg: dict) -> dict:
    """For each condition: fit on the others, NLL on it (a check of the form only, registered)."""
    out = {}
    for held in sorted(data):
        fit = fit_condition_temperature({c: v for c, v in data.items() if c != held}, conds, cfg)
        lt = log_temperature(fit["theta"], *conds[held], cfg["form"])
        out[held] = {"theta": fit["theta"], "converged": fit["converged"], "temperature": float(np.exp(lt)),
                     "nll_held_out": _nll_and_dlogt(*data[held], lt)[0],
                     "nll_held_out_uncorrected": _nll_and_dlogt(*data[held], 0.0)[0]}
    return out


def apply(probs_or_logits: np.ndarray, log_t: float, is_log_probs: bool = False) -> np.ndarray:
    """softmax(z / T); for an ensemble, z = log of its pooled probabilities."""
    z = np.log(np.clip(probs_or_logits, 1e-300, None)) if is_log_probs else np.asarray(probs_or_logits, float)
    s = z * np.exp(-log_t)
    s = s - s.max(axis=1, keepdims=True)
    e = np.exp(s)
    return e / e.sum(axis=1, keepdims=True)


# ------------------------------------------------------------------ step 1: predictions on val_shift


def load_val_shift(repo: Path, render_record: Path, cond: str) -> dict:
    """One val_shift set, checked against the committed render record (file SHA-256) and the recorded hashes."""
    from lenser.data import digest
    from lenser.hashing import file_sha256
    from lenser.results_io import read_results

    name = f"val_shift__{cond}"
    rec = read_results(render_record)["results"]["sets"][name]
    path = repo / rec["path"]
    if file_sha256(path) != rec["sha256"]:
        raise SystemExit(f"{path}: SHA-256 differs from the render record")
    recorded = read_results(repo / HASHES)["results"]["splits"][name]
    with np.load(path) as z:
        hashes = [str(h) for h in z["hashes"]]
        if hashes != recorded["hashes"] or digest(hashes) != recorded["digest"]:
            raise SystemExit(f"{path}: image hashes differ from {HASHES}")
        return {"images": z["images"], "labels": z["labels"].astype(int), "digest": recorded["digest"],
                "sha256": rec["sha256"]}


def predict(repo: Path, render_record: Path, out_dir: Path, device_name: str = "auto", log=print) -> dict:
    from lenser.hashing import file_sha256
    from lenser.seal import frozen_model_path, require_frozen_models
    from lenser.train import pick_device, predict_logits

    pm = _predict_module()
    cfg = yaml.safe_load((repo / FIX_DATA).read_text())
    models = require_frozen_models(repo)
    opened = {"frozen_models": models}
    device = pick_device(device_name)
    files, t0 = {}, time.time()
    for cond in cfg["val_shift"]["conditions"]:
        d = load_val_shift(repo, render_record, cond)
        for rel in sorted(models):
            name, seed = pm.parse_model_file(rel)
            model, mean, std, recorded = pm.load_frozen(frozen_model_path(rel, opened, repo), device)
            if recorded != name:
                raise ValueError(f"{rel}: file name says {name!r}, checkpoint says {recorded!r}")
            logits = predict_logits(model, d["images"], mean, std, device)
            path = out_dir / cond / f"{name}__s{seed}.npz"
            path.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(path, logits=logits, labels=d["labels"])
            files[f"{cond}/{name}__s{seed}"] = {"path": path.as_posix(), "sha256": file_sha256(path),
                                                "n": int(len(logits)), "model_sha256": models[rel],
                                                "images_sha256": d["sha256"]}
        log(f"{cond}: {len(models)} models, {time.time() - t0:.0f} s so far")
    return {"device": str(device), "files": files, "seconds": time.time() - t0, "render_record": str(render_record)}


# ------------------------------------------------------------------ step 2: the fit


def load_logits(pred: dict, repo: Path) -> dict:
    """{(cond, unit, seed): (logits, labels)}, every file re-hashed against the prediction record. Files are named
    by model (resnet18, ...); keys use the analysis units of P5 (resnet18 -> resnet18_scratch)."""
    from lenser.hashing import file_sha256

    out = {}
    for key, f in pred["files"].items():
        p = repo / f["path"]
        if file_sha256(p) != f["sha256"]:
            raise SystemExit(f"{p}: differs from the prediction record")
        cond, ms = key.split("/")
        model, seed = ms.rsplit("__s", 1)
        unit = UNIT_OF_MODEL[model]
        with np.load(p) as z:
            out[(cond, unit, int(seed))] = (z["logits"].astype(np.float64), z["labels"].astype(int))
    return out


def fit_all(logits: dict, conds: dict, cfg: dict, seeds: list[int]) -> dict:
    from lenser import metrics

    res = {}
    for u in UNITS:
        res[u] = {"members": {}, "ensemble": None}
        for s in seeds:
            data = {c: logits[(c, u, s)] for c in conds}
            res[u]["members"][str(s)] = fit_condition_temperature(data, conds, cfg)
        ens = {}
        for c in conds:
            y = logits[(c, u, seeds[0])][1]
            if any(not np.array_equal(logits[(c, u, s)][1], y) for s in seeds):
                raise SystemExit(f"{c}/{u}: members disagree on the labels (row order)")
            pooled = np.mean([metrics.softmax(logits[(c, u, s)][0]) for s in seeds], axis=0)
            ens[c] = (np.log(np.clip(pooled, 1e-300, None)), y)
        res[u]["ensemble"] = fit_condition_temperature(ens, conds, cfg)
        res[u]["ensemble_leave_one_condition_out"] = leave_one_condition_out(ens, conds, cfg)
    return res


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="step", required=True)
    p1 = sub.add_parser("predict")
    p1.add_argument("render_record"); p1.add_argument("out_dir"); p1.add_argument("out")
    p1.add_argument("--device", default="auto")
    p2 = sub.add_parser("fit")
    p2.add_argument("predictions"); p2.add_argument("out")
    for p in (p1, p2):
        p.add_argument("--repo", default=".")
        p.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists: results are never overwritten")
    fixes = yaml.safe_load((repo / FIXES).read_text())
    cfg = fixes["condition_temperature"]
    prov = provenance.collect(seed=0, config={"step": args.step, "condition_temperature": cfg},
                              dataset_version="p4_fix_data_v1 val_shift (split 3)", entry_point=__file__,
                              repo_root=repo, packages=(*provenance.DEFAULT_PACKAGES, "torchvision", "timm", "scipy"))
    code_at_start = provenance.code_fingerprint(repo)
    if args.step == "predict":
        res = predict(repo, Path(args.render_record), Path(args.out_dir), args.device)
    else:
        pred = read_results(Path(args.predictions))
        if pred["provenance"].get("git_dirty"):
            raise SystemExit(f"{args.predictions} is marked dirty")
        conds = condition_values(repo)
        seeds = [int(s) for s in fixes["ensemble"]["members"]]
        res = {"conditions": {c: {"psf_fwhm": v[0], "background_rms": v[1]} for c, v in conds.items()},
               "form": cfg["form"], "predictions": str(args.predictions),
               "units": fit_all(load_logits(pred["results"], repo), conds, cfg, seeds)}
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    if args.step == "fit":
        for u, r in res["units"].items():
            e = r["ensemble"]
            print(f"{u}: ensemble theta {np.round(e['theta'], 4).tolist()}, converged {e['converged']}")
    else:
        print(f"p6_fix5 predict: {len(res['files'])} logits files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
