"""Tests for lenser.information (U3: marginalised information limit). Toy cases with known answers first."""

import dataclasses
import importlib.util

import numpy as np
import pytest

from lenser import information as I

sim_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy")),
                                reason="needs the sim extra")


def _toy(n=200, k=3, seed=0):
    rng = np.random.default_rng(seed)
    return rng.normal(size=(n, k)), rng.uniform(0.5, 2.0, n)


def test_signal_inside_nuisance_span_is_fully_absorbed():
    J, var = _toy()
    s = J @ np.array([0.3, -1.2, 2.0])
    p = I.project_out(s, var, J)
    assert p.snr_oracle > 0
    assert p.snr_marginalised == pytest.approx(0.0, abs=1e-8 * p.snr_oracle)
    assert p.fraction_absorbed == pytest.approx(1.0)


def test_signal_orthogonal_to_whitened_nuisances_keeps_oracle_value():
    J, var = _toy()
    w = 1 / np.sqrt(var)
    A = J * w[:, None]
    q, _ = np.linalg.qr(A, mode="complete")
    b = q[:, 5]                       # orthogonal to the column space of A
    s = b / w
    p = I.project_out(s, var, J)
    assert p.snr_marginalised == pytest.approx(p.snr_oracle, rel=1e-10)
    assert p.fraction_absorbed == pytest.approx(0.0, abs=1e-12)


def test_marginalised_never_exceeds_oracle_and_is_invariant_to_parameter_units():
    J, var = _toy(seed=1)
    s = np.random.default_rng(2).normal(size=J.shape[0])
    p1 = I.project_out(s, var, J)
    p2 = I.project_out(s, var, J * np.array([1e-3, 1.0, 1e4]))   # rescaled parameters, same span
    assert p1.snr_marginalised <= p1.snr_oracle
    assert p2.snr_marginalised == pytest.approx(p1.snr_marginalised, rel=1e-6)


def test_degenerate_parameters_reduce_rank_without_changing_the_answer():
    J, var = _toy(seed=3)
    s = np.random.default_rng(4).normal(size=J.shape[0])
    J_dup = np.column_stack([J, 2.0 * J[:, 0]])    # an exactly degenerate fourth parameter
    p, p_dup = I.project_out(s, var, J), I.project_out(s, var, J_dup)
    assert p.effective_rank == 3 and p_dup.effective_rank == 3
    assert p_dup.snr_marginalised == pytest.approx(p.snr_marginalised, rel=1e-8)


def test_empty_jacobian_and_bad_variance():
    s, var = np.ones(10), np.ones(10)
    assert I.project_out(s, var, np.zeros((10, 0))).snr_marginalised == pytest.approx(np.sqrt(10))
    with pytest.raises(ValueError):
        I.project_out(s, np.zeros(10), np.ones((10, 1)))


def test_param_step_kinds():
    assert I._param_step(2.0, 1e-3, "rel") == pytest.approx(2e-3)
    assert I._param_step(0.0, 1e-3, "rel") == I.ABS_FLOOR
    assert I._param_step(5.0, 1e-3, "abs") == 1e-3
    with pytest.raises(ValueError):
        I._param_step(1.0, 1e-3, "log")


# ---------------------------------------------------------------- with the simulator

@pytest.fixture(scope="module")
def clean_sim():
    from lenser.sim.deeplense_like import DeepLenseLikeSimulator, SimSettings

    return DeepLenseLikeSimulator(SimSettings(num_pix=40, pix_scale=0.15, n_sub=5, vortex_n=10, noise=False))


@sim_needed
def test_oracle_value_matches_lenser_oracle(clean_sim):
    from lenser.oracle import oracle_snr
    from lenser.sim.deeplense_like import image_seed

    seed = image_seed(3, 0, 1, 0)
    info = I.image_information(clean_sim, "cdm", seed)
    assert info["snr_oracle"] == pytest.approx(oracle_snr(clean_sim, "cdm", seed)["snr"], rel=1e-5)
    assert 0.0 <= info["snr_marginalised"] <= info["snr_oracle"]
    assert len(info["parameters"]) == len(I.DEFAULT_NUISANCE)


@sim_needed
def test_amplitude_column_is_exact_and_brightness_change_is_absorbed(clean_sim):
    from lenser.oracle import noise_variance
    from lenser.sim.deeplense_like import image_seed

    parts = clean_sim.draw("no_sub", image_seed(5, 0, 0, 0))
    smooth = clean_sim.render(parts.lens_list[:2], parts.lens_kw[:2], parts.src_list, parts.src_kw, parts.exp_time)
    J, names = I.smooth_jacobian(clean_sim, parts)
    amp = parts.src_kw[0]["amp"]
    col = J[:, names.index("source0.amp")]
    assert np.allclose(col, smooth.ravel() / amp, rtol=1e-6, atol=1e-9)   # the image is linear in amplitude
    var = noise_variance(smooth, parts.exp_time, clean_sim.s.background_rms, clean_sim.s.double_poisson)
    p = I.project_out(0.01 * smooth, var, J)                                # a pure brightness change
    assert p.fraction_absorbed == pytest.approx(1.0, abs=1e-6)


@sim_needed
def test_finite_difference_steps_have_converged(clean_sim):
    from lenser.sim.deeplense_like import image_seed

    info = I.image_information(clean_sim, "axion", image_seed(7, 0, 2, 0), step_check=True)
    assert info["jacobian_step_change_max"] < 1e-2
    assert info["snr_marginalised_half_step"] == pytest.approx(info["snr_marginalised"], rel=1e-2)


@sim_needed
def test_requires_noise_off():
    from lenser.sim.deeplense_like import DeepLenseLikeSimulator, SimSettings, image_seed

    noisy = DeepLenseLikeSimulator(SimSettings(num_pix=20, pix_scale=0.3))
    with pytest.raises(ValueError):
        I.image_information(noisy, "cdm", image_seed(1, 0, 1, 0))
    quiet = DeepLenseLikeSimulator(dataclasses.replace(noisy.s, noise=False))
    with pytest.raises(ValueError):
        I.image_information(quiet, "no_sub", image_seed(1, 0, 0, 0))   # no substructure: nothing to measure


@sim_needed
def test_refit_recovers_a_pure_nuisance_change(clean_sim, monkeypatch):
    """If the 'signal' is only a shifted lens, the refit must absorb it (S/N_refit near 0)."""
    from lenser.sim.deeplense_like import image_seed

    seed = image_seed(11, 0, 1, 0)
    orig_draw = clean_sim.draw

    def fake_draw(label, s):
        # A ROUND main lens plus a concentric SIS of radius 1% of theta_E deflects exactly like a round lens
        # 1% heavier (deflections add, both are radial with constant size). So the "substructure" is a pure
        # change of the nuisance parameter theta_E.
        parts = orig_draw("no_sub", s)
        lens_kw = [dict(k) for k in parts.lens_kw]
        lens_kw[0]["e1"] = lens_kw[0]["e2"] = 0.0
        extra = {"theta_E": 0.01 * lens_kw[0]["theta_E"], "center_x": 0.0, "center_y": 0.0}
        return parts.__class__(parts.lens_list + ["SIS"], lens_kw + [extra],
                               parts.src_list, parts.src_kw, parts.exp_time, parts.params)

    monkeypatch.setattr(clean_sim, "draw", fake_draw)
    out = I.refit_snr(clean_sim, "cdm", seed)
    assert out["snr_oracle"] > 1.0
    assert out["snr_refit"] < 0.05 * out["snr_oracle"]


@sim_needed
def test_refit_never_worse_than_no_refit(clean_sim):
    from lenser.sim.deeplense_like import image_seed

    out = I.refit_snr(clean_sim, "cdm", image_seed(13, 0, 1, 0), max_nfev=30)
    assert out["snr_refit"] <= out["snr_oracle"] + 1e-9


# ---------------------------------------------------------------- scripts/p3_information.py

def test_information_config_is_registered_and_uses_default_nuisance():
    import yaml

    from conftest import REPO_ROOT, load_module
    from lenser.registry import check_config_against_registry, load_registry

    script = load_module("scripts/p3_information.py", "p3_information")
    cfg = yaml.safe_load((REPO_ROOT / "configs/p3_information_v1.yaml").read_text())
    check_config_against_registry({"name": cfg["name"], "base_seed": cfg["base_seed"],
                                   "splits": {cfg["split"]: {"split_id": cfg["split_id"]}}}, load_registry())
    assert script._nuisance(cfg) == I.DEFAULT_NUISANCE


@sim_needed
def test_information_script_tiny_run_and_cross_check(tmp_path):
    import json

    from conftest import load_module
    from lenser.sim.deeplense_like import SimSettings

    script = load_module("scripts/p3_information.py", "p3_information_tiny")
    cfg = {"base_seed": 3, "split_id": 0, "n_per_class": 2, "rcond": 1e-8, "refit_max_nfev": 20,
           "nuisance": [{"block": b, "index": i, "param": p, "step": s, "kind": k} for b, i, p, s, k in I.DEFAULT_NUISANCE]}
    settings = SimSettings(num_pix=40, pix_scale=0.15, n_sub=5, vortex_n=10).to_dict()
    out = script.run_variant(cfg, settings, workers=2)
    for label in ("cdm", "axion"):
        pi = out[label]["per_image"]
        assert len(pi["snr_oracle"]) == 2
        assert all(l <= o + 1e-9 for l, o in zip(pi["snr_linear"], pi["snr_oracle"]))
    ref = {"results": {"classes": {k: {"snr": v["per_image"]["snr_oracle"]} for k, v in out.items()}}}
    (tmp_path / "o.json").write_text(json.dumps(ref))
    from unittest import mock
    with mock.patch("lenser.results_io.read_results", lambda p: json.loads(open(p).read())):
        diffs = script.cross_check_oracle(out, tmp_path / "o.json")
    assert max(diffs.values()) == 0.0


@sim_needed
def test_information_run_resumes_from_checkpoints_with_identical_results(tmp_path):
    """D-048: blocks are saved as they finish; a restarted run reuses them and gives the same numbers."""
    from conftest import load_module
    from lenser.checkpoint import ChunkCheckpoint, make_stamp
    from lenser.sim.deeplense_like import SimSettings

    script = load_module("scripts/p3_information.py", "p3_information_ckpt")
    cfg = {"base_seed": 3, "split_id": 0, "n_per_class": 3, "rcond": 1e-8, "refit_max_nfev": 20, "checkpoint_block": 2,
           "classes": ["cdm"],
           "nuisance": [{"block": b, "index": i, "param": p, "step": s, "kind": k} for b, i, p, s, k in I.DEFAULT_NUISANCE]}
    settings = SimSettings(num_pix=40, pix_scale=0.15, n_sub=5, vortex_n=10).to_dict()
    stamp = make_stamp(config_sha256="x", seed=3, git_commit="c", worktree="clean", dataset_version="d")
    ck = ChunkCheckpoint(tmp_path / "chunks", stamp)
    full = script.run_variant(cfg, settings, workers=2, ckpt=ck, variant="v")
    assert sorted(p.name for p in (tmp_path / "chunks").glob("*.json")) == ["v__cdm__000000.json", "v__cdm__000002.json"]
    # simulate an interruption: drop the second block, run again, only it is recomputed
    (tmp_path / "chunks" / "v__cdm__000002.json").unlink()
    again = script.run_variant(cfg, settings, workers=2, ckpt=ChunkCheckpoint(tmp_path / "chunks", stamp), variant="v")
    assert again["cdm"]["per_image"] == full["cdm"]["per_image"]
    plain = script.run_variant(cfg, settings, workers=2)
    assert plain["cdm"]["per_image"] == full["cdm"]["per_image"]


@sim_needed
def test_information_resume_two_classes_middle_block_and_stale_stamp(tmp_path):
    """QA F6: two classes, a missing MIDDLE block, whole-output equality, and a stale stamp refuses old chunks."""
    import json

    import pytest

    from conftest import load_module
    from lenser.checkpoint import ChunkCheckpoint, make_stamp
    from lenser.sim.deeplense_like import SimSettings

    script = load_module("scripts/p3_information.py", "p3_information_ckpt2")
    cfg = {"base_seed": 5, "split_id": 0, "n_per_class": 5, "rcond": 1e-8, "refit_max_nfev": 10, "checkpoint_block": 2,
           "classes": ["cdm", "axion"],
           "nuisance": [{"block": b, "index": i, "param": p, "step": s, "kind": k} for b, i, p, s, k in I.DEFAULT_NUISANCE]}
    settings = SimSettings(num_pix=40, pix_scale=0.15, n_sub=5, vortex_n=10).to_dict()
    stamp = make_stamp(config_sha256="x", seed=5, git_commit="c", worktree="clean", dataset_version="d")
    root = tmp_path / "chunks"
    full = script.run_variant(cfg, settings, workers=2, ckpt=ChunkCheckpoint(root, stamp), variant="v")
    assert len(list(root.glob("*.json"))) == 6                     # 3 blocks (2, 2, 1) per class
    (root / "v__axion__000002.json").unlink()
    again = script.run_variant(cfg, settings, workers=2, ckpt=ChunkCheckpoint(root, stamp), variant="v")
    assert json.dumps(again, sort_keys=True, default=str) == json.dumps(full, sort_keys=True, default=str)
    stale = make_stamp(config_sha256="x", seed=5, git_commit="OTHER", worktree="clean", dataset_version="d")
    from lenser.checkpoint import StaleCheckpointError
    with pytest.raises(StaleCheckpointError):
        script.run_variant(cfg, settings, workers=2, ckpt=ChunkCheckpoint(root, stale), variant="v")
    # recheck: resuming with a different block size must not silently mix block layouts
    with pytest.raises(SystemExit):
        script.run_variant({**cfg, "checkpoint_block": 3}, settings, workers=2, ckpt=ChunkCheckpoint(root, stamp),
                           variant="v")


def test_nan_condition_numbers_survive_a_checkpoint_round_trip(tmp_path):
    """QA F5: chunks are strict JSON, so NaN is stored as null and read back as NaN."""
    import numpy as np

    from lenser.checkpoint import ChunkCheckpoint, make_stamp

    stamp = make_stamp(config_sha256="x", seed=1, git_commit="c", worktree="clean", dataset_version="d")
    ck = ChunkCheckpoint(tmp_path, stamp)
    rows = [{"snr": 1.0, "cond": float("nan")}]
    from conftest import load_module
    script = load_module("scripts/p3_information.py", "p3_information_nan")
    ck.save("v__cdm__000000", script.nan_to_none(rows))
    back = ck.load("v__cdm__000000")
    arr = np.array([np.nan if x["cond"] is None else x["cond"] for x in back], dtype=np.float64)
    assert np.isnan(arr[0])
