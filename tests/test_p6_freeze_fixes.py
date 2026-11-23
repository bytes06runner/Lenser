"""scripts/p6_freeze_fixes.py (A5, D-124): the fix manifest lists exactly the registered seeds' weights, with the
hashes their training runs recorded, from clean runs of the registered job configs."""

import pytest
import yaml

from conftest import REPO_ROOT, load_module
from lenser.hashing import file_sha256

fz = load_module("scripts/p6_freeze_fixes.py", "p6_freeze_fixes")
CFG3 = yaml.safe_load((REPO_ROOT / "configs/p6_fix3_aug_v1.yaml").read_text())
CFG4 = yaml.safe_load((REPO_ROOT / "configs/p6_fix4_dann_v1.yaml").read_text())


def _run(tmp, fix, cfg, prefix, seeds, model="resnet18_pt", dirty=False):
    d = tmp / "models" / fix
    (d / "models").mkdir(parents=True)
    chunks = []
    for s in seeds:
        p = d / "models" / f"{prefix}{model}__s{s}.pt"
        p.write_bytes(f"{fix}{s}".encode())
        chunks.append({"model": model, "seed": s, "files": {"model": {"path": f"models/{p.name}", "sha256": file_sha256(p)}}})
    return {"provenance": {"git_dirty": dirty, "config": cfg, "git_commit": "c" * 40}, "results": {"chunks": chunks}}, d


def test_manifest_lists_every_registered_fix_model(tmp_path, monkeypatch):
    for c in ("configs",):
        (tmp_path / c).mkdir()
    for f in fz.JOBS.values():
        (tmp_path / f).write_text((REPO_ROOT / f).read_text())
    r3, d3 = _run(tmp_path, "fix3", CFG3, "", range(5))
    r4, d4 = _run(tmp_path, "fix4", CFG4, "dann_", range(3))
    docs = {"r3.json": r3, "r4.json": r4}
    monkeypatch.setattr(fz, "read_results", lambda p: docs[p.name])
    m = fz.manifest({"fix3": (tmp_path / "r3.json", d3), "fix4": (tmp_path / "r4.json", d4)}, tmp_path)
    assert len(m["models"]) == 8 and all(k.startswith("models/fix") for k in m["models"])
    assert m["training"]["fix4"]["config"] == "configs/p6_fix4_dann_v1.yaml"
    (d4 / "models" / "dann_resnet18_pt__s1.pt").write_bytes(b"retrained")
    with pytest.raises(SystemExit, match="differs"):
        fz.manifest({"fix3": (tmp_path / "r3.json", d3), "fix4": (tmp_path / "r4.json", d4)}, tmp_path)


def test_refuses_dirty_incomplete_or_other_configs(tmp_path, monkeypatch):
    (tmp_path / "configs").mkdir()
    for f in fz.JOBS.values():
        (tmp_path / f).write_text((REPO_ROOT / f).read_text())
    cases = {"dirty.json": (_run(tmp_path, "a", CFG4, "dann_", range(3), dirty=True), "dirty"),
             "two.json": (_run(tmp_path, "b", CFG4, "dann_", range(2)), "differ"),
             "other.json": (_run(tmp_path, "c", {**CFG4, "seeds": [0, 1, 2, 3]}, "dann_", range(3)), "registered")}
    monkeypatch.setattr(fz, "read_results", lambda p: cases[p.name][0][0])
    for name, ((_, d), msg) in cases.items():
        with pytest.raises(SystemExit, match=msg):
            fz.entries("fix4", tmp_path / name, d, tmp_path)


def test_predict_script_names_chunks_and_fixes():
    pf = load_module("scripts/p6_predict_fixes.py", "p6_predict_fixes")
    assert pf.chunk_id("models/p6_fix4/models/dann_resnet18_pt__s2.pt") == "dann_resnet18_pt__s2"
    assert pf.fix_of("models/x/dann_resnet18_pt__s0.pt") == "fix4_dann"
    assert pf.fix_of("models/x/resnet18_pt__s4.pt") == "fix3_augmentation"
    text = (REPO_ROOT / "scripts/p6_predict_fixes.py").read_text()
    assert "open_sealed_set_for_fixes(" in text and "fix_model_path(" in text and "open_sealed_set(" not in text.replace("open_sealed_set_for_fixes(", "")
