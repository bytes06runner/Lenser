"""Stage-3 training stream (lenser.s3_stream, D-159, D-160)."""

import dataclasses
import importlib.util

import numpy as np
import pytest

sim_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy", "torch")),
                                reason="needs the sim and ml extras")

PRIOR = {"source_shares": {"real": 0.0, "clumpy": 0.5, "sersic": 0.5}, "flux_factor_log_uniform": [0.5, 4.0],
         "sersic_r_log_uniform": [0.15, 0.5], "sersic_n_uniform": [0.7, 3.0], "sersic_e_max": 0.4,
         "clumps_count": [1, 5], "clumps_flux_share": [0.1, 0.4], "clumps_r_log_uniform": [0.03, 0.08],
         "clumps_spread": [0.3, 1.2], "psf_shares": {"gaussian": 0.5, "moffat": 0.5},
         "psf_fwhm_log_uniform": [0.08, 0.4], "moffat_beta_uniform": [2.0, 5.0],
         "pixel_scale": {"keep_probability": 0.5, "uniform": [0.08, 0.15]},
         "background_rms_log_uniform": [0.005, 0.05], "log10_exp_time_uniform": [3.0, 3.5],
         "double_poisson_probability": 0.5}


def _sim(**kw):
    from lenser.sim import deeplense_like as dl

    base = dataclasses.replace(dl.SimSettings(), num_pix=40, pix_scale=0.1, n_sub=4, vortex_n=7, **kw)
    return dl.DeepLenseLikeSimulator(base)


def test_draw_paint_is_reproducible_and_clean_images_are_the_recipe():
    from lenser import s3_stream as S
    from lenser.sim import deeplense_like as dl

    rec = S.Recipe.from_settings(dl.SimSettings())
    clean = np.arange(400) % 3 == 0
    a = S.draw_paint(np.random.default_rng(5), clean, PRIOR, rec, 0)
    b = S.draw_paint(np.random.default_rng(5), clean, PRIOR, rec, 0)
    for k in a:
        np.testing.assert_array_equal(a[k], b[k])
    c = clean
    assert (a["family"][c] == 2).all() and np.allclose(a["flux"][c], rec.flux) and (a["psf_family"][c] == 0).all()
    assert np.allclose(a["psf_fwhm"][c], rec.psf_fwhm) and np.allclose(a["pixel_scale"][c], rec.pix_scale)
    assert a["double_poisson"][c].all() and (a["d4"][c] == 0).all() and (a["shift"][c] == 0).all()
    t = np.log10(a["exp_time"][c])
    assert t.min() >= 3.0 and t.max() <= 3.5
    o = ~c
    assert set(np.unique(a["family"][o])) == {1, 2} and (a["family"][o] == 0).sum() == 0
    assert (a["clump_w"][a["family"] != 1] == 0).all()
    ps = a["pixel_scale"][o]
    assert np.mean(ps == rec.pix_scale) == pytest.approx(0.5, abs=0.1)
    assert np.allclose(np.round(ps / S.PIXEL_QUANTUM) * S.PIXEL_QUANTUM, ps)
    assert S.condition_vector(a, rec).shape == (400, 6)
    # the stream for non-clean images does not depend on which images are clean
    a2 = S.draw_paint(np.random.default_rng(5), np.zeros(400, bool), PRIOR, rec, 0)
    np.testing.assert_array_equal(a2["R"][o], a["R"][o])


def test_sersic_total_flux_matches_lenstronomy():
    pytest.importorskip("lenstronomy")
    from lenstronomy.LightModel.light_model import LightModel

    from lenser import s3_stream as S

    for amp, R, n in ((20.0, 0.25, 1.0), (3.0, 0.1, 4.0), (1.0, 0.5, 0.7)):
        ref = LightModel(["SERSIC_ELLIPSE"]).total_flux([{"amp": amp, "R_sersic": R, "n_sersic": n, "e1": 0.1,
                                                          "e2": -0.2, "center_x": 0, "center_y": 0}])[0]
        assert float(S.sersic_total_flux(amp, R, n)) == pytest.approx(ref, rel=1e-10)


@sim_needed
def test_clean_images_equal_the_simulator_recipe():
    import torch

    from lenser import s3_stream as S
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    sim = _sim(psf_fwhm=0.087)
    rec = S.Recipe.from_settings(sim.s)
    clean = np.ones(3, bool)
    d = S.draw_paint(np.random.default_rng(0), clean, PRIOR, rec, 0)
    betas, refs = [], []
    for i, label in enumerate(dl.CLASSES):
        parts = sim.draw(label, dl.image_seed(2, 0, i, 0))
        # use this image's own source offset and exposure in the stream draws
        d["offset"][i] = (parts.src_kw[0]["center_x"], parts.src_kw[0]["center_y"])
        d["exp_time"][i] = parts.exp_time
        betas.append(raymap.ray_map(sim, parts))
        refs.append(parts.exp_time * sim.render_flux(parts.lens_list, parts.lens_kw, parts.src_list, parts.src_kw))
    got = S.paint(torch.tensor(np.stack(betas)), d, None, rec, 40, noise=False).numpy()
    for g, r in zip(got, refs):
        assert np.abs(g - r).max() <= 1e-6 * np.abs(r).max()


@sim_needed
@pytest.mark.parametrize("pix", [0.1, 0.13])
@pytest.mark.parametrize("label", ["no_sub", "cdm", "axion"])
@pytest.mark.parametrize("window", [0.0, None])
def test_supersampled_paint_matches_lenstronomy_supersampling(pix, label, window):
    """Painting at 4x sub-pixels (exact main lens and point masses, interpolated rest) reproduces lenstronomy's own
    supersampling-4 render on the instrument grid (then resampled to the base grid by the ladder's rule)."""
    import torch

    from lenser import s3_stream as S
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap
    from lenser.sim.resample import fov_num_pix, resample_to_grid

    base = _sim(psf_fwhm=0.087)
    rec = S.Recipe.from_settings(base.s)
    seed = dl.image_seed(4, 0, dl.CLASSES.index(label), 1)
    parts = base.draw(label, seed)
    d = S.draw_paint(np.random.default_rng(1), np.zeros(1, bool), PRIOR, rec, 0)
    d.update(family=np.array([2]), flux=np.array([rec.flux]), R=np.array([0.2]), n=np.array([1.5]),
             e1=np.array([0.1]), e2=np.array([-0.05]), clump_share=np.zeros(1), clump_w=np.zeros((1, 5)),
             offset=np.array([[0.05, -0.08]]), psf_family=np.array([0]), psf_fwhm=np.array([0.2]),
             pixel_scale=np.array([pix]), exp_time=np.array([1000.0]), shift=np.zeros((1, 2)), d4=np.zeros(1, int))
    from lenser.sim.bank import analytic_from_parts

    a = analytic_from_parts(parts)
    an = {"macro": torch.tensor(a["macro"])[None], "pm": torch.tensor(a["pm"])[None],
          "pm_window": S.PM_WINDOW if window is None else window}
    got = S.paint(torch.tensor(raymap.ray_map(base, parts))[None], d, None, rec, 40, noise=False, analytic=an)[0].numpy()
    n = fov_num_pix(40, 0.1, pix)
    inst = dl.DeepLenseLikeSimulator(dataclasses.replace(base.s, num_pix=n, pix_scale=pix, psf_fwhm=0.2,
                                                         supersampling=4))
    src = [{"amp": float(rec.flux / S.sersic_total_flux(1.0, 0.2, 1.5)), "R_sersic": 0.2, "n_sersic": 1.5,
            "e1": 0.1, "e2": -0.05, "center_x": 0.05, "center_y": -0.08}]
    ref_inst = 1000.0 * inst.render_flux(parts.lens_list, parts.lens_kw, ["SERSIC_ELLIPSE"], src)
    ref = resample_to_grid(ref_inst, pix, 40, 0.1)
    err = np.abs(got - ref)
    # the main lens is exact (D-161). With window 0 the point masses are exact everywhere, the interpolated rest is
    # zero, and the painter equals lenstronomy's own supersampling-4 render up to rounding. With the default window
    # they are exact near each point mass and interpolated farther out (a coarse 0.1" base grid here)
    bound = 1e-6 if window == 0.0 else 2e-3
    assert err.max() <= bound * np.abs(ref).max(), err.max() / np.abs(ref).max()


@sim_needed
def test_d4_is_the_dihedral_group():
    import torch

    from lenser import s3_stream as S

    img = torch.arange(16.0).reshape(1, 4, 4)
    views = [S.d4(img, np.array([k]))[0] for k in range(8)]
    assert len({tuple(v.flatten().tolist()) for v in views}) == 8
    assert torch.equal(views[0], img[0])
    assert torch.equal(S.d4(S.d4(img, np.array([1])), np.array([3]))[0], img[0])


def test_noise_leaves_the_generator_in_the_same_state_whatever_the_rates():
    """Triplets restore the generator before each class; the classes' expected counts differ, so later noise draws
    match across classes only if a noise draw advances the generator by a fixed amount (Poisson sampling may use a
    rate-dependent number of random numbers)."""
    import torch

    from lenser import s3_stream as S

    rng = np.random.default_rng(0)
    d = {"exp_time": np.full(6, 2000.0), "background_rms": np.full(6, 0.02),
         "double_poisson": np.array([True, True, False, True, False, False])}
    ii = np.arange(6)
    states = []
    for scale in (0.01, 3.0):                       # very different rates
        f = torch.tensor(rng.uniform(0, scale, (6, 12, 12)))
        g = torch.Generator().manual_seed(5)
        S._noise(f, d, ii, g)
        states.append(g.get_state())
    assert torch.equal(states[0], states[1])
