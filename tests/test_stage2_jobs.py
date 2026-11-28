"""Stage-2 GPU jobs (D-140): every training config is the plan's (configs/p6_stage2_v1.yaml) with the final recipe,
the re-rendered sets reproduce the hashes recorded before the tag, pre-rendered sets are checked file by file, and
the launchers refuse to run before prereg-v2."""

import json
from pathlib import Path

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module
from lenser import baselines

S2 = yaml.safe_load((REPO_ROOT / "configs/p6_stage2_v1.yaml").read_text())
FINAL = yaml.safe_load((REPO_ROOT / "configs/p4_final_models_v1.yaml").read_text())
CFG = {n: yaml.safe_load((REPO_ROOT / f"configs/{n}.yaml").read_text())
       for n in ["p6_m5_v1", "p6_k1_F1_v1", "p6_k1_F2_v1", "p6_k1_F3_v1", "p6_k1_F4_v1", "p6_k1_R4a_v1", "p6_k2_v1"]}


@pytest.mark.parametrize("name", sorted(CFG))
def test_recipe_is_the_final_one(name):
    c = CFG[name]
    assert c["models"] == [S2["recipe"]["model"]] and c["train"]["resnet18_pt"] == FINAL["train"]["resnet18_pt"]


def test_seeds_and_data_match_the_plan():
    m5, d = CFG["p6_m5_v1"], S2["data"]
    assert m5["seeds"] == S2["m5_seeds"] and m5["sim"]["conditions"] == d["m5"]["conditions"]
    assert m5["sim"]["overrides"] == d["m5"]["overrides"] and m5["sim"]["registry_name"] == d["m5"]["registry"]
    assert {k: v["split_id"] for k, v in m5["sim"]["splits"].items()} == {k: v["split_id"] for k, v in d["m5"]["splits"].items()}
    for f in ("F1", "F2", "F3"):
        c = CFG[f"p6_k1_{f}_v1"]
        assert c["seeds"] == S2["k1_seeds"] and c["sim"]["overrides"] == d["k1"][f]["rung"]
        assert c["sim"]["splits"]["train"]["split_id"] == d["k1"][f]["train_split_id"]
        assert c["sim"]["splits"]["val"]["split_id"] == d["k1"][f]["val_split_id"]
    sd = load_module("scripts/p6_stage2_data.py", "p6_stage2_data_jobs_t")
    specs = sd.set_specs(S2)
    for n in ("p6_k1_F4_v1", "p6_k1_R4a_v1", "p6_k2_v1"):
        for sp in CFG[n]["npz"]["splits"].values():
            assert sp["set"] in specs
    assert CFG["p6_k2_v1"]["seeds"] == S2["k2_seeds"] and CFG["p6_k1_F4_v1"]["seeds"] == S2["k1_seeds"]


@pytest.mark.parametrize("name", ["p6_m5_v1", "p6_k1_F1_v1", "p6_k1_F2_v1", "p6_k1_F3_v1"])
def test_rerendered_first_images_reproduce_the_recorded_hashes(name):
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    sc = {**CFG[name]["sim"], "expected_hashes": str(REPO_ROOT / CFG[name]["sim"]["expected_hashes"])}
    settings = SimSettings.from_dict(sc["overrides"], base=PRESETS[sc["preset"]]).to_dict()
    baselines.precheck_recorded_hashes(settings, sc, Path(sc["expected_hashes"]), sc.get("conditions"))


def test_prepare_npz_checks_file_and_hashes(tmp_path, monkeypatch):
    from lenser.data import digest
    from lenser.hashing import file_sha256

    def store(name, hashes):
        f = tmp_path / "in" / f"{name}.npz"
        f.parent.mkdir(exist_ok=True)
        np.savez(f, images=np.zeros((len(hashes), 2, 2), np.float16), labels=np.arange(len(hashes)) % 3,
                 hashes=np.array(hashes))
        return {"hashes": hashes, "digest": digest(hashes), "file": {"sha256": file_sha256(f)}}

    rec = {"sets": {"a_train": store("a_train", ["h1", "h2", "h3"]), "a_val": store("a_val", ["h4", "h5", "h6"])}}
    monkeypatch.setattr("lenser.results_io.read_results", lambda p: {"provenance": {"git_dirty": False}, "results": rec})
    cfg = {"name": "t", "npz": {"splits": {"train": {"set": "a_train", "record": "r.json"},
                                           "val": {"set": "a_val", "record": "r.json"}}}}
    data, info = baselines.prepare_npz(cfg, tmp_path, [tmp_path / "in"], log=lambda *_: None)
    assert data["train"][0].shape == (3, 2, 2) and info["splits_disjoint_by_content_hash"]
    np.savez(tmp_path / "in" / "a_val.npz", images=np.ones((3, 2, 2)), labels=np.zeros(3), hashes=np.array(["h4", "h5", "h6"]))
    with pytest.raises(SystemExit, match="SHA-256"):
        baselines.prepare_npz(cfg, tmp_path, [tmp_path / "in"], log=lambda *_: None)


@pytest.mark.parametrize("n", ["m5", "k1", "k2"])
def test_stage2_gpu_launchers_need_prereg_v2(n):
    text = (REPO_ROOT / f"kaggle/jobs/p6_{n}_v1_s1/launch.py").read_text()
    assert "PINNED_COMMIT does not descend from prereg-v2" in text and f'JOB = "kaggle/jobs/p6_{n}_v1/job.py"' in text
    meta = json.loads((REPO_ROOT / f"kaggle/jobs/p6_{n}_v1_s1/kernel-metadata.json").read_text())
    assert meta["enable_gpu"] and meta["is_private"] and "srijeetbanerjee/lenser-src" in meta["dataset_sources"]
