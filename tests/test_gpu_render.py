"""Ray maps (lenser.sim.raymap) and the batched painter (lenser.gpu_render) reproduce the CPU simulator (D-159)."""

import dataclasses
import importlib.util

import numpy as np
import pytest

sim_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy", "torch")),
                                reason="needs the sim and ml extras")
halo_needed = pytest.mark.skipif(importlib.util.find_spec("pyHalo") is None, reason="needs the halo extra")


def _sim(**kw):
    from lenser.sim import deeplense_like as dl

    base = dataclasses.replace(dl.SimSettings(), num_pix=40, pix_scale=0.1, n_sub=4, vortex_n=7, noise=False)
    return dl.DeepLenseLikeSimulator(dataclasses.replace(base, **kw))


def _paint_torch(sim, beta, parts, stamps=None):
    import torch

    from lenser import gpu_render as G

    bx = torch.tensor(beta[0])[None]
    by = torch.tensor(beta[1])[None]
    if parts.src_list[0] == "INTERPOL":
        kw = parts.src_kw[0]
        st = torch.tensor(kw["image"])[None]
        shape = torch.tensor([kw["image"].shape])
        sb = G.interpol_sb(bx, by, st, shape, [0], kw["scale"], kw["center_x"], kw["center_y"], kw["phi_G"], kw["amp"])
    else:
        sb = sum(G.sersic_sb(bx, by, k["amp"], k["R_sersic"], k["n_sersic"], k["e1"], k["e2"], k["center_x"],
                             k["center_y"]) for k in parts.src_kw)
    flux = sb * sim.s.pix_scale ** 2
    if sim.s.psf_fwhm:
        flux = G.convolve(flux, G.gaussian_kernels([sim.s.psf_fwhm], sim.s.pix_scale, sim.s.psf_truncation,
                                                   dtype=flux.dtype))
    return flux[0].numpy()


@sim_needed
@pytest.mark.parametrize("label", ["no_sub", "cdm", "axion"])
@pytest.mark.parametrize("psf", [None, 0.087, 0.35])
def test_sersic_with_knots_matches_simulator(label, psf):
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    sim = _sim(psf_fwhm=psf, source_knots=3)
    parts = sim.draw(label, dl.image_seed(5, 0, 1, 2))
    ref = sim.render_flux(parts.lens_list, parts.lens_kw, parts.src_list, parts.src_kw, parts.lens_redshifts)
    beta = raymap.ray_map(sim, parts)
    if psf is None:
        np.testing.assert_allclose(raymap.paint_cpu(sim, beta, parts.src_list, parts.src_kw), ref, rtol=1e-12, atol=0)
    got = _paint_torch(sim, beta, parts)
    assert np.abs(got - ref).max() <= 1e-6 * np.abs(ref).max()


@sim_needed
@pytest.mark.parametrize("model", ["cosmos", "cosmos_twin"])
def test_real_galaxy_matches_simulator(tmp_path, model):
    from test_sources import _fake_sample

    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    _fake_sample(tmp_path)
    sim = _sim(source_model=model, psf_fwhm=0.2, cosmos_root=str(tmp_path),
               cosmos_buckets=tuple(float(b) for b in range(10)), cosmos_hlr_min=0.0, cosmos_hlr_max=10.0)
    for i in range(3):
        parts = sim.draw("cdm", dl.image_seed(2, 0, 1, i))
        ref = sim.render_flux(parts.lens_list, parts.lens_kw, parts.src_list, parts.src_kw)
        got = _paint_torch(sim, raymap.ray_map(sim, parts), parts)
        assert np.abs(got - ref).max() <= 1e-6 * np.abs(ref).max()


@sim_needed
def test_padded_stamps_in_one_batch_match_individual():
    """Stamps of different sizes and parities padded into one tensor give the same pixels as alone."""
    import torch

    from lenser import gpu_render as G

    rng = np.random.default_rng(0)
    stamps = [rng.random((9, 9)), rng.random((12, 7)), rng.random((5, 6))]
    P = 14
    padded = torch.zeros(3, P, P, dtype=torch.float64)
    for i, s in enumerate(stamps):
        padded[i, :s.shape[0], :s.shape[1]] = torch.tensor(s)
    shape = torch.tensor([s.shape for s in stamps])
    bx = torch.tensor(rng.uniform(-0.5, 0.5, (3, 10, 10)))
    by = torch.tensor(rng.uniform(-0.5, 0.5, (3, 10, 10)))
    args = ([0.05, 0.07, 0.1], [0.01, -0.02, 0.0], [0.0, 0.03, -0.01], [0.3, 1.2, 2.5], [1.0, 2.0, 0.5])
    together = G.interpol_sb(bx, by, padded, shape, [0, 1, 2], *args)
    from lenstronomy.LightModel.Profiles.interpolation import Interpol

    for i, s in enumerate(stamps):
        ref = Interpol().function(bx[i].numpy().ravel(), by[i].numpy().ravel(), image=s, amp=args[4][i],
                                  center_x=args[1][i], center_y=args[2][i], phi_G=args[3][i], scale=args[0][i])
        np.testing.assert_allclose(together[i].numpy().ravel(), ref, rtol=1e-10, atol=1e-12)


@sim_needed
@pytest.mark.parametrize("pixel", [0.05, 0.1])
def test_blur_matches_simulator_gaussian_filter(pixel):
    """Kernels and edge handling equal scipy.ndimage.gaussian_filter(mode="nearest"), which the simulator uses."""
    import torch
    from scipy import ndimage

    from lenser import gpu_render as G

    fwhms = [0.02, 0.06, 0.087, 0.2, 0.45, 0.8]
    rng = np.random.default_rng(1)
    img = rng.random((len(fwhms), 30, 30))
    got = G.convolve(torch.tensor(img), G.gaussian_kernels(fwhms, pixel, 3.0, dtype=torch.float64)).numpy()
    for i, f in enumerate(fwhms):
        sig = f / (2 * np.sqrt(2 * np.log(2))) / pixel
        ref = ndimage.gaussian_filter(img[i], sig, mode="nearest", truncate=3.0)
        np.testing.assert_allclose(got[i], ref, rtol=1e-10, atol=1e-12)


@sim_needed
def test_noise_moments_match_recipe():
    import torch

    from lenser import gpu_render as G

    g = torch.Generator().manual_seed(0)
    flux = torch.full((4, 64, 64), 0.5, dtype=torch.float64)
    t, bkg = [1000.0, 2000.0, 1000.0, 3000.0], [0.01, 0.01, 0.1, 0.05]
    c = G.add_noise(flux, t, bkg, double_poisson=False, generator=g)
    for i in range(4):
        x = c[i] / t[i]
        assert float(x.mean()) == pytest.approx(0.5, abs=5 * np.sqrt((0.5 / t[i] + bkg[i] ** 2) / 4096))
        assert float(x.var()) == pytest.approx(0.5 / t[i] + bkg[i] ** 2, rel=0.1)
    c2 = G.add_noise(flux, t, bkg, double_poisson=True, generator=g)
    assert torch.all(c2 >= 0) and torch.all(c2 == c2.round())


@sim_needed
@halo_needed
def test_pyhalo_with_line_of_sight_matches_simulator_and_smooth_partner():
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    sim = _sim(num_pix=32, substructure_model="pyhalo_cdm", pyhalo_los_normalization=1.0, psf_fwhm=0.1)
    parts = sim.draw("cdm", dl.image_seed(9, 0, 1, 0))
    assert parts.n_line_of_sight > 0
    ref = sim.render_flux(parts.lens_list, parts.lens_kw, parts.src_list, parts.src_kw, parts.lens_redshifts)
    got = _paint_torch(sim, raymap.ray_map(sim, parts), parts)
    assert np.abs(got - ref).max() <= 1e-6 * np.abs(ref).max()
    smooth = raymap.ray_map(sim, parts, smooth=True)
    lens_list, lens_kw, z = parts.smooth_lens()
    ref_s = sim.render_flux(lens_list, lens_kw, parts.src_list, parts.src_kw, z)
    got_s = _paint_torch(sim, smooth, parts)
    assert np.abs(got_s - ref_s).max() <= 1e-6 * np.abs(ref_s).max()
    assert np.abs(ref_s - ref).max() > 0       # the substructure changes the image


@sim_needed
def test_packed_pool_paints_like_the_simulator(tmp_path):
    """A galaxy taken from the packed pool, painted on the GPU with the simulator's amplitude rule, equals the
    simulator's own real-source image."""
    import torch
    from test_sources import _fake_sample

    from lenser import gpu_render as G
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap
    from lenser.sim.sources import pack_stamps

    _fake_sample(tmp_path)
    sim = _sim(source_model="cosmos", psf_fwhm=None, cosmos_root=str(tmp_path),
               cosmos_buckets=tuple(float(b) for b in range(10)), cosmos_hlr_min=0.0, cosmos_hlr_max=10.0)
    pack = pack_stamps(sim._cosmos_pool())
    parts = sim.draw("no_sub", dl.image_seed(6, 0, 0, 1))
    j = int(np.flatnonzero(pack["ident"] == parts.params["source_galaxy"])[0])
    kw = parts.src_kw[0]
    amp = sim._recipe_source_flux() / pack["flux_per_amp"][j]
    assert amp == pytest.approx(kw["amp"], rel=1e-6)
    beta = raymap.ray_map(sim, parts)
    sb = G.interpol_sb(torch.tensor(beta[0])[None], torch.tensor(beta[1])[None], torch.tensor(pack["stamps"]),
                       torch.tensor(pack["shape"]), [j], pack["scale"][j], kw["center_x"], kw["center_y"],
                       kw["phi_G"], amp)
    ref = sim.render_flux(parts.lens_list, parts.lens_kw, parts.src_list, parts.src_kw)
    got = sb[0].numpy() * sim.s.pix_scale ** 2
    assert np.abs(got - ref).max() <= 1e-6 * np.abs(ref).max()


@sim_needed
@pytest.mark.parametrize("inst", [0.05, 0.08, 0.101, 0.13])
def test_area_binning_keeps_flux_and_bilinear_matches_resample(inst):
    import torch

    from lenser import gpu_render as G
    from lenser.sim.resample import resample_to_grid

    rng = np.random.default_rng(3)
    img = rng.random((2, 150, 150))
    n = G.instrument_num_pix(150, 0.05, inst)
    A = torch.tensor(G.area_matrix(150, 0.05, n, inst))
    binned = G.separable(torch.tensor(img), A).numpy()
    half = n * inst / 2
    inside = np.abs(G._centres(150, 0.05)) + 0.025 <= half + 1e-12
    if inst == 0.05:
        np.testing.assert_allclose(binned, img, atol=1e-12)
    for k in range(2):
        # every base pixel fully inside the instrument field contributes its whole flux
        assert binned[k].sum() >= img[k][np.ix_(inside, inside)].sum() - 1e-9
        assert binned[k].sum() <= img[k].sum() + 1e-9
    R = torch.tensor(G.bilinear_matrix(n, inst, 150, 0.05))
    back = G.separable(torch.tensor(binned), R).numpy() * (0.05 / inst) ** 2
    for k in range(2):
        np.testing.assert_allclose(back[k], resample_to_grid(binned[k], inst, 150, 0.05), rtol=1e-10, atol=1e-12)


@sim_needed
def test_fft_convolution_equals_direct():
    import torch

    from lenser import gpu_render as G

    g = torch.Generator().manual_seed(0)
    img = torch.rand((3, 37, 41), generator=g, dtype=torch.float64)
    for K in (3, 17, 31, 61):
        ker = torch.rand((3, K, K), generator=g, dtype=torch.float64)
        ker = ker / ker.sum((1, 2), keepdim=True)
        a = G.convolve(img, ker, method="direct")
        b = G.convolve(img, ker, method="fft")
        torch.testing.assert_close(a, b, rtol=1e-10, atol=1e-12)
