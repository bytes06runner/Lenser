#!/usr/bin/env python3
"""P5 step 1: predictions of every frozen model on every sealed rung (pre-registration §10 step 6; D-086).

Only after both tags. Each rung is opened through lenser.seal.open_sealed_set and read with
lenser.evaluate.load_sealed_rung (every file re-hashed against its seal); each model is located through
lenser.seal.frozen_model_path (re-hashed against the manifest at models-frozen-v1). Predictions are made in the
loader's canonical order, never shuffled, and saved with the lens id of every row:

  <out_dir>/<rung>/<model>__s<seed>.npz   logits (n, 3), labels (n,), lens (n,)

The results file lists every logits file with its SHA-256. Runs on the Mac's GPU (MPS) or CUDA; CPU works but is slow.

Usage: python scripts/p5_predict.py configs/p4_ladder_v1.yaml results/p5/logits results/p5/predict_v1.json
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

import numpy as np
import yaml

TAG_RE = re.compile(r"(?P<model>[a-z0-9_]+?)__s(?P<seed>\d+)\.pt$")


def parse_model_file(rel: str) -> tuple[str, int]:
    m = TAG_RE.search(rel)
    if not m:
        raise ValueError(f"cannot read model name and seed from {rel!r}")
    return m.group("model"), int(m.group("seed"))


def array_sha256(a) -> str:
    """SHA-256 of an array's dtype, shape and bytes in C order (the images a model was given, in that row order)."""
    import hashlib

    a = np.ascontiguousarray(a)
    h = hashlib.sha256(f"{a.dtype.str}|{a.shape}|".encode())
    h.update(a.tobytes())
    return h.hexdigest()


def load_frozen(path: Path, device):
    import torch

    from lenser.models import build_model

    ck = torch.load(path, map_location="cpu", weights_only=False)
    model = build_model(ck["model_name"], pretrained=False)
    model.load_state_dict(ck["state_dict"])
    return model.to(device).eval(), float(ck["input_mean"]), float(ck["input_std"]), ck["model_name"]


def run(ladder_path: Path, repo: Path, out_dir: Path, device_name: str = "auto", rungs: list[str] | None = None,
        log=print) -> dict:
    from lenser import evaluate as E
    from lenser import ladder as L
    from lenser.hashing import file_sha256
    from lenser.seal import frozen_model_path, open_sealed_set
    from lenser.train import pick_device, predict_logits

    ladder = yaml.safe_load((repo / ladder_path).read_text())
    device = pick_device(device_name)
    files, t0 = {}, time.time()
    for r in (rungs or list(ladder["rungs"])):
        set_dir = repo / "data" / "sealed" / L.set_name(ladder, r)
        opened = open_sealed_set(set_dir, repo_root=repo)
        data = E.load_sealed_rung(set_dir, ladder, opened)
        images_sha = array_sha256(data["images"])     # lets the evaluation check the row order (QA 2026-11-21 L-1)
        for rel in sorted(opened["frozen_models"]):
            name, seed = parse_model_file(rel)
            model, mean, std, recorded = load_frozen(frozen_model_path(rel, opened, repo), device)
            if recorded != name:
                raise ValueError(f"{rel}: file name says {name!r}, checkpoint says {recorded!r}")
            logits = predict_logits(model, data["images"], mean, std, device)
            path = out_dir / r / f"{name}__s{seed}.npz"
            path.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(path, logits=logits, labels=data["labels"], lens=data["lens"])
            files[f"{r}/{name}__s{seed}"] = {"path": path.as_posix(), "sha256": file_sha256(path), "n": int(len(logits)),
                                             "model_sha256": opened["frozen_models"][rel], "images_sha256": images_sha}
        log(f"{r}: {len(opened['frozen_models'])} models, {time.time() - t0:.0f} s so far")
    return {"device": str(device), "files": files, "seconds": time.time() - t0}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ladder")
    ap.add_argument("out_dir")
    ap.add_argument("out")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    prov = provenance.collect(seed=0, config={"ladder": args.ladder, "out_dir": args.out_dir},
                              dataset_version="sealed ladder at prereg-v1, models at models-frozen-v1",
                              entry_point=Path(__file__), repo_root=repo,
                              packages=(*provenance.DEFAULT_PACKAGES, "torchvision", "timm"))
    res = run(Path(args.ladder), repo, Path(args.out_dir), args.device)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"p5_predict: {len(res['files'])} logits files -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
