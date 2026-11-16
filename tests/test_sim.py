"""Tests for lenser.sim.deeplense_like.

Pure parts (settings, seeds, sampler) run everywhere; image tests need the `sim` extra
(lenstronomy + astropy) and are skipped without it.
"""

import dataclasses

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module
from lenser.hashing import array_sha256, assert_disjoint
from lenser.sim import deeplense_like as dl

# ---------------------------------------------------------------- pure parts


def test_presets_differ_only_in_documented_switches():
    a, b = dl.PRESETS["deeplensesim_model_I"].to_dict(), dl.PRESETS["model_I_corrected"].to_dict()
    assert {k for k in a if a[k] != b[k]} == {"einstein_radius_convention", "double_poisson", "n_sub_poisson"}


def test_defaults_match_deeplensesim_values():
    s = dl.SimSettings()
    assert (s.num_pix, s.pix_scale, s.psf_fwhm, s.background_rms) == (150, 0.05, 0.087, 0.01)
    assert (s.n_sub, s.sub_slope, s.sub_m_min, s.sub_m_max) == (25, -0.9, 1e6, 1e10)
    assert (s.vortex_mass, s.vortex_n, s.log10_axion_mass_range) == (3e10, 100, (-24.0, -22.0))
    assert (s.lens_e1, s.shear_gamma1, s.main_halo_mass) == (0.1, 0.05, 1e12)


def test_from_dict_rejects_unknown_keys_and_reads_yaml_strings():
    with pytest.raises(ValueError, match="unknown"):
        dl.SimSettings.from_dict({"num_pixels": 64})
    s = dl.SimSettings.from_dict(yaml.safe_load("main_halo_mass: 2.0e12\nlog10_exp_time_range: [3, 3.2]\n"))
    assert s.main_halo_mass == 2.0e12 and s.log10_exp_time_range == (3.0, 3.2)


def test_settings_validation():
    with pytest.raises(ValueError):
        dl.SimSettings(einstein_radius_convention="newtonian")
    with pytest.raises(ValueError):
        dl.SimSettings(sub_slope=-1.0)


def test_image_seed_rejects_bad_values_and_separates_splits():
    with pytest.raises(ValueError):
        dl.image_seed(1, -1, 0, 0)
    with pytest.raises(ValueError):
        dl.image_seed(1, True, 0, 0)
    a = dl.image_seed(7, 0, 1, 5).generate_state(4)
    b = dl.image_seed(7, 1, 1, 5).generate_state(4)
    assert not np.array_equal(a, b)
    assert np.array_equal(a, dl.image_seed(7, 0, 1, 5).generate_state(4))


def test_component_streams_are_independent_and_reproducible():
    seed = dl.image_seed(3, 0, 0, 0)
    x1 = dl.component_rng(seed, "source").random(3)
    x2 = dl.component_rng(seed, "source").random(3)
    y = dl.component_rng(seed, "noise").random(3)
    assert np.array_equal(x1, x2) and not np.array_equal(x1, y)


def test_sampler_matches_source_check_sampler():
    sc = load_module("scripts/p2_source_check.py", "p2_source_check_for_sim")
    a = dl.sample_power_law(np.random.default_rng(5), 1000, 1e6, 1e10, -0.9)
    b = sc.sample_power_law(np.random.default_rng(5), 1000, 1e6, 1e10, -0.9)
    assert np.allclose(a, b)


def test_vortex_length_formula():
    # DeepLenseSim: 0.06 * (2 m)^-1 * 1e-22; m = 1e-23 eV -> 0.3 arcsec
    assert dl.deeplensesim_vortex_half_length(1e-23) == pytest.approx(0.3)


# ---------------------------------------------------------------- images (need the sim extra)

sim_needed = pytest.mark.skipif(
    not all(__import__("importlib").util.find_spec(m) for m in ("lenstronomy", "astropy")),
    reason="needs the sim extra (lenstronomy, astropy)")


@pytest.fixture(scope="module")
def small():
    # Small and fast: 32x32 pixels, few subhalos and vortex points
    s = dataclasses.replace(dl.SimSettings(), num_pix=32, pix_scale=0.15, n_sub=5, vortex_n=10)
    return dl.DeepLenseLikeSimulator(s)


@sim_needed
def test_same_seed_same_image_and_params(small):
    a, pa = small.simulate("cdm", dl.image_seed(1, 0, 1, 0))
    b, pb = small.simulate("cdm", dl.image_seed(1, 0, 1, 0))
    assert np.array_equal(a, b) and pa == pb
    assert a.dtype == np.float32 and a.shape == (32, 32) and np.isfinite(a).all() and (a >= 0).all()


@sim_needed
def test_classes_have_expected_ingredients(small):
    _, p0 = small.simulate("no_sub", dl.image_seed(1, 0, 0, 0))
    _, p1 = small.simulate("cdm", dl.image_seed(1, 0, 1, 0))
    _, p2 = small.simulate("axion", dl.image_seed(1, 0, 2, 0))
    assert "n_sub" not in p0 and "axion_mass_ev" not in p0
    assert p1["n_sub"] == 5 and len(p1["sub_masses"]) == 5
    assert 1e-24 <= p2["axion_mass_ev"] <= 1e-22
    with pytest.raises(ValueError):
        small.simulate("wdm", dl.image_seed(1, 0, 0, 0))


@sim_needed
def test_splits_are_disjoint_by_content_hash(small):
    splits = {}
    for split_id, name in enumerate(["train", "val", "test"]):
        splits[name] = [array_sha256(small.simulate(c, dl.image_seed(9, split_id, k, i))[0])
                        for k, c in enumerate(dl.CLASSES) for i in range(3)]
    assert_disjoint(splits)


@sim_needed
def test_switching_noise_keeps_everything_else_paired(small):
    seed = dl.image_seed(2, 0, 1, 4)
    quiet = dl.DeepLenseLikeSimulator(dataclasses.replace(small.s, noise=False))
    noisy_img, p_noisy = small.simulate("cdm", seed)
    clean_img, p_clean = quiet.simulate("cdm", seed)
    assert p_noisy == p_clean                 # same source, lens, subhalos, exposure
    assert not np.array_equal(noisy_img, clean_img)


@sim_needed
def test_einstein_radius_conventions_match_source_check():
    sc = load_module("scripts/p2_source_check.py", "p2_source_check_for_sim2")
    cfg = yaml.safe_load((REPO_ROOT / "configs/p2_source_check.yaml").read_text())["einstein_radius"]
    ref = sc.check_einstein_radius(cfg)
    lum = dl.DeepLenseLikeSimulator(dl.PRESETS["deeplensesim_model_I"])
    ang = dl.DeepLenseLikeSimulator(dl.PRESETS["model_I_corrected"])
    assert lum.theta_e(1e12) == pytest.approx(ref["theta_E_deeplensesim_arcsec"], rel=1e-6)
    assert ang.theta_e(1e12) == pytest.approx(ref["theta_E_angular_diameter_arcsec"], rel=1e-6)


@sim_needed
def test_substructure_changes_the_noiseless_image(small):
    quiet = dl.DeepLenseLikeSimulator(dataclasses.replace(small.s, noise=False))
    seed_nosub = dl.image_seed(4, 0, 0, 0)
    a, _ = quiet.simulate("no_sub", seed_nosub)
    b, _ = quiet.simulate("cdm", seed_nosub)  # same seed: same source and exposure, plus subhalos
    assert not np.allclose(a, b)


# ---------------------------------------------------------------- scripts/p2_generate.py

gen = load_module("scripts/p2_generate.py", "p2_generate")


def test_generate_rejects_repeated_split_ids():
    with pytest.raises(SystemExit):
        gen.validate_splits({"train": {"split_id": 0}, "test": {"split_id": 0}})


def test_generate_rejects_unknown_preset():
    with pytest.raises(SystemExit):
        gen.settings_from_config({"preset": "model_V"})


@sim_needed
def test_generate_tiny_dataset(tmp_path):
    cfg = {"name": "t", "preset": "deeplensesim_model_I", "base_seed": 1, "shard_size": 2,
           "overrides": {"num_pix": 24, "pix_scale": 0.2, "n_sub": 3, "vortex_n": 5},
           "splits": {"train": {"split_id": 0, "n_per_class": 3}, "val": {"split_id": 1, "n_per_class": 1}},
           "estimate_for_images": 1000}
    reg = [{"base_seed": 1, "split_id": 0, "dataset": "t", "split": "train", "role": "train"},
           {"base_seed": 1, "split_id": 1, "dataset": "t", "split": "val", "role": "val"}]
    out = gen.generate(cfg, tmp_path, registry=reg)
    assert out["n_images"] == 12 and out["splits_disjoint_by_content_hash"]
    arr = np.concatenate([np.load(tmp_path / "train" / "cdm" / f) for f in ("images_00000.npy", "images_00001.npy")])
    assert arr.shape == (3, 24, 24) and arr.dtype == np.float32
    lines = (tmp_path / "train" / "cdm" / "params.jsonl").read_text().splitlines()
    assert len(lines) == 3 and '"n_sub": 3' in lines[0]
    assert "estimate" in out and out["files"]


# ---------------------------------------------------------------- audit P2 fixes (F2, F11, F13)

def test_defaults_cover_every_deeplensesim_constant():
    s = dl.SimSettings()
    expected = {
        "psf_truncation": 3.0, "supersampling": 1, "log10_exp_time_range": (3.0, 3.5), "double_poisson": True,
        "H0": 70.0, "Om0": 0.3, "Ob0": 0.05, "z_lens": 0.5, "z_source": 1.0,
        "einstein_radius_convention": "deeplensesim", "lens_e2": 0.0, "shear_gamma2": 0.0,
        "source_amp": 20.0, "source_r_sersic": 0.25, "source_n_sersic": 1.0, "source_e1": -0.1, "source_e2": 0.1,
        "source_offset_max": 0.35, "source_knots": 0, "n_sub_poisson": False, "sub_r_min": 0.25, "sub_r_max": 2.0,
        "main_halo_log10_mass_sigma": 0.0, "lens_e_sigma": 0.0, "shear_sigma": 0.0,
    }
    assert {k: getattr(s, k) for k in expected} == expected


def _reg(*entries):
    return [dict(zip(("base_seed", "split_id", "dataset", "split", "role"), e)) for e in entries]


def test_registry_refuses_reusing_a_training_seed():
    entries = _reg((1, 0, "a", "train", "train"), (1, 0, "b", "test", "test"))
    with pytest.raises(SystemExit):
        gen.check_registry(entries)


def test_registry_allows_declared_pairing_with_a_test_split_only():
    ok = _reg((1, 2, "a", "test", "test"), (1, 2, "b", "test", "test"))
    ok[1]["pairs_with"] = "a/test"
    gen.check_registry(ok)
    bad = _reg((1, 0, "a", "train", "train"), (1, 0, "b", "test", "test"))
    bad[1]["pairs_with"] = "a/train"
    with pytest.raises(SystemExit):
        gen.check_registry(bad)


def test_config_must_be_registered():
    entries = _reg((1, 0, "a", "train", "train"))
    gen.check_config_against_registry({"name": "a", "base_seed": 1, "splits": {"train": {"split_id": 0}}}, entries)
    with pytest.raises(SystemExit):
        gen.check_config_against_registry({"name": "a", "base_seed": 1, "splits": {"train": {"split_id": 5}}}, entries)


def test_committed_registry_is_valid_and_covers_committed_configs():
    reg = yaml.safe_load((REPO_ROOT / "configs/split_registry.yaml").read_text())["entries"]
    gen.check_registry(reg)
    for path in sorted((REPO_ROOT / "configs").glob("p2_generate_*.yaml")):
        gen.check_config_against_registry(yaml.safe_load(path.read_text()), reg)


@sim_needed
def test_golden_values_tripwire():
    """Fails if a package update changes the noiseless images (lenstronomy is pinned; see D-020).

    It does NOT cover the noise step (noise is off here; the noise formulas are covered by the
    determinism and pairing tests). Compared to 1e-5 relative, values recorded
    on 2026-11-15 with lenstronomy 1.14.3. If this fails after an intended upgrade, record a new
    decision entry and update the numbers; never change them silently.
    """
    s = dataclasses.replace(dl.SimSettings(), num_pix=32, pix_scale=0.15, n_sub=5, vortex_n=10, noise=False)
    sim = dl.DeepLenseLikeSimulator(s)
    golden = {"no_sub": (289556.7909424054, 2339.402587890625, 3188.92138671875),
              "cdm": (301791.95028978534, 408.6905822753906, 3607.388427734375),
              "axion": (297249.0812819938, 536.2633056640625, 2625.433837890625)}
    for c, label in enumerate(dl.CLASSES):
        img, _ = sim.simulate(label, dl.image_seed(11, 0, c, 0))
        got = (float(img.astype(np.float64).sum()), float(img[16, 8]), float(img.max()))
        assert got == pytest.approx(golden[label], rel=1e-5), label


# ---------------------------------------------------------------- re-check fixes (D1-D5)

def test_registry_role_must_match_split_name():
    with pytest.raises(SystemExit):
        gen.check_registry(_reg((1, 0, "a", "train", "test")))


def test_registry_rejects_duplicate_names_and_stray_pairings():
    with pytest.raises(SystemExit):
        gen.check_registry(_reg((1, 0, "a", "test", "test"), (1, 1, "a", "test", "test")))
    stray = _reg((1, 2, "a", "test", "test"), (1, 3, "b", "test", "test"))
    stray[1]["pairs_with"] = "a/test"          # different key: the pairing claim would be false
    with pytest.raises(SystemExit):
        gen.check_registry(stray)


def test_registry_and_config_require_real_ints():
    with pytest.raises(SystemExit):
        gen.check_registry(_reg((1.0, 0, "a", "train", "train")))
    entries = _reg((1, 0, "a", "train", "train"))
    with pytest.raises(SystemExit):
        gen.check_config_against_registry({"name": "a", "base_seed": 1.7, "splits": {"train": {"split_id": 0}}}, entries)
    with pytest.raises(SystemExit):
        gen.check_config_against_registry({"name": "a", "base_seed": "1", "splits": {"train": {"split_id": 0}}}, entries)


def test_registry_is_append_only_in_git_history():
    import subprocess
    rel = "configs/split_registry.yaml"
    current = yaml.safe_load((REPO_ROOT / rel).read_text())["entries"]
    commits = subprocess.run(["git", "log", "--format=%H", "--", rel], cwd=REPO_ROOT,
                             capture_output=True, text=True).stdout.split()
    for c in commits:
        old = subprocess.run(["git", "show", f"{c}:{rel}"], cwd=REPO_ROOT, capture_output=True, text=True)
        if old.returncode != 0:
            continue
        old_entries = yaml.safe_load(old.stdout)["entries"]
        assert current[:len(old_entries)] == old_entries, f"registry entries changed or removed since {c[:10]}"


def test_generator_refuses_to_overwrite_results(tmp_path):
    out = tmp_path / "r.json"
    out.write_text("{}")
    with pytest.raises(SystemExit, match="never overwritten"):
        gen.main([str(REPO_ROOT / "configs/p2_generate_timing_v1.yaml"), str(out)])
    assert out.read_text() == "{}"


@pytest.mark.parametrize("script", ["scripts/p2_source_check.py", "scripts/p2_inventory.py"])
def test_other_p2_scripts_refuse_to_overwrite(tmp_path, script):
    mod = load_module(script, script.replace("/", "_").replace(".py", "_ow"))
    out = tmp_path / "r.json"
    out.write_text("{}")
    with pytest.raises(SystemExit, match="never overwritten"):
        mod.main([str(REPO_ROOT / "configs/p2_source_check.yaml"), str(out)])
    assert out.read_text() == "{}"


# ---------------------------------------------------------------- U5: instrument-derived settings

@sim_needed
@pytest.mark.parametrize("instrument", sorted(dl.INSTRUMENTS))
def test_instrument_settings_come_from_lenstronomy(instrument):
    import importlib

    from lenstronomy.SimulationAPI.sim_api import SimAPI

    s, rec = dl.instrument_settings(instrument)
    spec = dl.INSTRUMENTS[instrument]
    band = getattr(importlib.import_module(spec["module"]), spec["cls"])(**spec["kwargs"]).kwargs_single_band()
    data = SimAPI(64, band, {"source_light_model_list": ["SERSIC_ELLIPSE"]}).kwargs_data
    assert s.pix_scale == band["pixel_scale"] and s.psf_fwhm == band["seeing"]
    assert s.background_rms == pytest.approx(data["background_rms"])
    assert 10 ** s.log10_exp_time_range[0] == pytest.approx(data["exposure_time"])
    assert s.noise and not s.double_poisson and s.num_pix == 64
    assert rec["derived"]["source_amp"] == s.source_amp > 0


@sim_needed
def test_fainter_source_has_smaller_amplitude_and_images_are_noisy():
    bright, _ = dl.instrument_settings("euclid_vis", source_magnitude=20.0)
    faint, _ = dl.instrument_settings("euclid_vis", source_magnitude=22.5)
    assert faint.source_amp == pytest.approx(bright.source_amp * 10 ** (-0.4 * 2.5), rel=1e-6)
    sim = dl.DeepLenseLikeSimulator(dataclasses.replace(bright, n_sub=3, vortex_n=5))
    quiet = dl.DeepLenseLikeSimulator(dataclasses.replace(bright, n_sub=3, vortex_n=5, noise=False))
    a, _ = sim.simulate("cdm", dl.image_seed(1, 0, 1, 0))
    b, _ = quiet.simulate("cdm", dl.image_seed(1, 0, 1, 0))
    assert a.shape == (64, 64) and not np.allclose(a, b)          # noise is really added


def test_unknown_instrument():
    if not all(__import__("importlib").util.find_spec(m) for m in ("lenstronomy", "astropy")):
        pytest.skip("needs the sim extra")
    with pytest.raises(ValueError):
        dl.instrument_settings("jwst")


def test_angular_diameter_distance_between_works_with_both_astropy_interfaces():
    """D-047: astropy 7 (Kaggle) has only angular_diameter_distance_z1z2; astropy 8 also takes two redshifts."""
    class Astropy7Like:
        def angular_diameter_distance(self, z):
            return ("one", z)

        def angular_diameter_distance_z1z2(self, z1, z2):
            return ("z1z2", z1, z2)

    class Astropy8Like:
        def angular_diameter_distance(self, z1, z2=None):
            return ("two", z1, z2)

    assert dl.angular_diameter_distance_between(Astropy7Like(), 0.5, 1.0) == ("z1z2", 0.5, 1.0)
    assert dl.angular_diameter_distance_between(Astropy8Like(), 0.5, 1.0) == ("two", 0.5, 1.0)


def test_angular_diameter_distance_between_lets_input_errors_propagate():
    """QA F11: a TypeError from bad input is not retried through the old astropy-7 method."""
    from lenser.sim import deeplense_like as dl

    class Astropy8Like:
        def angular_diameter_distance(self, z, z2=None, /):
            raise TypeError("bad input")

        def angular_diameter_distance_z1z2(self, z1, z2):
            raise AssertionError("must not fall back")

    with pytest.raises(TypeError, match="bad input"):
        dl.angular_diameter_distance_between(Astropy8Like(), "x", 1.0)
