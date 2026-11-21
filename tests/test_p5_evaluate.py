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


# ---------------- QA 2026-11-21 (D087-D091) findings, each with a test (D-094)

def test_h1_real_information_configs_are_accepted_against_the_real_family():
    """The six registered information configs contain rungs no test uses; they must be accepted (H-1)."""
    from lenser import evaluate as E

    family = yaml.safe_load((REPO_ROOT / "configs/prereg_family_v1.yaml").read_text())
    ladder = yaml.safe_load((REPO_ROOT / "configs/p4_ladder_v1.yaml").read_text())
    n = 2
    rungs = sorted(E.family_rungs(family))
    files = {f"images_{c}_000000.npy": f"{c}-{r}" for c in ("no_sub", "cdm", "axion") for r in ("x",)}
    seals = {r: {"files": {k: v + r for k, v in files.items()}} for r in rungs}
    docs = []
    for f in sorted((REPO_ROOT / "configs").glob("p4_info_sealed_v1_*.yaml")):
        cfg = yaml.safe_load(f.read_text())
        classes = cfg.get("classes", ["cdm", "axion"])
        docs.append({"provenance": {"config": dict(cfg, n_per_class=n)},
                     "results": {"variants": {v: {"classes": {c: {"per_image": {m: [1.0] * n for m in
                                                                                   ev.needed_measures(family)}}
                                                              for c in classes}} for v in cfg["variants"]}}})
    info, report = E.information_vectors(docs, seals, rungs, ev.needed_measures(family), n, ladder["base_seed"],
                                         ladder["split_id"], ladder_rungs=list(ladder["rungs"]))
    assert {k[0] for k in info} == set(rungs)
    missing = sorted(f"{r}/{c}" for r, c in ev.needed_information(family) if report[f"{r}/{c}"] == "missing")
    assert missing == []
    with pytest.raises(ValueError, match="not a rung"):
        E.information_vectors(docs, seals, rungs, ev.needed_measures(family), n, ladder["base_seed"],
                              ladder["split_id"])


def test_h2_non_finite_validation_logits_are_refused(tmp_path):
    from lenser.uncertainty import fit_temperature

    z = np.zeros((4, 3))
    for bad in (np.nan, np.inf):
        zz = z.copy()
        zz[1, 2] = bad
        with pytest.raises(ValueError, match="finite"):
            fit_temperature(zz, np.array([0, 1, 2, 0]))
        f = tmp_path / "logits" / "vit_tiny__s0.npz"
        f.parent.mkdir(exist_ok=True)
        np.savez(f, val_logits=zz, val_labels=np.array([0, 1, 2, 0]))
        chunk = {"model": "vit_tiny", "seed": 0, "files": {"logits": {"path": "logits/vit_tiny__s0.npz",
                                                                       "sha256": _sha(f)}}}
        with pytest.raises(ValueError, match="finite"):
            ev.load_validation({"results": {"chunks": [chunk]}}, tmp_path)


def test_m1_needed_information_covers_every_information_test():
    family = yaml.safe_load((REPO_ROOT / "configs/prereg_family_v1.yaml").read_text())
    need = ev.needed_information(family)
    assert ("F5_pyhalo_0.025", "cdm") in need                                 # C2
    assert ("F2_noise_x8", "axion") in need and ("R0", "cdm") in need        # P-3
    assert ("F3_lens_large", "axion") in need                                 # P-6
    assert not any(c == "no_sub" for _, c in need)


def test_m1_information_docs_must_be_the_registered_configs(tmp_repo):
    from conftest import commit_all, git

    (tmp_repo / "configs").mkdir()
    for x in ("a", "b"):
        (tmp_repo / "configs" / f"p4_info_sealed_v1_{x}.yaml").write_text(f"name: p4_info_sealed_v1_{x}\nn_per_class: 2\n")
    commit_all(tmp_repo, "configs")
    git(tmp_repo, "tag", "prereg-v1")

    head = git(tmp_repo, "rev-parse", "HEAD").strip()

    def doc(name, n=2, entry="scripts/p3_information.py", commit=head):
        return {"provenance": {"config": {"name": name, "n_per_class": n}, "entry_point": {"path": entry},
                               "git_commit": commit}}
    ok = [(f"{x}.json", doc(f"p4_info_sealed_v1_{x}")) for x in ("a", "b")]
    ev.registered_information_docs(tmp_repo, ok)
    with pytest.raises(SystemExit, match="missing"):
        ev.registered_information_docs(tmp_repo, ok[:1])
    with pytest.raises(SystemExit, match="as committed"):
        ev.registered_information_docs(tmp_repo, [ok[0], ("b.json", doc("p4_info_sealed_v1_b", n=1))])
    with pytest.raises(SystemExit, match="p3_information"):
        ev.registered_information_docs(tmp_repo, [ok[0], ("b.json", doc("p4_info_sealed_v1_b", entry="x.py"))])
    (tmp_repo / "README").write_text("older\n")
    git(tmp_repo, "checkout", "-q", "-b", "side", "HEAD~1")       # a commit that does not descend from the tag
    commit_all(tmp_repo, "side")
    side = git(tmp_repo, "rev-parse", "HEAD").strip()
    with pytest.raises(SystemExit, match="descend"):
        ev.registered_information_docs(tmp_repo, [ok[0], ("b.json", doc("p4_info_sealed_v1_b", commit=side))])


def test_m2_inputs_must_come_from_the_frozen_models(tmp_path):
    idx = {"R0": _index()}
    f = tmp_path / "R0" / "vit_tiny__s0.npz"
    f.parent.mkdir()
    np.savez(f, logits=np.zeros((12, 3)), labels=idx["R0"]["labels"], lens=idx["R0"]["lens"])
    frozen = ev.frozen_by_model({"models/p4_final_v1/models/vit_tiny__s0.pt": "a" * 64})
    assert frozen == {("vit_tiny", 0): "a" * 64}
    entry = {"path": str(f), "sha256": _sha(f), "model_sha256": "a" * 64, "images_sha256": "i" * 64}
    doc = {"results": {"files": {"R0/vit_tiny__s0": entry}}}
    assert list(ev.load_predictions(doc, REPO_ROOT, idx, frozen, {"R0": "i" * 64})) == [("vit_tiny", 0, "R0")]
    with pytest.raises(SystemExit, match="frozen model"):
        ev.load_predictions(doc, REPO_ROOT, idx, {("vit_tiny", 0): "b" * 64}, {"R0": "i" * 64})
    with pytest.raises(SystemExit, match="canonical order"):                  # L-1: image array hash differs
        ev.load_predictions(doc, REPO_ROOT, idx, frozen, {"R0": "j" * 64})
    lv = tmp_path / "logits" / "vit_tiny__s0.npz"
    lv.parent.mkdir()
    np.savez(lv, val_logits=np.zeros((3, 3)), val_labels=np.array([0, 1, 2]))
    chunk = {"model": "vit_tiny", "seed": 0, "files": {"logits": {"path": "logits/vit_tiny__s0.npz", "sha256": _sha(lv)},
                                                       "model": {"sha256": "c" * 64}}}
    with pytest.raises(SystemExit, match="not the frozen model"):
        ev.load_validation({"results": {"chunks": [chunk]}}, tmp_path, frozen)
    with pytest.raises(ValueError, match="two training chunks"):             # L-2
        ev.load_validation({"results": {"chunks": [chunk, chunk]}}, tmp_path)


def test_existing_output_is_never_overwritten(tmp_path):
    out = tmp_path / "x.json"
    out.write_text("{}")
    with pytest.raises(SystemExit, match="never overwritten"):
        ev.main(["--predict", "p", "--training", "t", "--info", "i", "--out", str(out)])
