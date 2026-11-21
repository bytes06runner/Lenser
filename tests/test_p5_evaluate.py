"""scripts/p5_evaluate.py (D-091): input checks and the probability store, on tiny synthetic arrays."""

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module

ev = load_module("scripts/p5_evaluate.py", "p5_evaluate")


def _sha(path):
    from lenser.hashing import file_sha256

    return file_sha256(path)


def test_every_final_architecture_maps_to_one_family_unit():
    final = yaml.safe_load((REPO_ROOT / "configs/p4_final_models_v1.yaml").read_text())
    family = yaml.safe_load((REPO_ROOT / "configs/prereg_family_v1.yaml").read_text())
    units = [ev.unit_of(m) for m in final["models"]]
    assert sorted(units) == sorted(family["model_units"]) and len(set(units)) == len(units)
    with pytest.raises(ValueError):
        ev.unit_of("resnet50")


def test_needed_measures_are_those_the_family_names():
    family = yaml.safe_load((REPO_ROOT / "configs/prereg_family_v1.yaml").read_text())
    assert ev.needed_measures(family) == ["snr_oracle", "snr_prior", "snr_refit"]


def _index(n=4):
    from lenser import evaluate as E

    return {"labels": np.repeat(np.arange(3), n), "lens": E.lens_ids(n)}


def test_load_predictions_checks_hash_and_row_order(tmp_path):
    idx = {"R0": _index()}
    f = tmp_path / "R0" / "vit_tiny__s0.npz"
    f.parent.mkdir()
    np.savez(f, logits=np.zeros((12, 3)), labels=idx["R0"]["labels"], lens=idx["R0"]["lens"])
    doc = {"results": {"files": {"R0/vit_tiny__s0": {"path": str(f), "sha256": _sha(f)}}}}
    out = ev.load_predictions(doc, REPO_ROOT, idx)
    assert list(out) == [("vit_tiny", 0, "R0")]
    bad_hash = {"results": {"files": {"R0/vit_tiny__s0": {"path": str(f), "sha256": "0" * 64}}}}
    with pytest.raises(SystemExit, match="SHA-256"):
        ev.load_predictions(bad_hash, REPO_ROOT, idx)
    np.savez(f, logits=np.zeros((12, 3)), labels=idx["R0"]["labels"], lens=idx["R0"]["lens"][::-1])
    shuffled = {"results": {"files": {"R0/vit_tiny__s0": {"path": str(f), "sha256": _sha(f)}}}}
    with pytest.raises(ValueError, match="canonical order"):
        ev.load_predictions(shuffled, REPO_ROOT, idx)


def test_load_validation_refuses_different_validation_labels(tmp_path):
    chunks = []
    for s, labels in ((0, [0, 1, 2]), (1, [0, 2, 1])):
        f = tmp_path / "logits" / f"vit_tiny__s{s}.npz"
        f.parent.mkdir(exist_ok=True)
        np.savez(f, val_logits=np.zeros((3, 3)), val_labels=np.array(labels))
        chunks.append({"model": "vit_tiny", "seed": s, "files": {"logits": {"path": f"logits/{f.name}", "sha256": _sha(f)}}})
    with pytest.raises(ValueError, match="validation labels differ"):
        ev.load_validation({"results": {"chunks": chunks}}, tmp_path)
    vals, labels = ev.load_validation({"results": {"chunks": chunks[:1]}}, tmp_path)
    assert list(vals) == [("vit_tiny", 0)] and labels.tolist() == [0, 1, 2]


def test_temperatures_come_from_validation_only_and_ensemble_is_scaled_after_pooling():
    from lenser.metrics import softmax
    from lenser.uncertainty import ensemble_probs, fit_temperature

    rng = np.random.default_rng(0)
    yv = rng.integers(0, 3, 300)
    vals = {("vit_tiny", s): 4.0 * np.eye(3)[yv] + rng.normal(0, 2.0, (300, 3)) for s in (0, 1)}
    idx = {"R0": _index(), "F3_lens_large": _index()}
    preds = {("vit_tiny", s, r): rng.normal(0, 3.0, (12, 3)) for s in (0, 1) for r in idx}
    out = ev.build_probabilities(preds, vals, yv, idx, ["vit_tiny"], ["vit_tiny"], [0, 1])
    t = out["temperatures"]["vit_tiny"]
    assert t["members"]["0"] == pytest.approx(fit_temperature(vals[("vit_tiny", 0)], yv))
    p_val = ensemble_probs([vals[("vit_tiny", 0)], vals[("vit_tiny", 1)]])
    assert t["ensemble"] == pytest.approx(fit_temperature(np.log(np.clip(p_val, 1e-12, 1)), yv))
    # changing the TEST logits never changes a temperature
    preds2 = {k: v * 10 for k, v in preds.items()}
    t2 = ev.build_probabilities(preds2, vals, yv, idx, ["vit_tiny"], ["vit_tiny"], [0, 1])["temperatures"]
    assert t2 == out["temperatures"]
    p = ensemble_probs([preds[("vit_tiny", s, "R0")] for s in (0, 1)])
    np.testing.assert_allclose(out["probs"][("vit_tiny", "R0")].values, p)
    np.testing.assert_allclose(out["probs_ts"][("vit_tiny", "R0")].values, softmax(np.log(p) / t["ensemble"]), atol=1e-12)
    assert set(out["probs_seeds"]) == {("vit_tiny", s, r) for s in (0, 1) for r in idx}
    with pytest.raises(ValueError, match="no predictions"):
        ev.build_probabilities({k: v for k, v in preds.items() if k[2] == "R0"}, vals, yv, idx, ["vit_tiny"],
                               ["vit_tiny"], [0, 1])


def test_dirty_inputs_are_refused_unless_allowed():
    with pytest.raises(SystemExit, match="dirty"):
        ev._clean({"provenance": {"git_dirty": True}}, "x.json", allow_dirty=False)
    ev._clean({"provenance": {"git_dirty": True}}, "x.json", allow_dirty=True)
