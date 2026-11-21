"""scripts/p4_freeze_models.py and scripts/p5_predict.py (D-086)."""

import importlib.util
import json

import numpy as np
import pytest

from conftest import REPO_ROOT, load_module

torch_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("torch", "torchvision", "timm")),
                                  reason="needs the ml extra")
freeze = load_module("scripts/p4_freeze_models.py", "p4_freeze_models")
predict = load_module("scripts/p5_predict.py", "p5_predict")


def test_parse_model_file():
    assert predict.parse_model_file("models/p4_final_v1/models/resnet18_pt__s3.pt") == ("resnet18_pt", 3)
    assert predict.parse_model_file("models/x/vit_tiny__s0.pt") == ("vit_tiny", 0)
    with pytest.raises(ValueError):
        predict.parse_model_file("models/x/weights.pt")


def _results(tmp_repo, entry, files, dirty=False, name="p4_final_v1"):
    from lenser import provenance
    from lenser.results_io import write_results

    import shutil
    (tmp_repo / "configs").mkdir(exist_ok=True)
    shutil.copy(REPO_ROOT / "configs/p4_final_models_v1.yaml", tmp_repo / "configs/p4_final_models_v1.yaml")
    prov = provenance.collect(seed=0, config={"name": name}, dataset_version="t", entry_point=entry, repo_root=tmp_repo)
    prov["git_dirty"] = dirty
    chunks = [{"model": m, "seed": s, "files": {"model": {"path": f"models/{m}__s{s}.pt", "sha256": sha}}}
              for (m, s), sha in files.items()]
    path = tmp_repo / "results.json"
    write_results(path, results={"chunks": chunks}, provenance=prov, allow_dirty=True)
    return path


def test_freeze_manifest_checks_hashes_and_completeness(tmp_repo, entry):
    from lenser.hashing import file_sha256

    md = tmp_repo / "models/p4_final_v1"
    (md / "models").mkdir(parents=True)
    files = {}
    for m in ("resnet18", "resnet18_pt", "vit_tiny"):
        for s in range(5):
            p = md / "models" / f"{m}__s{s}.pt"
            p.write_bytes(f"{m}{s}".encode())
            files[(m, s)] = file_sha256(p)
    res = _results(tmp_repo, entry, files)
    man = freeze.manifest_from_results(res, md, tmp_repo)
    assert len(man["models"]) == 15 and all(k.startswith("models/p4_final_v1/models/") for k in man["models"])
    (md / "models/vit_tiny__s4.pt").write_bytes(b"swapped")
    with pytest.raises(SystemExit, match="differs"):
        freeze.manifest_from_results(res, md, tmp_repo)
    partial = dict(list(files.items())[:-1])
    with pytest.raises(SystemExit, match="differ from the config"):
        freeze.manifest_from_results(_results(tmp_repo, entry, partial), md, tmp_repo)
    with pytest.raises(SystemExit, match="dirty"):
        freeze.manifest_from_results(_results(tmp_repo, entry, files, dirty=True), md, tmp_repo)


@torch_needed
def test_predictions_follow_the_sealed_order(tmp_path, monkeypatch):
    import torch
    import yaml

    from lenser import evaluate as E
    from lenser.models import build_model

    model = build_model("resnet18", pretrained=False)
    ck = tmp_path / "resnet18__s0.pt"
    torch.save({"state_dict": model.state_dict(), "model_name": "resnet18", "input_mean": 0.1, "input_std": 0.2}, ck)
    n = 4
    imgs = np.random.default_rng(0).random((3 * n, 16, 16)).astype(np.float16)
    lens = E.lens_ids(n)
    calls = []

    import lenser.seal as S
    monkeypatch.setattr(S, "open_sealed_set", lambda d, repo_root: {"seal": {}, "frozen_models": {"models/x/resnet18__s0.pt": "h"}})
    monkeypatch.setattr(S, "frozen_model_path", lambda rel, opened, repo: calls.append(rel) or ck)
    monkeypatch.setattr(E, "load_sealed_rung", lambda d, ladder, opened: {"images": imgs, "labels": lens // 10**9, "lens": lens})
    (tmp_path / "configs").mkdir()
    (tmp_path / "configs/l.yaml").write_text(yaml.safe_dump({"name": "L", "rungs": {"R0": {}}}))
    import lenser.ladder as L
    monkeypatch.setattr(L, "set_name", lambda lad, r: f"L__{r}")
    res = predict.run("configs/l.yaml", tmp_path, tmp_path / "out", device_name="cpu", log=lambda *_: None)
    saved = np.load(tmp_path / "out/R0/resnet18__s0.npz")
    assert np.array_equal(saved["lens"], lens) and saved["logits"].shape == (3 * n, 3)
    assert calls == ["models/x/resnet18__s0.pt"] and res["files"]["R0/resnet18__s0"]["n"] == 3 * n
