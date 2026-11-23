"""P6 fix 4 (lenser.dann, D-120): the job config is the registered fix, the gradient reversal and lambda schedule
are Ganin's, the target is selected by position and checked against its records, and a tiny run trains end to end."""

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT
from lenser import dann as D

CFG = yaml.safe_load((REPO_ROOT / "configs/p6_fix4_dann_v1.yaml").read_text())
FIXES = yaml.safe_load((REPO_ROOT / "configs/p6_fixes_v1.yaml").read_text())
DATA = yaml.safe_load((REPO_ROOT / "configs/p4_fix_data_v1.yaml").read_text())
FINAL = yaml.safe_load((REPO_ROOT / "configs/p4_final_models_v1.yaml").read_text())


def test_config_is_the_registered_fix():
    r = FIXES["dann"]
    assert CFG["model"] == r["model"] and CFG["seeds"] == r["seeds"]
    assert CFG["source"]["config"] == FIXES["final_models"]
    rec = FINAL["train"][r["recipe_from"]]
    for k in ("epochs", "batch_size", "lr", "weight_decay", "warmup_epochs", "decay_norm_and_bias", "augment", "amp"):
        assert CFG["train"][k] == rec[k], k
    assert CFG["train"]["augment"] is r["dihedral_augmentation"]
    assert CFG["train"]["head_layers"] == r["head"]["layers"] and r["head"]["activation"] == "relu"
    assert CFG["train"]["gamma"] == r["grl_lambda"]["gamma"] and r["grl_lambda"]["form"] == "ganin"
    assert CFG["train"]["min_progress"] == r["checkpoint"]["min_progress"]
    t = CFG["target"]
    assert t["set"] == r["target_split"] == DATA["dann_target"]["split"]
    assert t["n_per_class"] == DATA["dann_target"]["n_per_class"]
    assert t["train_n_per_class"] == DATA["dann_target"]["train_n_per_class"] == r["target_diagnostic_indices"][0]
    assert r["target_diagnostic_indices"][1] == t["n_per_class"] - 1


def test_lambda_schedule():
    assert D.grl_lambda(0.0) == 0.0
    assert D.grl_lambda(1.0) == pytest.approx(2 / (1 + np.exp(-10)) - 1)
    assert 0.98 < D.grl_lambda(0.5) < 0.99


def test_gradient_reversal_flips_and_scales_the_gradient():
    import torch

    x = torch.ones(3, requires_grad=True)
    y = D.grad_reverse(x, 0.25)
    assert torch.equal(y, x)
    y.sum().backward()
    assert torch.allclose(x.grad, torch.full((3,), -0.25))


def test_domain_head_shape():
    import torch

    h = D.domain_head([512, 1024, 1024, 1])
    assert [type(m).__name__ for m in h] == ["Linear", "ReLU", "Linear", "ReLU", "Linear"]
    assert h(torch.zeros(2, 512)).shape == (2, 1)


def test_target_indices_select_by_position():
    tr, dg = D.target_indices(11, 3, 0, 10), D.target_indices(11, 3, 10, 11)
    assert len(tr) == 30 and list(dg) == [10, 21, 32] and not set(tr) & set(dg)


def test_resnet_features_feed_the_classifier():
    import torch

    from lenser.models import build_model

    m = build_model("resnet18_pt", pretrained=False).eval()
    x = torch.randn(2, 1, 32, 32)
    assert torch.allclose(m.fc(D.resnet_features(m, x)), m(x), atol=1e-5)


def test_tiny_dann_run_keeps_an_epoch_after_half_progress():
    import torch

    from lenser.models import build_model

    rng = np.random.default_rng(0)
    Xs = rng.random((12, 32, 32)).astype(np.float16)
    ys = np.repeat(np.arange(3), 4)
    Xt = rng.random((9, 32, 32)).astype(np.float16)
    cfg = D.DannConfig(epochs=4, batch_size=4, warmup_epochs=1, amp=False, eval_batch_size=8,
                       head_layers=(512, 16, 1))
    m = build_model("resnet18_pt", pretrained=False)
    h = D.train_dann(m, Xs, ys, Xt, Xs[:6], ys[:6], Xt[:3], cfg, 0, torch.device("cpu"), log=lambda *_: None)
    assert len(h["history"]) == 4 and h["best_epoch"] >= 1           # epochs 0 (p=0.25) never kept
    assert h["history"][-1]["progress_at_end"] == pytest.approx(1.0)
    d = h["history"][0]["diagnostic"]
    assert sum(d["target_predicted_shares"]) == pytest.approx(1.0) and 0 <= d["domain_accuracy_val_vs_target"] <= 1
    assert set(h["head_state"]) and h["input_std"] > 0


def _records(tmp_path, X, hashes, sha=None):
    from lenser import provenance
    from lenser.data import digest
    from lenser.results_io import write_results

    entry = REPO_ROOT / "scripts/p6_fix_data.py"
    np.savez(tmp_path / "in" / "dann_target.npz", images=X, labels=np.zeros(len(X)), hashes=np.array(hashes))
    from lenser.hashing import file_sha256

    sha = sha or file_sha256(tmp_path / "in" / "dann_target.npz")
    prov = provenance.collect(seed=0, config={}, dataset_version="t", entry_point=entry, repo_root=REPO_ROOT)
    write_results(tmp_path / "render.json", results={"sets": {"dann_target": {"sha256": sha}}}, provenance=prov,
                  allow_dirty=True)
    write_results(tmp_path / "hashes.json", results={"splits": {"dann_target": {"hashes": hashes,
                                                                                "digest": digest(hashes)}}},
                  provenance=prov, allow_dirty=True)


def _cfg(tmp_path):
    return {"target": {"set": "dann_target", "file": "dann_target.npz", "render_record": str(tmp_path / "render.json"),
                       "expected_hashes": str(tmp_path / "hashes.json"), "n_per_class": 3, "n_classes": 2,
                       "train_n_per_class": 2}}


def test_load_target_checks_the_records(tmp_path):
    (tmp_path / "in").mkdir()
    X = np.arange(6 * 4, dtype=np.float16).reshape(6, 2, 2)
    hashes = [f"h{i}" for i in range(6)]
    _records(tmp_path, X, hashes)
    t = D.load_target(_cfg(tmp_path), "/", [tmp_path / "in"], log=lambda *_: None)
    assert t["hashes_train"] == ["h0", "h1", "h3", "h4"] and t["hashes_diagnostic"] == ["h2", "h5"]
    assert np.array_equal(t["diagnostic"], X[[2, 5]])
    _records(tmp_path, X, hashes, sha="0" * 64)
    with pytest.raises(SystemExit, match="SHA-256"):
        D.load_target(_cfg(tmp_path), "/", [tmp_path / "in"], log=lambda *_: None)


def test_run_dann_job_end_to_end_on_tiny_data(tmp_path, monkeypatch):
    """The job: target checked, leakage checked, one chunk per seed, results.json with both chunks; a shared image
    between source and target stops it."""
    import lenser.baselines as LB
    from lenser.results_io import read_results

    (tmp_path / "in").mkdir()
    rng = np.random.default_rng(1)
    Xt = rng.random((6, 32, 32)).astype(np.float16)
    _records(tmp_path, Xt, [f"t{i}" for i in range(6)])
    src = {"train": (rng.random((6, 32, 32)).astype(np.float16), np.repeat(np.arange(3), 2)),
           "val": (rng.random((3, 32, 32)).astype(np.float16), np.arange(3))}
    src_hashes = {"train": [f"s{i}" for i in range(6)], "val": ["v0", "v1", "v2"]}

    def fake_prepare(cfg, log=print, keep_hashes=False):
        return src, {"dataset_version": "tiny", "hashes": {k: list(v) for k, v in src_hashes.items()}}

    monkeypatch.setattr(LB, "prepare_sim", fake_prepare)
    cfg = {**_cfg(tmp_path), "name": "tiny_dann", "source": {"config": str(REPO_ROOT / "configs/p4_final_models_v1.yaml")},
           "model": "resnet18_pt", "pretrained": False, "seeds": [0, 1],
           "train": {"epochs": 2, "batch_size": 3, "warmup_epochs": 1, "amp": False, "eval_batch_size": 8,
                     "head_layers": [512, 8, 1]}}
    cfg["target"]["n_classes"] = 2
    (tmp_path / "cfg.yaml").write_text(yaml.safe_dump(cfg))
    out = D.run_dann_job(str(tmp_path / "cfg.yaml"), REPO_ROOT, tmp_path / "out", REPO_ROOT / "kaggle/jobs/p6_fix4_dann_v1/job.py",
                         [tmp_path / "in"], allow_dirty=True, device="cpu", log=lambda *_: None)
    r = read_results(out)["results"]
    assert [c["seed"] for c in r["chunks"]] == [0, 1] and r["data"]["target_n_train"] == 4
    assert "hashes" not in r["data"]
    with np.load(tmp_path / "out" / "logits" / "dann_resnet18_pt__s0.npz") as z:
        assert z["target_diagnostic_logits"].shape == (2, 3) and "target_labels" not in z
    src_hashes["val"] = ["v0", "v1", "t2"]                                   # a target image in the validation set
    from lenser.hashing import LeakageError

    with pytest.raises(LeakageError):
        D.run_dann_job(str(tmp_path / "cfg.yaml"), REPO_ROOT, tmp_path / "out2", REPO_ROOT / "kaggle/jobs/p6_fix4_dann_v1/job.py",
                       [tmp_path / "in"], allow_dirty=True, device="cpu", log=lambda *_: None)
