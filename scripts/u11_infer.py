#!/usr/bin/env python3
"""U11 step 2: run every frozen model on the prepared real samples and on A3's comparison rungs (D-102).

Only after both tags (the frozen models are located through lenser.seal.frozen_model_path, opened via the R0 seal).

Usage: python scripts/u11_infer.py configs/u11_protocol_v1.yaml results/u11/prepared_v1.json \
         results/u11/infer_v1.json --out-dir data/u11/infer [--device mps]

For each frozen model it saves, per real sample and variant: the logits of the 8 rotation/flip views and the
penultimate features of the unrotated view; per comparison rung (A3 `also_on`): the same on the sealed images (opened
through the seal); and on the R0 VALIDATION images (re-rendered from their registered seeds and checked against the
hashes recorded before the tag): logits and features, from which the analysis fits the Mahalanobis scorer. Every
prepared input file is re-hashed against the preparation record first. Nothing here computes a summary.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import yaml

VARIANTS = ("primary", "raw", "clip")


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def logits_and_features(model, X: np.ndarray, mean: float, std: float, device, batch_size: int = 256):
    """Logits and the input of the model's last linear layer (its penultimate features), in the order of X."""
    import torch
    import torch.nn as nn

    last = [m for m in model.modules() if isinstance(m, nn.Linear)][-1]
    feats = []
    hook = last.register_forward_hook(lambda mod, inp, out: feats.append(inp[0].detach().float().cpu().numpy()))
    model.eval()
    outs = []
    try:
        with torch.no_grad():
            for a in range(0, len(X), batch_size):
                xb = torch.from_numpy(np.ascontiguousarray(X[a:a + batch_size], dtype=np.float32)).unsqueeze(1)
                outs.append(model(((xb - mean) / std).to(device)).float().cpu().numpy())
    finally:
        hook.remove()
    if not outs:
        return np.zeros((0, 3), np.float32), np.zeros((0, last.in_features), np.float32)
    return np.concatenate(outs), np.concatenate(feats)


def view_stack(X: np.ndarray) -> np.ndarray:
    """(n, h, w) -> (8, n, h, w): the 8 views of lenser.u11.dihedral_views, applied to every image."""
    out = []
    for flip in (False, True):
        base = X[:, :, ::-1] if flip else X
        out += [np.rot90(base, k, axes=(1, 2)) for k in range(4)]
    return np.stack(out)


def run_views(model, X: np.ndarray, mean: float, std: float, device) -> dict:
    """Logits of all 8 views (8, n, 3) and features of view 0 (the image as observed)."""
    V = view_stack(X)
    logits, feats0 = [], None
    for k in range(8):
        z, f = logits_and_features(model, V[k], mean, std, device)
        logits.append(z)
        if k == 0:
            feats0 = f
    return {"logits_views": np.stack(logits), "features": feats0}


def r0_validation(repo: Path, log=print) -> tuple[np.ndarray, np.ndarray]:
    """The R0 validation images of the final models, re-rendered and checked against the digest recorded before the
    tag (results/p4/final_data_hashes_v1.json)."""
    from lenser.data import digest, generate_sim_split
    from lenser.results_io import read_results
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    cfg = yaml.safe_load((repo / "configs/p4_final_models_v1.yaml").read_text())
    sc = cfg["sim"]
    settings = SimSettings.from_dict(sc.get("overrides") or {}, base=PRESETS[sc["preset"]]).to_dict()
    spec = sc["splits"]["val"]
    X, y, h = generate_sim_split(settings, int(sc["base_seed"]), int(spec["split_id"]), int(spec["n_per_class"]),
                                 workers=4)
    rec = read_results(repo / sc["expected_hashes"])["results"]["splits"]["val"]
    if digest(h) != rec["digest"]:
        raise SystemExit("re-rendered R0 validation images differ from the hashes recorded before the tag")
    log(f"R0 validation: {len(X)} images re-rendered, digest matches")
    return X, y


def main(argv: list[str] | None = None) -> int:
    from lenser import evaluate as E
    from lenser import ladder as L
    from lenser import provenance
    from lenser.results_io import read_results, write_results
    from lenser.seal import frozen_model_path, open_sealed_set
    from lenser.train import pick_device

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("protocol")
    ap.add_argument("prepared")
    ap.add_argument("out")
    ap.add_argument("--out-dir", default="data/u11/infer")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(__file__).resolve().parents[1]
    out_dir = repo / args.out_dir
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists: results are never overwritten")
    proto = yaml.safe_load(Path(args.protocol).read_text())
    prov = provenance.collect(seed=0, config=proto, dataset_version="U11 real images (A3)", entry_point=__file__)
    ladder = yaml.safe_load((repo / "configs/p4_ladder_v1.yaml").read_text())
    prepared = read_results(Path(args.prepared))["results"]
    samples = {}
    for name, rec in prepared.items():
        if not isinstance(rec, dict) or "sha256" not in rec:
            continue
        path = Path(rec["path"])
        if _sha(path) != rec["sha256"]:
            raise SystemExit(f"{path}: differs from the preparation record")
        with np.load(path) as z:
            samples[name] = {"ids": z["ids"], **{v: z[v] for v in VARIANTS}}
    rungs = {}
    opened_r0 = None
    for r in proto["analyses"]["symmetry"]["also_on"]:
        d = repo / "data" / "sealed" / L.set_name(ladder, r)
        opened = open_sealed_set(d, repo_root=repo)
        opened_r0 = opened_r0 or opened
        data = E.load_sealed_rung(d, ladder, opened)
        rungs[r] = {"images": data["images"], "labels": data["labels"], "lens": data["lens"]}
    Xv, yv = r0_validation(repo)
    pm = _predict_module(repo)
    device = pick_device(args.device)
    files = {}
    for rel in sorted(opened_r0["frozen_models"]):
        name, seed = pm.parse_model_file(rel)
        model, mean, std, recorded = pm.load_frozen(frozen_model_path(rel, opened_r0, repo), device)
        if recorded != name:
            raise ValueError(f"{rel}: file name says {name!r}, checkpoint says {recorded!r}")
        tag = f"{name}__s{seed}"
        z, f = logits_and_features(model, Xv, mean, std, device)
        files[f"r0val/{tag}"] = _save(out_dir / "r0val" / f"{tag}.npz", logits=z, features=f, labels=yv)
        for s, d in samples.items():
            for v in VARIANTS:
                r = run_views(model, d[v], mean, std, device)
                files[f"{s}/{v}/{tag}"] = _save(out_dir / s / v / f"{tag}.npz", ids=d["ids"], **r)
        for rname, d in rungs.items():
            r = run_views(model, d["images"], mean, std, device)
            files[f"rung/{rname}/{tag}"] = _save(out_dir / "rung" / rname / f"{tag}.npz", labels=d["labels"],
                                                 lens=d["lens"], **r)
        print(f"{tag}: done", flush=True)
    write_results(args.out, results={"device": str(device), "files": files,
                                     "prepared": {"path": args.prepared, "sha256": _sha(Path(args.prepared))}},
                  provenance=prov, allow_dirty=args.allow_dirty)
    print(json.dumps({"n_files": len(files)}))
    return 0


def _predict_module(repo: Path):
    from importlib.util import module_from_spec, spec_from_file_location

    spec = spec_from_file_location("p5_predict_u11", repo / "scripts/p5_predict.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _save(path: Path, **arrays) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)
    return {"path": str(path), "sha256": _sha(path)}


if __name__ == "__main__":
    sys.exit(main())
