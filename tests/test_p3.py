"""Tests for P3 code: lenser.data, lenser.models, lenser.train, lenser.baselines."""

import importlib.util

import numpy as np
import pytest

from lenser import baselines as B
from lenser import data as D

has = lambda *mods: all(importlib.util.find_spec(m) for m in mods)  # noqa: E731
torch_needed = pytest.mark.skipif(not has("torch", "torchvision", "timm"), reason="needs the ml extra")
sim_needed = pytest.mark.skipif(not has("lenstronomy", "astropy"), reason="needs the sim extra")


# ---------------------------------------------------------------- data

def test_minmax():
    out = D.minmax(np.array([[2.0, 4.0], [6.0, 10.0]]))
    assert out.min() == 0.0 and out.max() == 1.0 and out.dtype == np.float32
    assert (D.minmax(np.full((3, 3), 5.0)) == 0).all()


def test_stratified_split_is_deterministic_and_disjoint():
    y = np.repeat([0, 1, 2], 100)
    tr, va = D.stratified_split(y, 0.1, seed=0)
    tr2, va2 = D.stratified_split(y, 0.1, seed=0)
    assert np.array_equal(tr, tr2) and np.array_equal(va, va2)
    assert not set(tr) & set(va) and len(tr) + len(va) == 300
    assert np.bincount(y[va]).tolist() == [10, 10, 10]


def _fake_copy(root, n=4):
    rng = np.random.default_rng(0)
    for split in ("train", "val"):
        for folder in ("no", "sphere", "vort"):
            d = root / "dataset" / split / folder
            d.mkdir(parents=True)
            for i in range(n):
                np.save(d / f"{i}.npy", rng.random((1, 12, 12)))
    return root / "dataset"


def test_load_folder_dataset_and_find_root(tmp_path):
    root = _fake_copy(tmp_path)
    assert B.find_kaggle_root([str(tmp_path)]) == root
    X, y, names = D.load_folder_dataset(root, "train", limit_per_class=3)
    assert X.shape == (9, 12, 12) and X.dtype == np.float16 and y.tolist() == [0] * 3 + [1] * 3 + [2] * 3
    assert names[0] == "train/no/0.npy"
    with pytest.raises(FileNotFoundError):
        B.find_kaggle_root([str(tmp_path / "nothing")])


def test_load_folder_dataset_refuses_pickle(tmp_path):
    root = _fake_copy(tmp_path, n=1)
    np.save(root / "train" / "no" / "z.npy", np.array([1, "x"], dtype=object), allow_pickle=True)
    with pytest.raises(ValueError):
        D.load_folder_dataset(root, "train")


def test_verify_manifest(tmp_path):
    from lenser.hashing import file_sha256

    root = _fake_copy(tmp_path, n=2)
    files = sorted(root.rglob("*.npy"))
    man = tmp_path / "m.sha256"
    man.write_text("\n".join(f"{file_sha256(f)}  {f.stat().st_size}  {f.relative_to(root).as_posix()}" for f in files) + "\n")
    assert B.verify_manifest(root, man)["n_files_verified"] == len(files)
    np.save(files[0], np.zeros((1, 12, 12)))
    with pytest.raises(RuntimeError):
        B.verify_manifest(root, man)


# ---------------------------------------------------------------- aggregate / compare

PUBLISHED = {
    "domain_adaptation": [{"model": "ResNet-18", "tested_on": "source", "accuracy_percent": 96.84, "auroc": 0.996,
                           "source_line": "x"}],
    "transformers_accuracy_summary": {"Model I": {"n": 9, "min": 84.2, "median": 91.0, "max": 91.64}},
}


def _chunk(model, seed, acc, auc):
    t = {"accuracy": acc, "macro_auc": auc, "nll": 0.1, "ece_15_equal_width": 0.01}
    return {"model": model, "seed": seed, "test": t}


def test_aggregate_and_compare_within_and_outside():
    agg = B.aggregate([_chunk("resnet18", 0, 0.96, 0.995), _chunk("resnet18", 1, 0.97, 0.997),
                       _chunk("vit_tiny", 0, 0.80, 0.95)])
    assert agg["resnet18"]["test_accuracy_mean"] == pytest.approx(0.965)
    comps = [{"id": "a", "ours_model": "resnet18", "published": {"kind": "domain_adaptation", "model": "ResNet-18",
                                                                   "tested_on": "source"},
              "tolerance": {"accuracy_pp": 2.0, "auc": 0.01}},
             {"id": "b", "ours_model": "vit_tiny", "published": {"kind": "accuracy_range", "dataset": "Model I"},
              "tolerance": {"accuracy_pp_outside_range": 2.0}},
             {"id": "c", "ours_model": "nope", "published": {"kind": "accuracy_range", "dataset": "Model I"},
              "tolerance": {"accuracy_pp_outside_range": 2.0}}]
    res = {r["id"]: r for r in B.compare(comps, agg, PUBLISHED)}
    assert res["a"]["status"] == "WITHIN TOLERANCE"
    assert res["a"]["delta_accuracy_pp"] == pytest.approx(96.5 - 96.84)
    assert res["b"]["status"].startswith("OUTSIDE")          # 80% is below 84.2 - 2
    assert res["c"]["status"] == "NOT RUN"


def test_compare_against_committed_published_numbers():
    from conftest import REPO_ROOT
    from lenser.results_io import read_results

    pub = read_results(REPO_ROOT / "results/p3/published_baselines.json")["results"]
    rows = [r for r in pub["domain_adaptation"] if r["model"] == "ResNet-18" and r["tested_on"] == "source"]
    assert len(rows) == 1
    assert pub["transformers_accuracy_summary"]["Model I"]["n"] >= 5


# ---------------------------------------------------------------- simulation in parallel

@sim_needed
def test_generate_sim_split_same_with_one_or_two_workers():
    from lenser.sim.deeplense_like import SimSettings

    s = SimSettings(num_pix=24, pix_scale=0.2, n_sub=3, vortex_n=5).to_dict()
    X1, y1, h1 = D.generate_sim_split(s, 5, 0, 4, workers=1, block=3)
    X2, y2, h2 = D.generate_sim_split(s, 5, 0, 4, workers=2, block=3)
    assert np.array_equal(X1, X2) and np.array_equal(y1, y2) and h1 == h2
    assert X1.shape == (12, 24, 24) and X1.dtype == np.float16


# ---------------------------------------------------------------- torch parts

@torch_needed
def test_dihedral_group_elements():
    import torch

    from lenser.train import dihedral

    x = torch.arange(16.0).reshape(1, 1, 4, 4).repeat(8, 1, 1, 1)
    out = dihedral(x, torch.arange(8))
    assert torch.equal(out[0], x[0])
    assert torch.equal(out[1], torch.rot90(x[1], 1, dims=(1, 2)))
    assert torch.equal(out[4], torch.flip(x[4], dims=(2,)))
    assert len({tuple(o.flatten().tolist()) for o in out}) == 8   # all 8 symmetries differ


@torch_needed
@pytest.mark.parametrize("name", ["resnet18", "resnet18_pt", "vit_tiny"])
def test_models_take_150px_single_channel(name):
    import torch

    from lenser.models import build_model, state_sha256

    m = build_model(name, pretrained=False).eval()
    with torch.no_grad():
        out = m(torch.zeros(2, 1, 150, 150))
    assert out.shape == (2, 3)
    assert len(state_sha256(m)) == 64


@torch_needed
def test_tiny_training_run_learns_and_keeps_best_epoch():
    import torch

    from lenser.models import build_model
    from lenser.train import TrainConfig, train_model

    rng = np.random.default_rng(0)
    X = rng.random((60, 32, 32)).astype(np.float16)
    y = np.repeat([0, 1, 2], 20)
    X[y == 1, :16] += 1.0   # make classes easy to separate
    X[y == 2, 16:] += 1.0
    m = build_model("resnet18")
    hist = train_model(m, X, y, X, y, TrainConfig(epochs=3, batch_size=16, lr=1e-3, amp=False), seed=0,
                       device=torch.device("cpu"), log=lambda *_: None)
    assert len(hist["history"]) == 3
    assert hist["best_epoch"] == int(np.argmin([h["val_nll"] for h in hist["history"]]))


def test_lr_schedule():
    from lenser.train import lr_at

    assert lr_at(0, 100, 10, 1.0) == pytest.approx(0.1)
    assert lr_at(10, 100, 10, 1.0) == pytest.approx(1.0)
    assert lr_at(99, 100, 10, 1.0) < 0.01


def test_compare_accuracy_median_excludes_failed_runs():
    pub = {"transformers_supervised": [{"dataset": "Model I", "accuracy_percent": a} for a in (91.0, 89.0, 35.0, 90.0)]}
    agg = B.aggregate([_chunk("vit_tiny", 0, 0.88, 0.97)])
    comp = [{"id": "m", "ours_model": "vit_tiny",
             "published": {"kind": "accuracy_median", "dataset": "Model I", "exclude_below_percent": 50.0},
             "tolerance": {"accuracy_pp": 3.0}}]
    r = B.compare(comp, agg, pub)[0]
    assert r["published_median_percent"] == 90.0 and r["published_n_models_used"] == 3
    assert r["status"] == "WITHIN TOLERANCE" and r["delta_accuracy_pp"] == pytest.approx(-2.0)


# ---------------------------------------------------------------- recipe options added for the v2 diagnostic (D-033)

def _easy_data():
    rng = np.random.default_rng(0)
    X = rng.random((60, 32, 32)).astype(np.float16)
    y = np.repeat([0, 1, 2], 20)
    X[y == 1, :16] += 1.0
    X[y == 2, 16:] += 1.0
    return X, y


@torch_needed
def test_adam_onecycle_recipe_runs_and_learns():
    import torch

    from lenser.models import build_model
    from lenser.train import TrainConfig, train_model

    X, y = _easy_data()
    cfg = TrainConfig(epochs=4, batch_size=16, lr=1e-3, weight_decay=5e-5, optimizer="adam", schedule="onecycle", amp=False)
    hist = train_model(build_model("resnet18"), X, y, X, y, cfg, seed=0, device=torch.device("cpu"), log=lambda *_: None)
    assert len(hist["history"]) == 4
    assert min(h["val_nll"] for h in hist["history"]) < 1.0  # better than chance (ln 3 = 1.0986)


@torch_needed
def test_patience_stops_early():
    import torch

    from lenser.models import build_model
    from lenser.train import TrainConfig, train_model

    X, y = _easy_data()
    rng = np.random.default_rng(1)
    cfg = TrainConfig(epochs=30, batch_size=16, lr=1e-3, amp=False, patience=1)
    # validation labels are random, so validation NLL cannot keep improving
    hist = train_model(build_model("resnet18"), X, y, X, rng.integers(0, 3, 60), cfg, seed=0,
                       device=torch.device("cpu"), log=lambda *_: None)
    assert len(hist["history"]) < 30


@torch_needed
def test_param_groups_leave_norm_and_bias_out_of_decay():
    from lenser.models import build_model
    from lenser.train import param_groups

    m = build_model("resnet18")
    all_in = param_groups(m, 0.05, True)
    assert len(all_in) == 1 and all_in[0]["weight_decay"] == 0.05
    decay, no_decay = param_groups(m, 0.05, False)
    assert decay["weight_decay"] == 0.05 and no_decay["weight_decay"] == 0.0
    assert all(p.ndim > 1 for p in decay["params"]) and all(p.ndim <= 1 for p in no_decay["params"])
    n = sum(p.numel() for p in m.parameters())
    assert sum(p.numel() for g in (decay, no_decay) for p in g["params"]) == n


def test_train_config_rejects_unknown_options():
    from lenser.train import TrainConfig

    with pytest.raises(ValueError):
        TrainConfig(optimizer="sgd")
    with pytest.raises(ValueError):
        TrainConfig(schedule="step")


def test_uses_pretrained_flag():
    from lenser.models import uses_pretrained

    assert uses_pretrained("vit_tiny", True) and uses_pretrained("resnet18_pt", True)
    assert not uses_pretrained("resnet18", True) and not uses_pretrained("resnet18_pt", False)


@pytest.mark.parametrize("cfg_name", ["p3_baselines_kaggle_v1", "p3_baselines_kaggle_v2", "p3_baselines_sim_v1"])
def test_baseline_configs_are_well_formed(cfg_name):
    import yaml

    from conftest import REPO_ROOT
    from lenser.models import MODEL_NAMES
    from lenser.train import TrainConfig

    cfg = yaml.safe_load((REPO_ROOT / "configs" / f"{cfg_name}.yaml").read_text())
    assert cfg["name"] == cfg_name
    for m in cfg["models"]:
        assert m in MODEL_NAMES
        TrainConfig(**cfg["train"][m])  # every key is a known option
    for c in cfg.get("comparisons", []):
        assert c["ours_model"] in cfg["models"]


def test_final_models_config_follows_preregistration():
    """D-076: the P4 final-model config is the §2 recipe: three models, 5 seeds, 50 epochs, the registered final
    splits with no test split, and the recorded training hashes as the expected data."""
    import yaml

    from conftest import REPO_ROOT
    from lenser.models import MODEL_NAMES, uses_pretrained
    from lenser.registry import check_config_against_registry, load_registry
    from lenser.train import TrainConfig

    cfg = yaml.safe_load((REPO_ROOT / "configs/p4_final_models_v1.yaml").read_text())
    data = yaml.safe_load((REPO_ROOT / "configs/p4_final_data_v1.yaml").read_text())
    k2 = yaml.safe_load((REPO_ROOT / "configs/p3_baselines_kaggle_v2.yaml").read_text())["train"]
    s1 = yaml.safe_load((REPO_ROOT / "configs/p3_baselines_sim_v1.yaml").read_text())["train"]
    sc = cfg["sim"]
    assert cfg["name"] == data["name"] and sc["base_seed"] == data["base_seed"] and sc["preset"] == data["preset"]
    assert sc["splits"] == {k: v for k, v in data["splits"].items()} and "test" not in sc["splits"]
    check_config_against_registry({"name": cfg["name"], "base_seed": sc["base_seed"], "splits": sc["splits"]},
                                  load_registry())
    assert (REPO_ROOT / sc["expected_hashes"]).is_file()
    assert cfg["models"] == ["resnet18", "resnet18_pt", "vit_tiny"] and cfg["seeds"] == [0, 1, 2, 3, 4]
    assert set(cfg["models"]) <= set(MODEL_NAMES)
    assert not uses_pretrained("resnet18", cfg["pretrained"]) and uses_pretrained("resnet18_pt", cfg["pretrained"])
    for m in cfg["models"]:
        assert TrainConfig(**cfg["train"][m]).epochs == 50
    assert {**k2["resnet18"], "epochs": 50} == cfg["train"]["resnet18"]
    assert {**k2["resnet18_pt"], "epochs": 50} == cfg["train"]["resnet18_pt"]
    assert {**s1["vit_tiny"], "epochs": 50} == cfg["train"]["vit_tiny"]
    assert cfg["comparisons"] == []


def test_recorded_hashes_check_refuses_other_images(tmp_path):
    """D-076: training data that do not reproduce the recorded digests stop the job."""
    from lenser.results_io import write_results

    hashes = {"train": ["a", "b"], "val": ["c"]}
    sc = {"splits": {"train": {"split_id": 0}, "val": {"split_id": 1}}}
    rec = {"name": "x", "splits": {"train": {"split_id": 0, "n": 2, "digest": D.digest(["a", "b"])},
                                   "val": {"split_id": 1, "n": 1, "digest": D.digest(["c"])}}}
    p = tmp_path / "rec.json"
    from lenser import provenance

    write_results(p, results=rec, allow_dirty=True,
                  provenance=provenance.collect(seed=0, config={}, dataset_version="test", entry_point=__file__))
    assert B.check_recorded_hashes(hashes, sc, p) == str(p)
    with pytest.raises(SystemExit):
        B.check_recorded_hashes({"train": ["a", "x"], "val": ["c"]}, sc, p)          # one image differs
    with pytest.raises(SystemExit):
        B.check_recorded_hashes({"train": ["a", "b"]}, sc, p)                        # a split is missing
    with pytest.raises(SystemExit):
        B.check_recorded_hashes(hashes, {"splits": {"train": {"split_id": 5}, "val": {"split_id": 1}}}, p)


@torch_needed
def test_run_one_without_a_test_split(tmp_path):
    """D-076: the final models train and save weights and validation logits without touching any test data."""
    import torch

    rng = np.random.default_rng(1)
    X = rng.random((30, 32, 32)).astype(np.float16)
    y = np.repeat([0, 1, 2], 10)
    out = B.run_one("resnet18", 0, {"train": (X, y), "val": (X, y)},
                    {"epochs": 1, "batch_size": 16, "lr": 1e-3, "amp": False}, tmp_path, torch.device("cpu"),
                    pretrained=False, log=lambda *_: None)
    assert "test" not in out and "val" in out
    z = np.load(tmp_path / out["files"]["logits"]["path"])
    assert set(z.files) == {"val_logits", "val_labels"}
    agg = B.aggregate([out])
    assert agg["resnet18"]["split"] == "val" and "val_accuracy_mean" in agg["resnet18"]


# ---------------------------------------------------------------- split training sessions (D-081)

@torch_needed
def test_run_job_split_across_sessions_then_assembled(tmp_repo, tmp_path):
    import shutil

    import yaml

    from conftest import REPO_ROOT

    copy = _fake_copy(tmp_path / "data", n=4)
    (tmp_repo / "results/p3").mkdir(parents=True)
    shutil.copy(REPO_ROOT / "results/p3/published_baselines.json", tmp_repo / "results/p3/published_baselines.json")
    cfg = {"name": "split_test", "dataset": "kaggle_copy",
           "kaggle_copy": {"search_roots": [str(copy.parent)], "manifest": "none", "verify_manifest": False,
                           "val_fraction": 0.25, "split_seed": 0, "limit_per_class": None},
           "models": ["resnet18"], "seeds": [0, 1], "pretrained": False,
           "train": {"resnet18": {"epochs": 1, "batch_size": 3, "lr": 1e-3, "amp": False}},
           "comparisons": []}
    (tmp_repo / "configs").mkdir()
    (tmp_repo / "configs/split.yaml").write_text(yaml.safe_dump(cfg))
    kw = dict(repo=tmp_repo, entry_point=tmp_repo / "scripts/run.py", allow_dirty=True, device="cpu", log=lambda *_: None)

    with pytest.raises(SystemExit, match="not in the config"):
        B.run_job("configs/split.yaml", out=tmp_path / "bad", only=["vit_tiny__s0"], **kw)

    s1 = tmp_path / "s1"
    assert B.run_job("configs/split.yaml", out=s1, only=["resnet18__s0"], **kw) is None  # partial: no results file
    assert (s1 / "checkpoints/resnet18__s0.json").exists() and not (s1 / "results.json").exists()
    assert not (s1 / "checkpoints/resnet18__s1.json").exists()

    s2 = tmp_path / "s2"
    path = B.run_job("configs/split.yaml", out=s2, only=["resnet18__s1"], restore_from=s1, **kw)
    assert path is not None and path.exists()
    from lenser.results_io import read_results

    chunks = read_results(path)["results"]["chunks"]
    assert sorted((c["model"], c["seed"]) for c in chunks) == [("resnet18", 0), ("resnet18", 1)]

    s3 = tmp_path / "s3"  # assembly only: nothing trained, everything restored
    assert B.run_job("configs/split.yaml", out=s3, only=[], restore_from=s2, **kw) is not None


def test_final_training_sessions_cover_every_chunk_once():
    import json
    import re

    import yaml

    from conftest import REPO_ROOT

    cfg = yaml.safe_load((REPO_ROOT / "configs/p4_final_models_v1.yaml").read_text())
    ids = {f"{m}__s{s}" for m in cfg["models"] for s in cfg["seeds"]}
    jobs = sorted((REPO_ROOT / "kaggle/jobs").glob("p4_final_v1_*"))
    seen, kernels, assemble = [], {}, None
    for d in jobs:
        text = (d / "launch.py").read_text()
        only = re.search(r'^ONLY = "(.*)"$', text, flags=re.M).group(1)
        pins = re.search(r"^PIP_PINS: list\[str\] = (.*)$", text, flags=re.M).group(1)
        commit = re.search(r'^PINNED_COMMIT = "(.*)"$', text, flags=re.M).group(1)
        meta = json.loads((d / "kernel-metadata.json").read_text())
        kernels[d.name] = (commit, pins, meta)
        if only:
            assert meta["enable_gpu"] is True
            seen += only.split(",")
        else:
            assemble = meta
            assert meta["enable_gpu"] is False
    assert sorted(seen) == sorted(ids) and len(seen) == len(set(seen))
    assert len({c for c, _, _ in kernels.values()}) == 1 and len({p for _, p, _ in kernels.values()}) == 1
    gpu_ids = {m["id"] for n, (_, _, m) in kernels.items() if m["enable_gpu"]}
    assert set(assemble["kernel_sources"]) == gpu_ids


@sim_needed
def test_prepare_sim_enforces_the_recorded_hashes(tmp_repo, entry):
    """Code QA 2026-11-21 Q9: removing the hash guard from prepare_sim must make a test fail."""
    from lenser import provenance
    from lenser.results_io import write_results

    rec = {"splits": {"train": {"split_id": 0, "n": 6, "n_per_class": 2, "digest": "0" * 64},
                      "val": {"split_id": 1, "n": 6, "n_per_class": 2, "digest": "0" * 64}}}
    path = tmp_repo / "hashes.json"
    write_results(path, results=rec, provenance=provenance.collect(seed=0, config={}, dataset_version="t",
                                                                   entry_point=entry, repo_root=tmp_repo))
    cfg = {"name": "p4_final_v1", "sim": {"preset": "deeplensesim_model_I", "overrides": {}, "base_seed": 20261201,
                                          "splits": {"train": {"split_id": 0, "n_per_class": 2},
                                                     "val": {"split_id": 1, "n_per_class": 2}},
                                          "workers": 1, "expected_hashes": str(path)}}
    with pytest.raises(SystemExit, match="do not reproduce"):
        B.prepare_sim(cfg, log=lambda *_: None)


def test_assembly_session_without_all_chunks_reports_failure(monkeypatch, tmp_path):
    """Re-check 2026-11-21 row 5: an assembly session (--only "") that cannot write results.json must not exit 0."""
    from conftest import REPO_ROOT, load_module

    common = load_module("kaggle/jobs/p3_job_common.py", "p3_job_common_t")
    import lenser.baselines as LB

    monkeypatch.setattr(LB, "run_job", lambda *a, **k: None)
    rc = common.main(["configs/p4_final_models_v1.yaml"], REPO_ROOT / "kaggle/jobs/p4_final_v1/job.py",
                     ["--out", str(tmp_path), "--only", ""])
    assert rc == 3


def test_final_launchers_require_the_pinned_commit_to_descend_from_the_tag():
    """D-085 check: the descent check is present in every final-training launcher."""
    from conftest import REPO_ROOT

    for d in sorted((REPO_ROOT / "kaggle/jobs").glob("p4_final_v1_*")):
        text = (d / "launch.py").read_text()
        assert '"merge-base", "--is-ancestor", "prereg-v1", "HEAD"' in text, d.name
        assert 'PINNED_COMMIT does not descend from prereg-v1' in text, d.name


def test_time_guard_starts_a_chunk_only_if_it_can_finish():
    """QA 2026-11-23 S1: judged by the longest chunk finished in this session."""
    assert B.time_left_for_chunk(0.0, [], 100.0)
    assert not B.time_left_for_chunk(101.0, [], 100.0)
    assert B.time_left_for_chunk(40.0, [50.0], 100.0)            # 40 + 55 <= 100
    assert not B.time_left_for_chunk(50.0, [30.0, 50.0], 100.0)  # 50 + 55 > 100
