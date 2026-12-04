"""Per-lens world draws and main-lens multipoles (stage 3, D-159)."""

import dataclasses
import importlib.util

import numpy as np
import pytest

sim_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy")),
                                reason="needs the sim extra")


def _settings(**kw):
    from lenser.sim import deeplense_like as dl

    return dataclasses.replace(dl.SimSettings(), num_pix=40, pix_scale=0.1, n_sub=4, vortex_n=7, noise=False, **kw)


def test_draw_world_is_deterministic_in_range_and_stream_stable():
    from lenser.sim import deeplense_like as dl

    base = _settings()
    rule = {"main_halo_mass": {"log_uniform": [5e11, 2e12]},
            "substructure_model": {"choice": ["deeplensesim_point_masses", "pyhalo_cdm"], "p": [0.25, 0.75]},
            "n_sub": {"uniform": [5, 40]},
            "pyhalo_los_normalization": {"uniform": [0.5, 1.5], "keep_probability": 0.3}}
    draws = [dl.draw_world(dl.image_seed(1, 0, c, i), rule, base) for c in range(3) for i in range(400)]
    assert draws[:5] == [dl.draw_world(dl.image_seed(1, 0, 0, i), rule, base) for i in range(5)]
    m = np.array([d["main_halo_mass"] for d in draws])
    assert m.min() >= 5e11 and m.max() <= 2e12
    assert all(isinstance(d["n_sub"], int) and 5 <= d["n_sub"] <= 40 for d in draws)
    share = np.mean([d["substructure_model"] == "pyhalo_cdm" for d in draws])
    assert share == pytest.approx(0.75, abs=0.05)
    kept = np.mean([d["pyhalo_los_normalization"] == base.pyhalo_los_normalization for d in draws])
    assert kept == pytest.approx(0.3, abs=0.05)
    # removing a key leaves the draws of the other keys unchanged (three numbers per key, fixed order)
    sub = {k: v for k, v in rule.items() if k != "n_sub"}
    d2 = dl.draw_world(dl.image_seed(1, 0, 0, 0), sub, base)
    assert d2["main_halo_mass"] == draws[0]["main_halo_mass"]
    assert dl.draw_world(dl.image_seed(1, 0, 0, 0), {}, base) == {}


def test_draw_world_refuses_bad_rules():
    from lenser.sim import deeplense_like as dl

    base, seed = _settings(), dl.image_seed(1, 0, 0, 0)
    for rule in ({"psf_fwhm": {"uniform": [0.1, 0.2]}}, {"n_sub": {"uniform": [5, 1]}},
                 {"n_sub": {"uniform": [1, 5], "choice": [1]}}, {"vortex_mass": {"log_uniform": [0, 1]}},
                 {"n_sub": {"choice": [1, 2], "p": [1.0]}}):
        with pytest.raises(ValueError):
            dl.draw_world(seed, rule, base)
    with pytest.raises(ValueError):
        dl.with_world(None, psf_fwhm=0.1)        # refused before the simulator is touched


@sim_needed
def test_with_world_equals_simulator_built_from_settings():
    from lenser.sim import deeplense_like as dl

    base = _settings()
    world = {"main_halo_mass": 1.3e12, "n_sub": 9, "sub_slope": -1.9, "vortex_n": 11, "multipole_a4_sigma": 0.01}
    a = dl.with_world(dl.DeepLenseLikeSimulator(base), **world)
    b = dl.DeepLenseLikeSimulator(dataclasses.replace(base, **world))
    for label in dl.CLASSES:
        seed = dl.image_seed(4, 0, 1, 3)
        np.testing.assert_array_equal(a.simulate(label, seed)[0], b.simulate(label, seed)[0])


@sim_needed
def test_multipoles_off_by_default_and_paired_when_on():
    from lenser.sim import deeplense_like as dl

    off = dl.DeepLenseLikeSimulator(_settings())
    on = dl.DeepLenseLikeSimulator(_settings(multipole_a3_sigma=0.01, multipole_a4_sigma=0.02))
    seed = dl.image_seed(3, 0, 1, 1)
    p0, p1 = off.draw("cdm", seed), on.draw("cdm", seed)
    assert p0.n_macro == 2 and p0.lens_list[:2] == ["SIE", "SHEAR"]
    assert p1.n_macro == 4 and p1.lens_list[2:4] == ["MULTIPOLE", "MULTIPOLE"]
    assert [k["m"] for k in p1.lens_kw[2:4]] == [3, 4]
    # everything else is the same image: macro, subhaloes, source
    assert p1.lens_kw[:2] == p0.lens_kw[:2] and p1.lens_kw[4:] == p0.lens_kw[2:] and p1.src_kw == p0.src_kw
    theta = p1.params["theta_E"]
    assert abs(p1.params["multipole_a4"]) < 6 * 0.02 * theta
    smooth = p1.smooth_lens()
    assert smooth[0] == ["SIE", "SHEAR", "MULTIPOLE", "MULTIPOLE"]
    img0, _ = off.simulate("no_sub", seed)
    img1, _ = on.simulate("no_sub", seed)
    assert np.abs(img1 - img0).max() > 0


@sim_needed
def test_ray_map_with_multipoles_matches_render():
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    sim = dl.DeepLenseLikeSimulator(_settings(psf_fwhm=None, multipole_a3_sigma=0.01, multipole_a4_sigma=0.01))
    parts = sim.draw("axion", dl.image_seed(8, 0, 2, 0))
    ref = sim.render_flux(parts.lens_list, parts.lens_kw, parts.src_list, parts.src_kw)
    np.testing.assert_allclose(raymap.paint_cpu(sim, raymap.ray_map(sim, parts), parts.src_list, parts.src_kw), ref,
                               rtol=1e-12, atol=0)
