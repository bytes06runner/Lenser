#!/usr/bin/env python3
"""P6: predictions of the fix-3 and fix-4 models on every sealed rung (amendment A5; D-124).

As scripts/p5_predict.py, but every rung is opened with lenser.seal.open_sealed_set_for_fixes (which also requires
`fixes-frozen-v1` on a commit after `models-frozen-v1` and every fix model on disk as in FIXES_MANIFEST.json at that
tag) and every model is located with lenser.seal.fix_model_path. Predictions in the loader's canonical order, saved
with each row's lens id:

  <out_dir>/<rung>/<chunk id>.npz   logits (n, 3), labels (n,), lens (n,)

Usage: python scripts/p6_predict_fixes.py configs/p4_ladder_v1.yaml data/cache/p6_fix_logits results/p6/predict_fixes_v1.json
"""

from __future__ import annotations

import argparse
import sys
import time
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import yaml


def _predict_module():
    spec = spec_from_file_location("p5_predict_fixes", Path(__file__).resolve().parent / "p5_predict.py")
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def chunk_id(rel: str) -> str:
    """models/.../<chunk id>.pt -> <chunk id> (e.g. resnet18_pt__s3 for fix 3, dann_resnet18_pt__s1 for fix 4)."""
    return Path(rel).stem


def fix_of(rel: str) -> str:
    return "fix4_dann" if chunk_id(rel).startswith("dann_") else "fix3_augmentation"


def run(ladder_path: Path, repo: Path, out_dir: Path, device_name: str = "auto", log=print) -> dict:
    from lenser import evaluate as E
    from lenser import ladder as L
    from lenser.hashing import file_sha256
    from lenser.seal import fix_model_path, open_sealed_set_for_fixes
    from lenser.train import pick_device, predict_logits

    from lenser.seal import PREREG_V2_TAG, tag_exists

    if not tag_exists(PREREG_V2_TAG, repo):            # plan v2 §8 item 9, D-146, enforced in code (D-148)
        raise SystemExit(f"fix-3 and fix-4 models see no sealed set before the {PREREG_V2_TAG} tag exists")
    pm = _predict_module()
    ladder = yaml.safe_load((repo / ladder_path).read_text())
    device = pick_device(device_name)
    files, t0 = {}, time.time()
    for r in ladder["rungs"]:
        set_dir = repo / "data" / "sealed" / L.set_name(ladder, r)
        opened = open_sealed_set_for_fixes(set_dir, repo)
        data = E.load_sealed_rung(set_dir, ladder, opened)
        images_sha = pm.array_sha256(data["images"])
        for rel in sorted(opened["fix_models"]):
            model, mean, std, recorded = pm.load_frozen(fix_model_path(rel, opened, repo), device)
            if recorded != "resnet18_pt":
                raise ValueError(f"{rel}: checkpoint says {recorded!r}, the registered fixes use resnet18_pt")
            logits = predict_logits(model, data["images"], mean, std, device)
            cid = chunk_id(rel)
            path = out_dir / r / f"{cid}.npz"
            path.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(path, logits=logits, labels=data["labels"], lens=data["lens"])
            files[f"{r}/{cid}"] = {"path": path.as_posix(), "sha256": file_sha256(path), "n": int(len(logits)),
                                   "fix": fix_of(rel), "model_sha256": opened["fix_models"][rel],
                                   "images_sha256": images_sha}
        log(f"{r}: {len(opened['fix_models'])} fix models, {time.time() - t0:.0f} s so far")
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
                              dataset_version="sealed ladder at prereg-v1, fix models at fixes-frozen-v1",
                              entry_point=Path(__file__), repo_root=repo,
                              packages=(*provenance.DEFAULT_PACKAGES, "torchvision"))
    code_at_start = provenance.code_fingerprint(repo)
    res = run(Path(args.ladder), repo, Path(args.out_dir), args.device)
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    print(f"p6_predict_fixes: {len(res['files'])} logits files -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
