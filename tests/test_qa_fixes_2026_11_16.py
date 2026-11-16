"""Tests for the fixes to the 2026-11-16 code review (docs/audits/QA_2026-11-16_code.md, findings F1-F16)."""

from __future__ import annotations

import subprocess

import numpy as np
import pytest

from lenser import uncertainty as U


# ---------------------------------------------------------------- F1-F3: code fingerprint

def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture()
def tiny_repo(tmp_path):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.name", "t")
    _git(tmp_path, "config", "user.email", "t@example.org")
    (tmp_path / "src").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1\n")
    (tmp_path / "docs" / "n.md").write_text("note\n")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-qm", "c1")
    return tmp_path


def test_code_fingerprint_ignores_docs_commits_but_not_code(tiny_repo):
    from lenser.provenance import code_fingerprint, git_commit

    f0, c0 = code_fingerprint(tiny_repo), git_commit(tiny_repo)
    (tiny_repo / "docs" / "n.md").write_text("changed note\n")
    _git(tiny_repo, "commit", "-qam", "docs only")
    assert git_commit(tiny_repo) != c0
    assert code_fingerprint(tiny_repo) == f0          # F3: a docs-only commit keeps resumable chunks valid
    (tiny_repo / "docs" / "n.md").write_text("uncommitted note\n")
    (tiny_repo / "docs" / "new.md").write_text("untracked\n")
    assert code_fingerprint(tiny_repo) == f0          # uncommitted docs edits do not count either
    (tiny_repo / "src" / "new.py").write_text("y = 1\n")
    assert code_fingerprint(tiny_repo) != f0          # an untracked code file does
    (tiny_repo / "src" / "new.py").unlink()
    (tiny_repo / "src" / "a.py").write_text("x = 2\n")
    assert code_fingerprint(tiny_repo) != f0          # uncommitted code edit
    _git(tiny_repo, "commit", "-qam", "code")
    assert code_fingerprint(tiny_repo) != f0          # F1: committed code change is detected


# ---------------------------------------------------------------- F4: config validation

def test_information_config_validation_fails_early():
    from conftest import load_module

    script = load_module("scripts/p3_information.py", "p3_information_validate")
    good = {"preset": "deeplensesim_model_I", "n_per_class": 2, "classes": ["cdm"], "variants": {"a_1.b-c": {}}}
    script.validate_config(good)
    for bad in ({**good, "n_per_class": 0}, {**good, "classes": ["sphere"]},
                {**good, "variants": {"bad name/x": {}}}):
        with pytest.raises(SystemExit):
            script.validate_config(bad)
    with pytest.raises(SystemExit):
        script.validate_config({**good, "checkpoint_block": 0})
    # workers does not change the numbers; checkpoint_block changes the chunk layout, so it must stay in the stamp
    assert script.RUN_ONLY_KEYS == ("workers",)


# ---------------------------------------------------------------- F7, F8, F9: noise floor

def test_noise_floor_never_draws_a_zero_probability_class():
    p = np.array([[0.0, 1.0, 0.0], [0.5, 0.0, 0.5]] * 50)
    seen = []
    U.calibration_noise_floor(p, lambda a, b: seen.append(b.copy()) or 0.0, n_resamples=50, seed=3)
    labels = np.concatenate(seen).reshape(50, -1)
    assert np.all(labels[:, 0::2] == 1)                 # the certain rows always give class 1
    assert not np.any(labels[:, 1::2] == 1)             # zero-probability class never drawn


def test_noise_floor_draw_at_u_zero_picks_the_first_possible_class(monkeypatch):
    """F7: with u = 0 exactly, the old rule (u > cum) picked class 0 even when its probability is 0."""
    class Zeros:
        def random(self, n):
            return np.zeros(n)

    monkeypatch.setattr(U.np.random, "default_rng", lambda seed=None: Zeros())
    seen = []
    U.calibration_noise_floor(np.array([[0.0, 1.0, 0.0]]), lambda a, b: seen.append(b.copy()) or 0.0, 1)
    assert seen[0].tolist() == [1]


def test_noise_floor_draw_frequencies_match_probabilities():
    p = np.tile([0.2, 0.3, 0.5], (2000, 1))
    seen = []
    U.calibration_noise_floor(p, lambda a, b: seen.append(b.copy()) or 0.0, n_resamples=5, seed=0)
    freq = np.bincount(np.concatenate(seen), minlength=3) / (5 * 2000)
    assert np.allclose(freq, [0.2, 0.3, 0.5], atol=0.015)


def test_noise_floor_p_value_is_roughly_uniform_for_a_calibrated_model():
    rng = np.random.default_rng(11)
    pvals = []
    for rep in range(40):
        lg = rng.normal(size=(400, 3)) * 1.5
        p = np.exp(lg) / np.exp(lg).sum(1, keepdims=True)
        y = (rng.random(400)[:, None] >= np.cumsum(p, 1)).sum(1)
        pvals.append(U.calibration_noise_floor(p, lambda a, b: U.ece(a, b, binning="equal_mass"), 99, seed=rep,
                                               observed_labels=y)["p_value"])
    pvals = np.array(pvals)
    assert 0.3 < pvals.mean() < 0.7                     # uniform has mean 0.5
    assert np.mean(pvals < 0.05) <= 0.15                # no gross excess of false alarms
    assert pvals.min() >= 1 / 100                       # smallest possible p-value is 1 / (B + 1)


@pytest.mark.parametrize("kwargs", [
    {"probs": np.array([[1.2, -0.2]])},                 # negative entry
    {"probs": np.array([[0.5, 0.5]]), "n_resamples": 0},
    {"probs": np.array([[0.5, 0.5]] * 3), "observed_labels": np.array([0, 1])},
])
def test_noise_floor_input_checks(kwargs):
    kw = {"estimator": U.ece, "n_resamples": 5, **kwargs}
    with pytest.raises(ValueError):
        U.calibration_noise_floor(**kw)


# ---------------------------------------------------------------- F10: SIS host reference values

def test_sis_host_mass_pinned_reference_and_guard():
    pytest.importorskip("astropy")
    from lenser.sim import deeplense_like as dl

    # Regression pin (values printed by this function on 2026-11-16 and checked by the round-trip test in
    # tests/test_pyhalo_population.py): theta_E = 1 arcsec, z = 0.5 -> 1.0, H0 = 70, Om0 = 0.3, Ob0 = 0.05.
    out = dl.sis_host_log_m200(1.0, 0.5, 1.0, 70.0, 0.3, 0.05)
    assert out["sigma_v_km_s"] == pytest.approx(284.513, rel=1e-4)
    assert out["log_m200"] == pytest.approx(13.2184, abs=1e-3)
    assert out["r200_kpc"] == pytest.approx(439.24, rel=1e-4)
    # scaling check independent of the pin: sigma ~ sqrt(theta_E), M200 ~ sigma^3
    out4 = dl.sis_host_log_m200(4.0, 0.5, 1.0, 70.0, 0.3, 0.05)
    assert out4["sigma_v_km_s"] / out["sigma_v_km_s"] == pytest.approx(2.0, rel=1e-9)
    assert out4["log_m200"] - out["log_m200"] == pytest.approx(3 * np.log10(2.0), abs=1e-9)
    for bad in (0.0, -1.0, float("nan")):
        with pytest.raises(ValueError):
            dl.sis_host_log_m200(bad, 0.5, 1.0, 70.0, 0.3, 0.05)


# ---------------------------------------------------------------- F12: resampling edges

def test_resample_same_grid_is_identity_and_guards_scales():
    pytest.importorskip("scipy")
    from lenser.sim.resample import fov_num_pix, resample_to_grid

    img = np.random.default_rng(0).random((64, 64))
    out = resample_to_grid(img, 0.05, 64, 0.05)
    assert np.allclose(out, img)                        # no border lost to round-off
    # awkward ratio: every output pixel inside the input field of view must be filled
    s_in, s_out, n_out = 0.1, 0.05, 150
    n_in = fov_num_pix(n_out, s_out, s_in)
    res = resample_to_grid(np.ones((n_in, n_in)), s_in, n_out, s_out, fill=np.nan, conserve_flux=False)
    assert not np.isnan(res).any()
    with pytest.raises(ValueError):
        fov_num_pix(10, 0.05, 0.0)
