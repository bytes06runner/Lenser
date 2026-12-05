"""Counterfactual triplet bank: build, resume, verify, pairing (stage 3, D-159, D-160)."""

import importlib.util
import json

import numpy as np
import pytest

sim_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy")),
                                reason="needs the sim extra")


def _spec(**kw):
    settings = {"num_pix": 24, "pix_scale": 0.2, "n_sub": 3, "vortex_n": 5, "noise": False, "psf_fwhm": None}
    spec = {"settings": settings, "world": {"main_halo_mass": {"log_uniform": [5e11, 2e12]},
                                            "multipole_a4_sigma": {"uniform": [0.0, 0.02]}},
            "base_seed": 11, "split_id": 0, "n_lenses": 5, "shard_size": 2, "r0_share": 0.0}
    spec.update(kw)
    return spec


def _quiet(*_):
    return None


@sim_needed
def test_triplet_classes_share_the_lens_and_match_the_simulator():
    from lenser.sim import bank
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    spec = _spec()
    sim = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(spec["settings"]))
    seed = bank.lens_seed(11, 0, 3)
    w, parts, world, r0 = bank.triplet_parts(sim, spec["world"], seed, 0.0)
    for c in ("cdm", "axion"):
        ref = w.draw(c, seed)                      # what the simulator itself draws for this class and seed
        assert parts[c].lens_list == ref.lens_list and parts[c].lens_kw == ref.lens_kw
        np.testing.assert_array_equal(raymap.ray_map(w, parts[c]), raymap.ray_map(w, ref))
    ref0 = w.draw("no_sub", seed)
    assert parts["no_sub"].lens_list == ref0.lens_list and parts["no_sub"].lens_kw == ref0.lens_kw
    # the classes differ only in substructure
    k = parts["cdm"].n_macro
    assert parts["cdm"].lens_kw[:k] == parts["axion"].lens_kw[:k] == parts["no_sub"].lens_kw[:k]


@sim_needed
@pytest.mark.skipif(importlib.util.find_spec("pyHalo") is None, reason="needs the halo extra")
def test_triplet_with_pyhalo_and_line_of_sight_matches_simulator():
    from lenser.sim import bank
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    settings = {"num_pix": 20, "pix_scale": 0.2, "vortex_n": 5, "noise": False, "psf_fwhm": None,
                "substructure_model": "pyhalo_cdm", "pyhalo_los_normalization": 1.0}
    sim = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(settings))
    seed = bank.lens_seed(5, 0, 0)
    w, parts, _, _ = bank.triplet_parts(sim, {}, seed, 0.0)
    assert parts["cdm"].n_line_of_sight > 0
    for c in ("no_sub", "cdm", "axion"):
        ref = w.draw(c, seed)
        np.testing.assert_allclose(raymap.ray_map(w, parts[c]), raymap.ray_map(w, ref), rtol=0, atol=1e-12)


@sim_needed
def test_bank_build_resume_verify_and_reconstruct(tmp_path):
    from lenser.sim import bank

    spec = _spec()
    man = bank.build(spec, tmp_path / "b", log=_quiet)
    assert man["n_shards"] == 3 and man["complete"]
    b = bank.load(tmp_path / "b")
    assert b["beta_smooth"].shape == (5, 2, 24, 24) and b["delta_cdm"].dtype == np.float16
    # class maps rebuilt from the stored smooth map and float16 deltas match a direct computation
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    sim = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(spec["settings"]))
    w, parts, _, _ = bank.triplet_parts(sim, spec["world"], bank.lens_seed(11, 0, 4), 0.0)
    for label, c in ((0, "no_sub"), (1, "cdm"), (2, "axion")):
        direct = raymap.ray_map(w, parts[c])
        delta = np.abs(direct - raymap.ray_map(w, parts["no_sub"])).max()
        np.testing.assert_allclose(bank.class_map(b, 4, label), direct, atol=2e-3 * delta + 1e-6, rtol=0)
    assert np.abs(b["delta_cdm"][4]).max() > 0 and np.abs(b["delta_axion"][4]).max() > 0
    # resume: delete one shard; only it is rebuilt, identical
    target = tmp_path / "b" / "shard_0000002.npz"
    before = np.load(target)["beta_smooth"].copy()
    target.unlink()
    logs = []
    bank.build(spec, tmp_path / "b", log=logs.append)
    assert "1 shard(s) to build" in logs[0]
    np.testing.assert_array_equal(np.load(target)["beta_smooth"], before)
    with pytest.raises(ValueError):
        bank.build(_spec(base_seed=12), tmp_path / "b", log=_quiet)
    (tmp_path / "b" / "shard_0000000.json").write_text(json.dumps([]))
    with pytest.raises(ValueError):
        bank.load(tmp_path / "b")


@sim_needed
def test_split_build_across_machines_merges(tmp_path):
    import shutil

    from lenser.sim import bank

    spec = _spec()
    bank.build(spec, tmp_path / "m0", only=(0, 2), log=_quiet)
    m1 = bank.build(spec, tmp_path / "m1", only=(1, 2), log=_quiet)
    assert not m1["complete"]
    with pytest.raises(ValueError):
        bank.load(tmp_path / "m1")
    for p in (tmp_path / "m1").glob("shard_*"):
        shutil.copy(p, tmp_path / "m0" / p.name)
    assert bank.write_manifest(tmp_path / "m0")["complete"]
    whole = bank.load(tmp_path / "m0")
    one = bank.load(bank.build(spec, tmp_path / "w", log=_quiet) and tmp_path / "w")
    np.testing.assert_array_equal(whole["beta_smooth"], one["beta_smooth"])
    # a limit reads only the first lenses and gives the same rows as slicing the whole bank
    n = len(whole["index"])
    assert n > 1
    for lim in (1, n - 1, n, n + 5):
        part = bank.load(tmp_path / "m0", limit=lim)
        k = min(lim, n)
        for key in ("beta_smooth", "delta_cdm", "delta_axion", "index"):
            np.testing.assert_array_equal(part[key], whole[key][:k])
        assert part["meta"] == whole["meta"][:k]


@sim_needed
def test_r0_share_and_split_disjointness(tmp_path):
    from lenser.hashing import array_sha256, assert_disjoint
    from lenser.sim import bank
    from lenser.sim import deeplense_like as dl

    spec = _spec(n_lenses=40)
    sim = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(spec["settings"]))
    flags = []
    for i in range(40):
        a, ma = bank.entry(sim, spec["world"], 11, 0, i, r0_share=0.3)
        b, mb = bank.entry(sim, spec["world"], 11, 0, i, r0_share=0.0)
        flags.append(ma["r0_lens"])
        if ma["r0_lens"]:
            assert ma["world"] == {} and ma["params"]["main_halo_mass"] == sim.s.main_halo_mass
        else:
            assert np.array_equal(a["cdm"], b["cdm"])
    assert 4 <= sum(flags) <= 22
    t = bank.load(bank.build(_spec(n_lenses=2), tmp_path / "t", log=_quiet) and tmp_path / "t")
    v = bank.load(bank.build(_spec(n_lenses=2, split_id=1), tmp_path / "v", log=_quiet) and tmp_path / "v")
    assert_disjoint({"train": [array_sha256(x) for x in t["beta_smooth"]],
                     "val": [array_sha256(x) for x in v["beta_smooth"]]})


@sim_needed
def test_analytic_params_equal_the_triplet_lens_kwargs():
    from lenser.sim import bank
    from lenser.sim import deeplense_like as dl

    spec = _spec(world={"main_halo_mass": {"log_uniform": [5e11, 2e12]}, "lens_e_sigma": {"uniform": [0.0, 0.3]},
                        "multipole_a3_sigma": {"uniform": [0.0, 0.02], "keep_probability": 0.4},
                        "multipole_a4_sigma": {"uniform": [0.0, 0.02]}, "n_sub": {"uniform": [2, 6]}})
    sim = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(spec["settings"]))
    for i in range(12):
        seed = bank.lens_seed(11, 0, i)
        _, parts, _, _ = bank.triplet_parts(sim, spec["world"], seed, 0.3)
        a = bank.analytic_params(sim, spec["world"], seed, 0.3)
        k = parts["cdm"].n_macro
        kw = parts["cdm"].lens_kw
        want = [kw[0]["theta_E"], kw[0]["e1"], kw[0]["e2"], kw[1]["gamma1"], kw[1]["gamma2"]]
        mp = {d["m"]: d for d in kw[2:k]}
        for m in (3, 4):
            want += [mp[m]["a_m"], mp[m]["phi_m"]] if m in mp else [0.0, 0.0]
        np.testing.assert_array_equal(a["macro"], want)
        for c in ("cdm", "axion"):
            pms = [[d["center_x"], d["center_y"], d["theta_E"]] for n, d in zip(parts[c].lens_list[k:], parts[c].lens_kw[k:])
                   if n == "POINT_MASS"]
            np.testing.assert_array_equal(a[c], np.array(pms, dtype=float).reshape(-1, 3))
    tab = bank.analytic_table(spec, [0, 5, 7])
    assert tab["macro"].shape == (3, 9) and tab["axion"].shape == (3, 5, 3)
    np.testing.assert_array_equal(tab["macro"][1], bank.analytic_params(sim, spec["world"], bank.lens_seed(11, 0, 5), spec["r0_share"])["macro"])


@sim_needed
@pytest.mark.skipif(importlib.util.find_spec("pyHalo") is None, reason="needs the halo extra")
def test_foreground_map_and_painter_with_line_of_sight_match_lenstronomy(tmp_path):
    """The foreground bank draws the same line of sight as the triplet; with its displacement the painter reproduces
    lenstronomy's supersampling-4 render of a multi-plane lens with a vortex (D-161 amendment 2)."""
    import dataclasses

    import torch

    from lenser import s3_stream as S
    from lenser.sim import bank
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    settings = {"num_pix": 40, "pix_scale": 0.1, "vortex_n": 30, "noise": False, "psf_fwhm": 0.15,
                "substructure_model": "pyhalo_cdm", "pyhalo_los_normalization": 1.0}
    sim = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(settings))
    seed = bank.lens_seed(5, 0, 1)
    w, parts, _, _ = bank.triplet_parts(sim, {}, seed, 0.0)
    fg = bank.foreground_map(sim, {}, seed, 0.0)
    assert fg is not None and np.abs(fg).max() > 0
    ax = parts["axion"]
    n = ax.n_line_of_sight
    los_z = ax.lens_redshifts[len(ax.lens_redshifts) - n:]
    assert any(z < sim.s.z_lens for z in los_z)
    rec = S.Recipe.from_settings(sim.s)
    d = S.draw_paint(np.random.default_rng(0), np.zeros(1, bool),
                     {"source_shares": {"real": 0, "clumpy": 0, "sersic": 1}, "flux_factor_log_uniform": [1, 1],
                      "sersic_r_log_uniform": [0.15, 0.15], "sersic_n_uniform": [1, 1], "sersic_e_max": 0.1,
                      "clumps_count": [1, 1], "clumps_flux_share": [0.1, 0.1], "clumps_r_log_uniform": [0.05, 0.05],
                      "clumps_spread": [0.5, 0.5], "psf_shares": {"gaussian": 1, "moffat": 0},
                      "psf_fwhm_log_uniform": [0.15, 0.15], "moffat_beta_uniform": [3, 3],
                      "pixel_scale": {"keep_probability": 1, "uniform": [0.1, 0.1]},
                      "background_rms_log_uniform": [0.01, 0.01], "log10_exp_time_uniform": [3, 3],
                      "double_poisson_probability": 0}, rec, 0)
    d.update(offset=np.array([[0.05, -0.04]]), exp_time=np.array([1000.0]), shift=np.zeros((1, 2)), d4=np.zeros(1, int))
    src = [{"amp": float(d["flux"][0] / S.sersic_total_flux(1.0, d["R"][0], d["n"][0])), "R_sersic": float(d["R"][0]),
            "n_sersic": float(d["n"][0]), "e1": float(d["e1"][0]), "e2": float(d["e2"][0]), "center_x": 0.05,
            "center_y": -0.04}]
    ss4 = dl.DeepLenseLikeSimulator(dataclasses.replace(w.s, supersampling=4))
    ref = 1000.0 * ss4.render_flux(ax.lens_list, ax.lens_kw, ["SERSIC_ELLIPSE"], src, ax.lens_redshifts)
    a = bank.analytic_from_parts(ax)
    beta = torch.tensor(raymap.ray_map(w, ax))[None]
    errs = []
    for use_fg in (False, True):
        an = {"macro": torch.tensor(a["macro"])[None], "pm": torch.tensor(a["pm"])[None]}
        if use_fg:
            an["fg"] = torch.tensor(fg)[None]
        got = S.paint(beta, d, None, rec, 40, noise=False, analytic=an)[0].numpy()
        errs.append(np.abs(got - ref).max() / np.abs(ref).max())
    assert errs[1] < 2e-3 and errs[1] < errs[0], errs
    # the foreground bank stores the same maps (float16)
    spec = {"settings": settings, "world": {}, "base_seed": 5, "split_id": 0, "n_lenses": 2, "shard_size": 2,
            "r0_share": 0.0, "kind": "foreground"}
    bank.build(spec, tmp_path / "fg", log=lambda *_: None)
    fb = bank.load(tmp_path / "fg")
    assert fb["delta_fg"].dtype == np.float16 and fb["has_los"].all()
    np.testing.assert_allclose(fb["delta_fg"][1].astype(float), fg, atol=1e-5)
