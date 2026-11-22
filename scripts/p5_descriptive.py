#!/usr/bin/env python3
"""P5 step 4: the descriptive analyses of pre-registration §4 and §7 (configs/p5_descriptive_v1.yaml; D-107).

No hypothesis test, no Holm correction. Same inputs and the same checks as scripts/p5_evaluate.py (its `prepare`), on
every rung of the ladder, plus:
  - selective accuracy and realised coverage at the confidence threshold that keeps 80% of the R0 VALIDATION images
    (frozen with the models; re-audit L9), per model unit (ensemble) and per seed;
  - worst group on each F3 rung: class x Einstein-radius tercile (radii from the rung's sealed, hash-checked sidecar
    files), accuracy and confidence gap;
  - paired flips between R0 and each F3 severity;
  - the ideal-observer ceiling Phi(S/N / 2) for "class c or no substructure" beside the models' two-class accuracy,
    with the prior-aware S/N; on rungs with a line of sight its unknown-line-of-sight version, the t*-INFLATED headline
    estimate (images without a finite t* are flagged and counted, not reported; §4, D-057); the oracle S/N on the same
    lenses as a looser bound; real-galaxy rungs labelled optimistic (minimal nuisance set) and instrument rungs as
    computed on the instrument's own grid (upper bound), as §4 says;
  - the lensing-blind floor: a multinomial logistic model on the scalar statistics of configs/p4_lensing_blind_v1.yaml,
    fitted on the R0 TRAINING images (re-rendered block by block; their digest must equal the one recorded before the
    tag), evaluated on every rung beside the models' accuracy.
Runs only after both tags (every sealed rung is opened through lenser.seal.open_sealed_set; the descriptive config
must equal its version at models-frozen-v1, the lensing-blind spec, training config and training hashes their versions
at prereg-v1). Full run on the Mac with 4 workers: about 12 minutes of rendering, 5 minutes of image statistics and the
loading of 21 sealed rungs (about 25 minutes in all).

Usage: python scripts/p5_descriptive.py --predict results/p5/predict_v1.json \
         --training results/kaggle/p4_final_v1/<run>/results.json --info <six information results> \
         --out results/p5/descriptive_v1.json
"""

from __future__ import annotations

import argparse
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import yaml

CONFIG = Path("configs/p5_descriptive_v1.yaml")
TRAIN_DATA = Path("configs/p4_final_data_v1.yaml")
TRAIN_HASHES = Path("results/p4/final_data_hashes_v1.json")


def _evaluate_module():
    spec = spec_from_file_location("p5_evaluate_desc", Path(__file__).resolve().parent / "p5_evaluate.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def statistics_in_chunks(images, spec: dict, chunk: int = 1000) -> np.ndarray:
    """lenser.confirmatory.image_statistics, a chunk at a time (a rung in float64 at once would take 1.35 GB)."""
    from lenser import confirmatory as C

    return np.concatenate([C.image_statistics(images[a:a + chunk], spec) for a in range(0, len(images), chunk)])


def training_features(cfg: dict, recorded_digest: str, spec: dict, workers: int, block: int,
                      log=print) -> tuple[np.ndarray, np.ndarray]:
    """Lensing-blind statistics of the R0 training split of `cfg` (configs/p4_final_data_v1.yaml as tagged), rendered
    block by block; refuses unless the rendered images reproduce `recorded_digest` (recorded before the tag)."""
    from lenser.data import digest, iter_sim_split_blocks
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    settings = SimSettings.from_dict(cfg.get("overrides") or {}, base=PRESETS[cfg["preset"]]).to_dict()
    sp = cfg["splits"]["train"]
    feats, labels, hashes = [], [], []
    for c, start, X, h in iter_sim_split_blocks(settings, int(cfg["base_seed"]), int(sp["split_id"]),
                                                int(sp["n_per_class"]), workers=workers, block=block):
        feats.append(statistics_in_chunks(X, spec))
        labels += [c] * len(X)
        hashes += h
        log(f"training block class {c} start {start}: {len(X)} images")
    if digest(hashes) != recorded_digest:
        raise SystemExit("re-rendered R0 training images differ from the hashes recorded before the tag")
    return np.concatenate(feats), np.asarray(labels)


def los_vectors(info_docs: list[dict], rungs: list[str], measure: str, n_per_class: int) -> dict:
    """rung -> per-row values of `measure` (canonical rows, NaN where not computed) for the rungs whose information
    run records it (the line-of-sight rungs)."""
    from lenser.sim.deeplense_like import CLASSES

    out = {}
    for doc in info_docs:
        for r, v in doc["results"]["variants"].items():
            if r not in rungs:
                continue
            for cls, c in v["classes"].items():
                if measure not in c["per_image"]:
                    continue
                vec = out.setdefault(r, np.full(len(CLASSES) * n_per_class, np.nan))
                vals = np.array([np.nan if x is None else x for x in c["per_image"][measure]], dtype=np.float64)
                k = CLASSES.index(cls)
                vec[k * n_per_class: k * n_per_class + len(vals)] = vals
    return out


def rung_notes(ladder: dict) -> dict:
    """rung -> what the plan (§4) says about its information limit: line of sight unknown, minimal nuisance set
    (real-galaxy sources and their twins: optimistic), computed on the instrument's own grid (upper bound)."""
    from lenser import ladder as L

    out = {}
    for r in ladder["rungs"]:
        g = L.rung(ladder, r)
        out[r] = {"line_of_sight": float(g.settings.pyhalo_los_normalization) > 0,
                  "minimal_nuisance": g.settings.source_model in ("cosmos", "cosmos_twin"),
                  "instrument_grid": g.instrument is not None}
    return out


def run(d: dict, cfg: dict, rung_loader, blind_train: tuple[np.ndarray, np.ndarray], spec: dict, los: dict,
        notes: dict, log=print) -> dict:
    """All descriptive analyses on prepared inputs (p5_evaluate.prepare). rung_loader(rung, meta_keys) returns the
    sealed rung (lenser.evaluate.load_sealed_rung); los: rung -> line-of-sight yardstick rows (los_vectors); notes:
    rung_notes(ladder). Every rung with a line of sight must have line-of-sight values and no other rung may."""
    from lenser import confirmatory as C
    from lenser import descriptive as D
    from lenser import evaluate as E
    from lenser.sim.deeplense_like import CLASSES

    family, s, idx = d["family"], d["store"], d["rung_index"]
    lens = np.asarray(idx["R0"]["lens"])
    y = np.asarray(idx["R0"]["labels"]).astype(int)
    for r, ix in idx.items():         # every rung holds the same lenses in the same rows (as in p5_secondary)
        if not (np.array_equal(ix["labels"], y) and np.array_equal(ix["lens"], lens)):
            raise ValueError(f"rung {r}: rows are not the same lenses in the same order as R0")
    probs = E._unwrap(s["probs"], lens, "descriptive")
    probs_seeds = E._unwrap(s["probs_seeds"], lens, "descriptive")
    info = E._unwrap(d["info"], lens, "descriptive")
    units, rungs, ref = list(family["model_units"]), list(d["rungs"]), cfg["reference_rung"]
    seeds = sorted({k[1] for k in probs_seeds})
    B = int(cfg["bootstrap_resamples"])
    io = cfg["ideal_observer"]
    no_sub = CLASSES.index("no_sub")
    if no_sub != 0:
        raise ValueError("the descriptive code assumes class 0 is no_sub")
    want_los = {r for r in rungs if notes[r]["line_of_sight"]}
    if set(los) & set(rungs) != want_los:
        raise SystemExit(f"line-of-sight values must exist exactly for the rungs with a line of sight {sorted(want_los)}; "
                         f"found {sorted(set(los) & set(rungs))}")
    out = {"selective": {}, "worst_group": {}, "flips": {}, "ideal_observer": {}, "model_accuracy": {}}

    log("selective accuracy at the frozen threshold ...")
    cov = float(cfg["abstention_coverage"])
    for u in units:
        th = D.frozen_threshold(s["val_probs"][u], cov)
        out["selective"][u] = {"threshold": th, "ensemble": D.selective_rows({r: probs[(u, r)] for r in rungs}, y, th),
                               "seeds": {}}
        for sd in seeds:
            ths = D.frozen_threshold(s["val_probs_seeds"][(u, sd)], cov)
            out["selective"][u]["seeds"][str(sd)] = {
                "threshold": ths, "rungs": D.selective_rows({r: probs_seeds[(u, sd, r)] for r in rungs}, y, ths)}
        out["model_accuracy"][u] = {r: float(np.mean(probs[(u, r)].argmax(axis=1) == y)) for r in rungs}

    log("worst group and flips on F3 ...")
    wg = cfg["worst_group"]
    for r in wg["rungs"]:
        data = rung_loader(r, (wg["key"],))
        if not np.array_equal(np.asarray(data["lens"]), lens):
            raise ValueError(f"{r}: sealed rows differ from the prepared rows")
        t = np.asarray(data["meta"][wg["key"]], dtype=np.float64)
        del data
        out["worst_group"][r] = {u: {"ensemble": D.worst_group(probs[(u, r)], y, t, int(wg["n_groups"])),
                                     "seeds_worst": {str(sd): D.worst_group(probs_seeds[(u, sd, r)], y, t,
                                                                            int(wg["n_groups"]))["worst"]
                                                     for sd in seeds}}
                                 for u in units}
    for r in cfg["flips"]["rungs"]:
        out["flips"][r] = {u: {"ensemble": D.flip_rows(probs[(u, ref)], probs[(u, r)], y),
                               "seeds": {str(sd): D.flip_rows(probs_seeds[(u, sd, ref)], probs_seeds[(u, sd, r)], y)
                                         for sd in seeds}}
                           for u in units}

    log("ideal-observer ceiling ...")
    for r in rungs:
        if r in want_los:
            yard, name = los[r], io["yardstick_los"]
        else:
            yard, name = info[(r, io["yardstick"])], io["yardstick"]
        upper, nonlin = info[(r, io["upper"])], info[(r, io["nonlinearity"])]
        upper_same = np.where(np.isfinite(yard), upper, np.nan)       # the oracle on the same lenses (QA D107 L2)
        out["ideal_observer"][r] = {"yardstick": name, **notes[r], "classes": {}}
        for cls in (1, 2):
            computed = np.isfinite(upper[y == cls])
            flagged = int(np.sum(computed & ~np.isfinite(yard[y == cls])))     # e.g. no finite t* (§4)
            if not np.isfinite(yard[y == cls]).any():
                out["ideal_observer"][r]["classes"][CLASSES[cls]] = {"n_computed": int(computed.sum()),
                                                                     "n_flagged": flagged, "ceiling": None}
                continue
            base = D.ideal_observer_rows(probs[(units[0], r)], y, yard, cls, nonlin, float(io["nonlinear_cut"]))
            up = D.ideal_observer_rows(probs[(units[0], r)], y, upper_same, cls)
            row = {"n_computed": int(computed.sum()), "n_flagged": flagged,
                   "n_with_information": base["n_with_information"], "ceiling": base["ceiling"],
                   "ceiling_oracle": up["ceiling"], "snr_median": base["snr_median"],
                   "share_nonlinear": base["share_nonlinear"],
                   "n_nonlinearity_undefined": base.get("n_nonlinearity_undefined"), "models": {}}
            for u in units:
                e = D.ideal_observer_rows(probs[(u, r)], y, yard, cls)
                row["models"][u] = {"two_class_accuracy": e["two_class_accuracy"],
                                    "two_class_accuracy_all": e["two_class_accuracy_all"],
                                    "seeds": {str(sd): D.ideal_observer_rows(probs_seeds[(u, sd, r)], y, yard,
                                                                             cls)["two_class_accuracy"]
                                              for sd in seeds}}
            out["ideal_observer"][r]["classes"][CLASSES[cls]] = row

    log("lensing-blind floor ...")
    Ftr, ytr = blind_train
    model = C.fit_logistic(Ftr, ytr, l2=float(spec["l2"]), n_classes=len(CLASSES))
    feats = {}
    for r in rungs:
        data = rung_loader(r, ())
        if not np.array_equal(np.asarray(data["lens"]), lens):
            raise ValueError(f"{r}: sealed rows differ from the prepared rows")
        feats[r] = statistics_in_chunks(data["images"], spec["features"])
        del data
        log(f"{r}: blind features done")
    out["blind_floor"] = {"converged": model["converged"], "n_iter": model["n_iter"], "n_train": int(len(ytr)),
                          "train_accuracy": float(np.mean(C.predict_logistic(model, Ftr).argmax(axis=1) == ytr)),
                          "rungs": D.blind_floor_rows(model, feats, y, B,
                                                      lambda r: C.derive_seed("descriptive", "blind_floor", r))}
    return out


def main(argv: list[str] | None = None) -> int:
    from lenser import evaluate as E
    from lenser import ladder as L
    from lenser import provenance
    from lenser.results_io import read_results, write_results
    from lenser.seal import open_sealed_set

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
    import json
    import subprocess

    cfg = yaml.safe_load((repo / CONFIG).read_text())
    ev = _evaluate_module()
    if cfg != ev._config_at_tag(repo, str(CONFIG), tag="models-frozen-v1"):     # QA D107 M3
        raise SystemExit(f"{CONFIG} differs from its version at models-frozen-v1")
    spec = yaml.safe_load((repo / cfg["blind_floor"]["spec"]).read_text())
    if spec != ev._config_at_tag(repo, cfg["blind_floor"]["spec"]):
        raise SystemExit(f"{cfg['blind_floor']['spec']} differs from its version at prereg-v1")
    if spec.get("train") != {"data": str(TRAIN_DATA), "split": "train"}:
        raise SystemExit(f"the lensing-blind spec must train on {TRAIN_DATA} split train")
    train_cfg = ev._config_at_tag(repo, str(TRAIN_DATA))                      # QA D107 L4: as tagged
    hashes = json.loads(subprocess.run(["git", "-C", str(repo), "show", f"refs/tags/prereg-v1:{TRAIN_HASHES}"],
                                       capture_output=True, text=True, check=True).stdout)
    train_digest = hashes["results"]["splits"]["train"]["digest"]
    prov = provenance.collect(seed=0, config=cfg, dataset_version="sealed ladder p4_ladder_v1 (prereg-v1)",
                              entry_point=__file__, repo_root=repo)
    code_at_start = provenance.code_fingerprint(repo)
    ladder = yaml.safe_load((repo / ev.LADDER).read_text())
    io = cfg["ideal_observer"]
    training = Path(args.training)
    info_paths = [Path(p) for p in args.info]
    d = ev.prepare(repo, Path(args.predict), training, Path(args.training_dir or training.parent), info_paths,
                   allow_dirty=args.allow_dirty, rungs=list(ladder["rungs"]),
                   extra_measures=(io["yardstick"], io["upper"], io["nonlinearity"]))
    los = los_vectors([read_results(p) for p in info_paths], list(ladder["rungs"]), io["yardstick_los"],
                      int(ladder["n_per_class"]))

    def loader(r, meta_keys):
        set_dir = repo / "data" / "sealed" / L.set_name(ladder, r)
        return E.load_sealed_rung(set_dir, ladder, open_sealed_set(set_dir, repo_root=repo), meta_keys=meta_keys)

    bf = cfg["blind_floor"]
    blind = training_features(train_cfg, train_digest, spec["features"], int(bf["workers"]), int(bf["block"]))
    res = {**run(d, cfg, loader, blind, spec, los, rung_notes(ladder)), **d["meta"]}
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    for u, acc in res["model_accuracy"].items():
        print(f"{u}: accuracy on R0 {acc['R0']:.4f}")
    print(f"blind floor on R0: {res['blind_floor']['rungs']['R0']['accuracy']:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
