"""P3 in-distribution baselines: data -> train -> evaluate -> compare with published numbers (D-030).

One config = one dataset (`kaggle_copy` or `sim`) x several models x several seeds. Each (model, seed) is a
resumable chunk (lenser.checkpoint). For each chunk we save the best-validation weights and the validation
and test logits (later phases need them: temperature scaling is fitted on validation logits), and record
metrics. `compare` then checks the pre-stated tolerances against the published numbers in
results/p3/published_baselines.json. Every number in the final results comes from this code.
"""

from __future__ import annotations

import hashlib
import time
from pathlib import Path

import numpy as np

from lenser import metrics, uncertainty
from lenser.data import digest, generate_sim_split, load_folder_dataset, stratified_split

# ------------------------------------------------------------------ data


def find_kaggle_root(search_roots: list[str]) -> Path:
    """First folder under the search roots that contains train/no and val/no (the Kaggle copy layout)."""
    for base in search_roots:
        base = Path(base)
        if not base.exists():
            continue
        for cand in [base, *sorted(p for p in base.rglob("dataset") if p.is_dir())]:
            if (cand / "train" / "no").is_dir() and (cand / "val" / "no").is_dir():
                return cand
    raise FileNotFoundError(f"Kaggle copy (dataset/train/no, dataset/val/no) not found under {search_roots}")


def verify_manifest(root: Path, manifest: Path) -> dict:
    """Every file listed in the manifest exists under root with the same SHA-256 (and nothing is missing)."""
    from lenser.hashing import file_sha256

    bad, n = [], 0
    for line in manifest.read_text().splitlines():
        if not line.strip():
            continue
        sha, _size, rel = line.split(None, 2)
        p = root / rel
        n += 1
        if not p.exists() or file_sha256(p) != sha:
            bad.append(rel)
            if len(bad) > 20:
                break
    if bad:
        raise RuntimeError(f"{len(bad)}+ files differ from the manifest, e.g. {bad[:5]}")
    return {"n_files_verified": n, "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest()}


def prepare_kaggle(cfg: dict, repo: Path, log=print) -> tuple[dict, dict]:
    kc = cfg["kaggle_copy"]
    root = find_kaggle_root(kc["search_roots"])
    info = {"root": str(root)}
    if kc.get("verify_manifest", True):
        info.update(verify_manifest(root, repo / kc["manifest"]))
        log(f"manifest verified: {info['n_files_verified']} files")
    lim = kc.get("limit_per_class")
    X, y, names = load_folder_dataset(root, "train", limit_per_class=lim)
    tr, va = stratified_split(y, float(kc["val_fraction"]), int(kc["split_seed"]))
    Xte, yte, names_te = load_folder_dataset(root, "val", limit_per_class=lim)  # the copy's "val" folder = our test
    data = {"train": (X[tr], y[tr]), "val": (X[va], y[va]), "test": (Xte, yte)}
    from lenser.hashing import array_sha256, assert_disjoint

    assert_disjoint({k: [array_sha256(x) for x in v[0]] for k, v in data.items()})   # audit P3 L3 (rule 4)
    info.update({
        "dataset_version": f"kaggle_lumijek_deeplense:manifest:{info.get('manifest_sha256', 'unverified')[:16]}",
        "file_list_digest": {"train+val": digest(names), "test": digest(names_te)},
        "counts": {k: np.bincount(v[1], minlength=3).tolist() for k, v in data.items()},
        "splits_disjoint_by_content_hash": True,
    })
    return data, info


def prepare_sim(cfg: dict, log=print, keep_hashes: bool = False) -> tuple[dict, dict]:
    """Simulate the config's splits. Optional `sim` keys (P6 fix 3, D-120):
    - registry_name: the registered dataset the splits belong to, when the run's own name differs;
    - conditions: a per-image observing-condition draw rule applied to every split (lenser.data.generate_sim_split);
    - expected_hash_names: {split: name in the expected_hashes file}, when the recorded names differ.
    With expected_hashes, 2 images per class of each split are rendered first and compared with the record, so a
    mismatch stops the run in seconds instead of after the full render."""
    from lenser.hashing import assert_disjoint
    from lenser.registry import check_config_against_registry, load_registry
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    sc = cfg["sim"]
    reg_view = {"name": sc.get("registry_name", cfg["name"]), "base_seed": sc["base_seed"], "splits": sc["splits"]}
    check_config_against_registry(reg_view, load_registry())
    settings = SimSettings.from_dict(sc.get("overrides") or {}, base=PRESETS[sc["preset"]]).to_dict()
    conditions = sc.get("conditions")
    if sc.get("expected_hashes"):
        precheck_recorded_hashes(settings, sc, Path(sc["expected_hashes"]), conditions)
        log("first images of every split reproduce the recorded hashes")
    data, hashes, t0 = {}, {}, time.time()
    for split, spec in sc["splits"].items():
        X, y, h = generate_sim_split(settings, int(sc["base_seed"]), int(spec["split_id"]),
                                     int(spec["n_per_class"]), workers=int(sc.get("workers", 1)), conditions=conditions)
        data[split], hashes[split] = (X, y), h
        log(f"simulated {split}: {len(X)} images")
    assert_disjoint(hashes)
    d = digest([f"{k}:{x}" for k in sorted(hashes) for x in hashes[k]])
    info = {"settings": settings, "seconds_to_generate": time.time() - t0, "image_hash_digest": d,
            "splits_disjoint_by_content_hash": True,
            "dataset_version": f"lenser.sim:{sc['preset']}:{cfg['name']}:{d[:16]}",
            "counts": {k: np.bincount(v[1], minlength=3).tolist() for k, v in data.items()}}
    if conditions is not None:
        info["conditions"] = conditions
    if sc.get("expected_hashes"):
        info["matches_recorded_hashes"] = check_recorded_hashes(hashes, sc, Path(sc["expected_hashes"]))
    if keep_hashes:                     # the caller needs them for its own leakage check (P6 fix 4) and pops them
        info["hashes"] = hashes
    return data, info


def _recorded_splits(sc: dict, recorded_path: Path) -> dict:
    """The recorded entry of each of the config's splits (renamed through expected_hash_names if given)."""
    from lenser.results_io import read_results

    res = read_results(recorded_path)["results"]
    rec = res["splits"] if "splits" in res else res["sets"]      # stage-1 records use "splits", stage 2 "sets" (D-140)
    names = sc.get("expected_hash_names") or {k: k for k in sc["splits"]}
    if set(names) != set(sc["splits"]):
        raise SystemExit(f"expected_hash_names {sorted(names)} must name exactly the splits {sorted(sc['splits'])}")
    if not sc.get("expected_hash_names") and set(rec) != set(sc["splits"]):
        raise SystemExit(f"splits {sorted(sc['splits'])} differ from the recorded {sorted(rec)} ({recorded_path})")
    missing = sorted(v for v in names.values() if v not in rec)
    if missing:
        raise SystemExit(f"{missing} are not recorded in {recorded_path}")
    return {split: rec[names[split]] for split in sc["splits"]}


def precheck_recorded_hashes(settings: dict, sc: dict, recorded_path: Path, conditions: dict | None = None,
                             n_check: int = 2) -> None:
    """Render the first n_check images per class of every split and compare them with the recorded hashes."""
    from lenser.sim.deeplense_like import CLASSES

    rec = _recorded_splits(sc, recorded_path)
    for split, spec in sc["splits"].items():
        if "hashes" not in rec[split]:          # a record with digests only: the full check after the render decides
            continue
        n = int(spec["n_per_class"])
        if int(rec[split]["n"]) != 3 * n or int(rec[split]["split_id"]) != int(spec["split_id"]):
            raise SystemExit(f"{split}: the config's split ({spec}) is not the recorded one (n {rec[split]['n']}, "
                             f"split_id {rec[split]['split_id']}) in {recorded_path}")
        _, _, h = generate_sim_split(settings, int(sc["base_seed"]), int(spec["split_id"]), n_check, workers=1,
                                     conditions=conditions)
        want = [x for c in range(len(CLASSES)) for x in rec[split]["hashes"][c * n:c * n + n_check]]
        if h != want:
            raise SystemExit(f"{split}: the first images do not reproduce the recorded hashes in {recorded_path} "
                             "(package versions differ from the render probe?)")


def prepare_npz(cfg: dict, repo: Path, search_roots: list, log=print) -> tuple[dict, dict]:
    """Pre-rendered splits (stage 2, D-140): each split names a stored set of scripts/p6_stage2_data.py and its
    committed record. The file is found under `search_roots`, its SHA-256 must equal the record's, and its image
    hashes must equal the recorded list; the record must come from a clean run. Splits must be disjoint by hash."""
    from lenser.hashing import assert_disjoint, file_sha256
    from lenser.results_io import read_results

    data, hashes, files = {}, {}, {}
    for split, spec in cfg["npz"]["splits"].items():
        doc = read_results(repo / spec["record"])
        if doc["provenance"].get("git_dirty"):
            raise SystemExit(f"{spec['record']} is marked dirty")
        rec = doc["results"]["sets"][spec["set"]]
        name = f"{spec['set']}.npz"
        found = [p for r in search_roots if Path(r).exists() for p in Path(r).rglob(name)]
        if len(found) != 1:
            raise SystemExit(f"expected exactly one {name} under {search_roots}, found {[str(p) for p in found]}")
        sha = file_sha256(found[0])
        if sha != rec["file"]["sha256"]:
            raise SystemExit(f"{found[0]}: SHA-256 differs from {spec['record']}")
        with np.load(found[0]) as z:
            h = [str(x) for x in z["hashes"]]
            if h != rec["hashes"] or digest(h) != rec["digest"]:
                raise SystemExit(f"{found[0]}: image hashes differ from {spec['record']}")
            data[split] = (z["images"], z["labels"].astype(np.int64))
        hashes[split], files[split] = h, {"path": str(found[0]), "sha256": sha, "record": spec["record"]}
        log(f"loaded {split}: {len(h)} images from {found[0].name}")
    assert_disjoint(hashes)
    d = digest([f"{k}:{x}" for k in sorted(hashes) for x in hashes[k]])
    info = {"files": files, "image_hash_digest": d, "splits_disjoint_by_content_hash": True,
            "dataset_version": f"npz:{cfg['name']}:{d[:16]}",
            "counts": {k: np.bincount(v[1], minlength=3).tolist() for k, v in data.items()},
            "matches_recorded_hashes": True}
    return data, info


def check_recorded_hashes(hashes: dict[str, list[str]], sc: dict, recorded_path: Path) -> str:
    """The images just simulated are exactly the ones whose content hashes were recorded before the pre-registration
    tag (scripts/p4_training_hashes.py, D-061; for fix 3 scripts/p4_fix_data_hashes.py, D-078): same splits, split
    ids, counts and per-split digest. Otherwise the leakage check against the sealed ladder would not describe the
    data the models were trained on (D-076)."""
    rec = _recorded_splits(sc, recorded_path)
    if set(rec) != set(hashes):
        raise SystemExit(f"splits {sorted(hashes)} differ from the recorded {sorted(rec)} ({recorded_path})")
    for split, h in hashes.items():
        r = rec[split]
        if (int(r["split_id"]), int(r["n"])) != (int(sc["splits"][split]["split_id"]), len(h)) or r["digest"] != digest(h):
            raise SystemExit(f"{split}: simulated images do not reproduce the recorded hashes in {recorded_path}")
    return str(recorded_path)


# ------------------------------------------------------------------ one run


def _timm_version() -> str | None:
    """The ViT models come from timm, so its version is part of where a chunk was trained (D-085 check L-4)."""
    try:
        from importlib.metadata import version
        return version("timm")
    except Exception:
        return None


def run_one(model_name: str, seed: int, data: dict, train_cfg: dict, out: Path, device, pretrained: bool = True,
            log=print) -> dict:
    import torch

    import platform as _platform

    from lenser.models import build_model, n_parameters, state_sha256, uses_pretrained
    from lenser.train import TrainConfig, predict_logits, train_model

    tc = TrainConfig(**train_cfg)
    torch.manual_seed(seed)
    model = build_model(model_name, pretrained=pretrained)
    init_hash = state_sha256(model)
    (Xtr, ytr), (Xva, yva) = data["train"], data["val"]
    has_test = "test" in data      # the P4 final models have none: their test sets are the sealed ladder (D-076)
    t0 = time.time()
    hist = train_model(model, Xtr, ytr, Xva, yva, tc, seed, device, log=log)
    train_seconds = time.time() - t0
    lv = predict_logits(model, Xva, hist["input_mean"], hist["input_std"], device)
    temperature = uncertainty.fit_temperature(lv, yva)
    tag = f"{model_name}__s{seed}"
    (out / "logits").mkdir(parents=True, exist_ok=True)
    (out / "models").mkdir(parents=True, exist_ok=True)
    logits_path, model_path = out / "logits" / f"{tag}.npz", out / "models" / f"{tag}.pt"
    arrays = {"val_logits": lv, "val_labels": yva}
    if has_test:
        Xte, yte = data["test"]
        lt = predict_logits(model, Xte, hist["input_mean"], hist["input_std"], device)
        arrays.update(test_logits=lt, test_labels=yte)
    np.savez_compressed(logits_path, **arrays)
    torch.save({"state_dict": model.state_dict(), "model_name": model_name, "input_mean": hist["input_mean"],
                "input_std": hist["input_std"]}, model_path)
    from lenser.hashing import file_sha256

    payload = {
        "model": model_name, "seed": seed, "train_config": tc.to_dict(), "pretrained": uses_pretrained(model_name, pretrained),
        # where THIS chunk was trained: a split run's results file is written by another session (re-check 2026-11-21)
        "trained_on": {"device": str(device), "platform": _platform.platform(), "torch": torch.__version__,
                       "timm": _timm_version(),
                       **({"gpu": torch.cuda.get_device_name(0)} if getattr(device, "type", "") == "cuda" else {})},
        "n_parameters": n_parameters(model), "init_state_sha256": init_hash, "final_state_sha256": state_sha256(model),
        "best_epoch": hist["best_epoch"], "history": hist["history"], "train_seconds": train_seconds,
        "input_mean": hist["input_mean"], "input_std": hist["input_std"],
        "val": metrics.summary(metrics.softmax(lv), yva),
        "temperature_from_val": temperature,
        "files": {"logits": {"path": f"logits/{tag}.npz", "sha256": file_sha256(logits_path)},
                  "model": {"path": f"models/{tag}.pt", "sha256": file_sha256(model_path)}},
    }
    if has_test:
        payload.update({
            "test": metrics.summary(metrics.softmax(lt), yte),
            # candidate estimators (descriptive until P4 fixes the confirmatory ones); temperature is fitted on
            # validation logits only and then applied to the test logits
            "test_uncertainty": uncertainty.summary(metrics.softmax(lt), yte),
            "test_after_temperature": {**metrics.summary(uncertainty.apply_temperature(lt, temperature), yte),
                                       **uncertainty.summary(uncertainty.apply_temperature(lt, temperature), yte)},
        })
    return payload


# ------------------------------------------------------------------ aggregate and compare


def aggregate(chunks: list[dict]) -> dict:
    """Mean and SD over seeds per model, of the test metrics (or, for runs without a test split, the validation
    metrics; keys say which)."""
    out: dict[str, dict] = {}
    for c in chunks:
        part = "test" if "test" in c else "val"
        a = out.setdefault(c["model"], {"seeds": [], "split": part, f"{part}_accuracy": [], f"{part}_macro_auc": [],
                                        f"{part}_nll": [], f"{part}_ece_15": []})
        if a["split"] != part:
            raise ValueError(f"model {c['model']}: some chunks have a test split and some do not")
        a["seeds"].append(c["seed"])
        a[f"{part}_accuracy"].append(c[part]["accuracy"])
        a[f"{part}_macro_auc"].append(c[part]["macro_auc"])
        a[f"{part}_nll"].append(c[part]["nll"])
        a[f"{part}_ece_15"].append(c[part]["ece_15_equal_width"])
    for a in out.values():
        part = a["split"]
        for k in (f"{part}_accuracy", f"{part}_macro_auc", f"{part}_nll", f"{part}_ece_15"):
            v = np.asarray(a[k], dtype=float)
            a[k + "_mean"] = float(v.mean())
            a[k + "_sd"] = float(v.std(ddof=1)) if len(v) > 1 else 0.0
    return out


def compare(comparisons: list[dict], agg: dict, published: dict) -> list[dict]:
    """Apply each pre-stated tolerance. Accuracy in percent points; AUC absolute."""
    res = []
    for c in comparisons:
        ours = agg.get(c["ours_model"])
        if ours is None:
            res.append({"id": c["id"], "status": "NOT RUN"})
            continue
        acc_pp = 100.0 * ours["test_accuracy_mean"]
        row = {"id": c["id"], "ours_model": c["ours_model"], "ours_accuracy_percent_mean": acc_pp,
               "ours_macro_auc_mean": ours["test_macro_auc_mean"], "n_seeds": len(ours["seeds"])}
        p = c["published"]
        if p["kind"] == "domain_adaptation":
            ref = [r for r in published["domain_adaptation"] if r["model"] == p["model"] and r["tested_on"] == p["tested_on"]]
            if len(ref) != 1:
                raise ValueError(f"{c['id']}: expected one published row, found {len(ref)}")
            ref = ref[0]
            d_acc, d_auc = acc_pp - ref["accuracy_percent"], ours["test_macro_auc_mean"] - ref["auroc"]
            ok = abs(d_acc) <= c["tolerance"]["accuracy_pp"] and abs(d_auc) <= c["tolerance"]["auc"]
            row.update({"published_accuracy_percent": ref["accuracy_percent"], "published_auroc": ref["auroc"],
                        "published_source_line": ref["source_line"], "delta_accuracy_pp": d_acc, "delta_auc": d_auc})
        elif p["kind"] == "accuracy_median":
            accs = sorted(r["accuracy_percent"] for r in published["transformers_supervised"]
                          if r["dataset"] == p["dataset"] and r["accuracy_percent"] >= p["exclude_below_percent"])
            if not accs:
                raise ValueError(f"{c['id']}: no published rows left after exclusion")
            mid = len(accs) // 2
            med = accs[mid] if len(accs) % 2 else (accs[mid - 1] + accs[mid]) / 2
            d_acc = acc_pp - med
            ok = abs(d_acc) <= c["tolerance"]["accuracy_pp"]
            row.update({"published_median_percent": med, "published_n_models_used": len(accs),
                        "published_excluded_below_percent": p["exclude_below_percent"], "delta_accuracy_pp": d_acc})
        elif p["kind"] == "accuracy_range":
            s = published["transformers_accuracy_summary"][p["dataset"]]
            lo, hi = s["min"] - c["tolerance"]["accuracy_pp_outside_range"], s["max"] + c["tolerance"]["accuracy_pp_outside_range"]
            ok = lo <= acc_pp <= hi
            row.update({"published_range_percent": [s["min"], s["max"]], "published_n_models": s["n"],
                        "allowed_range_percent": [lo, hi]})
        else:
            raise ValueError(f"unknown comparison kind {p['kind']!r}")
        row["status"] = "WITHIN TOLERANCE" if ok else "OUTSIDE TOLERANCE (must be explained)"
        res.append(row)
    return res


# ------------------------------------------------------------------ the whole job


def _restore(source: Path, out: Path, stamp: dict, log=print) -> None:
    """Copy finished chunks (same stamp) and their logits/model files from a previous run's output."""
    import shutil

    from lenser.checkpoint import read_stamp

    for prev in sorted(source.rglob("checkpoints/*.json")):
        target = out / "checkpoints" / prev.name
        if target.exists() or read_stamp(prev) != stamp:
            continue
        run_dir = prev.parent.parent
        tag = prev.stem
        for sub, ext in (("logits", ".npz"), ("models", ".pt")):
            src = run_dir / sub / f"{tag}{ext}"
            if not src.exists():
                break
        else:
            for sub, ext in (("logits", ".npz"), ("models", ".pt")):
                (out / sub).mkdir(parents=True, exist_ok=True)
                shutil.copy2(run_dir / sub / f"{tag}{ext}", out / sub / f"{tag}{ext}")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(prev, target)
            log(f"restored chunk {tag}")


def time_left_for_chunk(elapsed: float, chunk_seconds: list[float], max_seconds: float, margin: float = 1.1) -> bool:
    """Start another chunk only if it can finish inside the budget, judged by the longest chunk finished in this
    session (QA 2026-11-23 S1); before any chunk has finished, only the elapsed time is checked."""
    longest = max(chunk_seconds) if chunk_seconds else 0.0
    return elapsed + margin * longest <= max_seconds


def run_job(config_path: str, repo: Path, out: Path, entry_point: Path, restore_from: Path | None = None,
            allow_dirty: bool = False, device: str = "auto", log=print, only: list[str] | None = None) -> Path | None:
    """Train every (model, seed) chunk of the config, then write <out>/results.json.

    only: train just these chunk ids ("<model>__s<seed>") in this session (a run split across Kaggle sessions,
    D-081). Chunks restored from `restore_from` count as done. results.json is written only when EVERY chunk of the
    config is done, so a partial session leaves checkpoints and returns None; a later session (or an assembly run
    with only=[]) restores all chunks and writes the results file. All sessions must run the same commit and config,
    because restored chunks must carry the same stamp.
    """
    import platform

    import yaml

    from lenser import provenance
    from lenser.checkpoint import ChunkCheckpoint, make_stamp
    from lenser.results_io import read_results, write_results
    from lenser.train import pick_device

    t_start = time.monotonic()
    cfg = yaml.safe_load((repo / config_path).read_text())
    out.mkdir(parents=True, exist_ok=True)
    if cfg["dataset"] == "kaggle_copy":
        cfg_k = dict(cfg)
        cfg_k["kaggle_copy"] = dict(cfg["kaggle_copy"])
        cfg_k["kaggle_copy"]["search_roots"] = [r if Path(r).is_absolute() else str(repo / r)
                                                for r in cfg["kaggle_copy"]["search_roots"]]
        data, info = prepare_kaggle(cfg_k, repo, log=log)
    elif cfg["dataset"] == "sim":
        cfg_s = {**cfg, "sim": dict(cfg["sim"])}
        if cfg["sim"].get("expected_hashes"):
            cfg_s["sim"]["expected_hashes"] = str(repo / cfg["sim"]["expected_hashes"])
        data, info = prepare_sim(cfg_s, log=log)
    elif cfg["dataset"] == "npz":
        data, info = prepare_npz(cfg, repo, [r if Path(r).is_absolute() else str(repo / r) for r in cfg["npz"]["search_roots"]],
                                 log=log)
    else:
        raise ValueError(f"unknown dataset {cfg['dataset']!r}")
    stamp = make_stamp(config_sha256=provenance.config_sha256(cfg), seed=int(cfg["seeds"][0]),
                       git_commit=provenance.git_commit(repo), worktree=provenance.worktree_fingerprint(repo),
                       dataset_version=info["dataset_version"])
    ckpt = ChunkCheckpoint(out / "checkpoints", stamp)
    if restore_from is not None and restore_from.exists():
        _restore(restore_from, out, stamp, log=log)
    dev = pick_device(device)
    ids = [f"{m}__s{s}" for m in cfg["models"] for s in cfg["seeds"]]
    if only is not None:
        unknown = sorted(set(only) - set(ids))
        if unknown:
            raise SystemExit(f"--only names chunks that are not in the config: {unknown}")
    todo = [c for c in ckpt.pending(ids) if only is None or c in only]
    chunk_seconds: list[float] = []
    for cid in todo:
        if not time_left_for_chunk(time.monotonic() - t_start, chunk_seconds, float(cfg.get("max_seconds", 11 * 3600))):
            log("time budget reached; re-run with the previous output attached to resume")
            return None
        t_chunk = time.monotonic()
        model_name, seed = cid.split("__s")
        log(f"--- {cfg['name']}: {cid} on {dev}")
        payload = run_one(model_name, int(seed), data, cfg["train"][model_name], out, dev,
                          pretrained=bool(cfg.get("pretrained", True)), log=log)
        ckpt.save(cid, payload)
        chunk_seconds.append(time.monotonic() - t_chunk)
    missing = ckpt.pending(ids)
    if missing:
        log(f"session done; {len(missing)} chunk(s) of the config still missing: {missing}; results.json not written")
        return None
    chunks = [ckpt.load(c) for c in ids]
    agg = aggregate(chunks)
    published = read_results(repo / "results/p3/published_baselines.json")["results"]
    device_info = {"type": dev.type, "platform": platform.platform()}
    if dev.type == "cuda":
        import torch

        device_info["name"] = torch.cuda.get_device_name(0)
    results = {"data": info, "device": device_info, "chunks": chunks, "aggregate": agg,
               "comparisons": compare(cfg.get("comparisons", []), agg, published)}
    prov = provenance.collect(seed=int(cfg["seeds"][0]), config=cfg, dataset_version=info["dataset_version"],
                              entry_point=entry_point, repo_root=repo,
                              packages=(*provenance.DEFAULT_PACKAGES, "torchvision", "timm", "astropy"))
    path = write_results(out / "results.json", results=results, provenance=prov, allow_dirty=allow_dirty)
    log(f"wrote {path}")
    return path
