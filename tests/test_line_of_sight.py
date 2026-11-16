"""WP2 of docs/P4_build_plan.md (decision D-055): line-of-sight haloes for every class, from their own random stream.

What must hold: with normalisation 0 nothing changes; switching line of sight on adds haloes at other redshifts to
EVERY class and changes nothing else (subhaloes, vortex, macro lens, source, exposure stay identical: paired rungs);
the no-substructure partner of an image carries the same line of sight; the information limit treats the line of
sight as part of the smooth reference."""

import dataclasses
import importlib.util

import numpy as np
import pytest

from lenser.sim import deeplense_like as dl

halo_needed = pytest.mark.skipif(
    not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy", "pyHalo", "colossus", "mcfit")),
    reason="needs the sim and halo extras")

# small, fast settings: coarse grid, heavy haloes only (fewer haloes to draw and render)
BASE = dict(num_pix=40, pix_scale=0.15, noise=False, substructure_model="pyhalo_cdm", pyhalo_log_mlow=8.5,
            pyhalo_log_mhigh=10.0)


@pytest.fixture(scope="module")
def sims():
    off = dl.DeepLenseLikeSimulator(dataclasses.replace(dl.SimSettings(), **BASE))
    on = dl.DeepLenseLikeSimulator(dataclasses.replace(dl.SimSettings(), **BASE, pyhalo_los_normalization=1.0))
    return off, on


def test_negative_normalisation_is_refused():
    with pytest.raises(ValueError):
        dl.SimSettings(pyhalo_los_normalization=-0.5)


def test_new_stream_does_not_move_the_old_ones():
    seed = dl.image_seed(4, 0, 1, 7)
    for c in ("source", "exposure", "macro", "substructure", "knots", "noise"):
        a = dl.component_rng(seed, c).random(3)
        b = dl.component_rng(seed, c).random(3)
        assert np.array_equal(a, b)
    los = dl.component_rng(seed, "line_of_sight").random(3)
    assert not any(np.array_equal(los, dl.component_rng(seed, c).random(3)) for c in dl.COMPONENTS if c != "line_of_sight")


@halo_needed
def test_normalisation_zero_draws_no_line_of_sight(sims):
    off, _ = sims
    for label in dl.CLASSES:
        p = off.draw(label, dl.image_seed(3, 0, dl.CLASSES.index(label), 0))
        assert p.n_line_of_sight == 0
        lens, kw, zs = p.smooth_lens()
        assert lens == p.lens_list[:2] and kw == p.lens_kw[:2] and zs is None


@halo_needed
@pytest.mark.parametrize("label", dl.CLASSES)
def test_line_of_sight_is_added_to_every_class_and_changes_nothing_else(sims, label):
    off, on = sims
    seed = dl.image_seed(3, 0, dl.CLASSES.index(label), 1)
    a, b = off.draw(label, seed), on.draw(label, seed)
    n = b.n_line_of_sight
    assert n > 0 and b.params["n_los_halos"] > 0
    # everything before the line-of-sight tail is identical: macro lens, subhaloes or vortex, their redshifts
    assert b.lens_list[:-n] == a.lens_list and b.lens_kw[:-n] == a.lens_kw
    assert b.src_list == a.src_list and b.src_kw == a.src_kw and b.exp_time == a.exp_time
    if a.lens_redshifts is not None:
        assert b.lens_redshifts[:-n] == a.lens_redshifts
    # line-of-sight haloes sit on several planes between observer and source
    los_z = b.lens_redshifts[-n:]
    assert len(set(los_z)) > 1 and all(0 < z < on.s.z_source for z in los_z)
    for k in ("n_halos", "n_subhalos", "subhalo_total_mass"):
        assert b.params.get(k) == a.params.get(k)


@halo_needed
def test_partner_images_of_one_lens_share_the_line_of_sight(sims):
    """The oracle compares an image with its no-substructure partner (same seed): both must carry the same
    interlopers, otherwise the interlopers would count as substructure signal."""
    _, on = sims
    seed = dl.image_seed(3, 0, 1, 2)
    cdm, nosub = on.draw("cdm", seed), on.draw("no_sub", seed)
    n = cdm.n_line_of_sight
    assert n == nosub.n_line_of_sight
    assert cdm.lens_kw[-n:] == nosub.lens_kw[-n:] and cdm.lens_redshifts[-n:] == nosub.lens_redshifts[-n:]
    assert cdm.smooth_lens()[1] == nosub.smooth_lens()[1]


@halo_needed
def test_line_of_sight_changes_the_image_and_the_information_reference(sims):
    from lenser import information as I
    from lenser.oracle import noise_variance

    off, on = sims
    seed = dl.image_seed(3, 0, 1, 3)
    img_off, _ = off.simulate("no_sub", seed)
    img_on, _ = on.simulate("no_sub", seed)
    assert np.all(np.isfinite(img_on)) and not np.array_equal(img_on, img_off)
    # the information limit's reference (smooth) image carries the line of sight: for the no-substructure partner
    # the reference IS the image, so the substructure signal of a cdm image is cdm minus that partner
    parts = on.draw("cdm", seed)
    sl, sk, sz = parts.smooth_lens()
    smooth = on.render(sl, sk, parts.src_list, parts.src_kw, parts.exp_time, sz)
    assert np.allclose(smooth, img_on, rtol=1e-5, atol=1e-6 * float(np.abs(img_on).max()))
    out = I.image_information(on, "cdm", seed)
    var = noise_variance(smooth, parts.exp_time, on.s.background_rms, on.s.double_poisson)
    full, _ = on.simulate("cdm", seed)
    direct = float(np.sqrt(np.sum((full.astype(float) - smooth) ** 2 / var)))
    assert out["snr_oracle"] == pytest.approx(direct, rel=1e-4)
    assert out["snr_marginalised"] <= out["snr_oracle"] + 1e-9


@halo_needed
def test_nuisance_lens_parameters_must_belong_to_the_macro_lens(sims):
    from lenser import information as I

    _, on = sims
    parts = on.draw("cdm", dl.image_seed(3, 0, 1, 4))
    with pytest.raises(ValueError):
        I.smooth_jacobian(on, parts, (("lens", 2, "theta_E", 1e-3, "rel"),))


# ---------------------------------------------------------------- the line of sight as unknown clutter (D-055)

@halo_needed
def test_line_of_sight_samples_are_new_draws_for_the_same_lens(sims):
    _, on = sims
    seed = dl.image_seed(3, 0, 1, 5)
    parts = on.draw("cdm", seed)
    own = parts.lens_kw[-parts.n_line_of_sight:]
    n1, k1, z1 = on.line_of_sight_sample(seed, 1, parts.params["theta_E"])
    n1b, k1b, _ = on.line_of_sight_sample(seed, 1, parts.params["theta_E"])
    _, k2, _ = on.line_of_sight_sample(seed, 2, parts.params["theta_E"])
    assert k1 == k1b                                                       # reproducible
    assert k1 != own and k1 != k2                                          # but a different line of sight
    with pytest.raises(ValueError):
        on.line_of_sight_sample(seed, 0, parts.params["theta_E"])


@halo_needed
def test_unknown_line_of_sight_lowers_the_prior_aware_limit(sims):
    from lenser import information as I

    off, on = sims
    seed = dl.image_seed(3, 0, 2, 6)
    parts = on.draw("axion", seed)
    D = I.line_of_sight_columns(on, parts, seed, 4)
    assert D.shape == (on.s.num_pix ** 2, 4) and np.allclose(D.mean(axis=1), 0.0, atol=1e-9 * np.abs(D).max())
    pv = I.nuisance_prior_from_settings(on)
    known = I.image_information(on, "axion", seed, prior_variance=pv)
    unknown = I.image_information(on, "axion", seed, prior_variance=pv, los_samples=4)
    assert unknown["los_samples"] == 4 and unknown["snr_prior"] <= known["snr_prior"] + 1e-9
    assert unknown["snr_oracle"] == known["snr_oracle"]                    # the oracle still knows everything
    with pytest.raises(ValueError):
        I.line_of_sight_columns(on, parts, seed, 1)
    with pytest.raises(ValueError):
        I.line_of_sight_columns(off, off.draw("axion", seed), seed, 4)    # no line of sight to sample
    # without a line of sight the option is a no-op
    a = I.image_information(off, "axion", seed, prior_variance=I.nuisance_prior_from_settings(off), los_samples=4)
    b = I.image_information(off, "axion", seed, prior_variance=I.nuisance_prior_from_settings(off))
    assert a["snr_prior"] == b["snr_prior"] and "los_samples" not in a


# ---------------------------------------------------------------- instrument rungs keep the lenses paired

@halo_needed
def test_instrument_rung_renders_the_same_lens_on_the_instrument_grid(sims):
    from lenser.sim.resample import fov_num_pix

    _, on = sims
    s, rec = dl.instrument_rung_settings("euclid_vis", on.s)
    assert s.pix_scale == rec["derived"]["pixel_scale"] and s.num_pix == fov_num_pix(on.s.num_pix, on.s.pix_scale,
                                                                                       s.pix_scale)
    assert s.pyhalo_cone_arcsec == dl.pyhalo_cone_arcsec(on.s)
    assert rec["resample_to"] == {"num_pix": on.s.num_pix, "pix_scale": on.s.pix_scale}
    inst = dl.DeepLenseLikeSimulator(dataclasses.replace(s, noise=False))
    seed = dl.image_seed(3, 0, 1, 8)
    a, b = on.draw("cdm", seed), inst.draw("cdm", seed)
    assert a.lens_list == b.lens_list and a.lens_kw == b.lens_kw and a.lens_redshifts == b.lens_redshifts
    assert a.src_kw[0]["center_x"] == b.src_kw[0]["center_x"]
    img, _ = inst.simulate("cdm", seed)
    assert img.shape == (s.num_pix, s.num_pix) and np.all(np.isfinite(img))


def test_special_variant_keys_are_validated():
    from conftest import load_module

    script = load_module("scripts/p3_information.py", "p3_information_wp2")
    good = {"n_per_class": 2, "classes": ["cdm"], "prior_aware": True, "variants": {"a": {"los_samples": 8}}}
    script.validate_config(good)
    for bad in ({**good, "variants": {"a": {"los_samples": 1}}}, {**good, "prior_aware": False}):
        with pytest.raises(SystemExit):
            script.validate_config(bad)
    cfg = {"preset": "deeplensesim_model_I", "overrides": {}, "los_samples": 0}
    settings, vcfg, rec, recorded = script.variant_settings(cfg, {"psf_fwhm": 0.2, "los_samples": 16})
    assert settings.psf_fwhm == 0.2 and vcfg["los_samples"] == 16 and rec is None
    assert recorded == {"psf_fwhm": 0.2, "los_samples": 16}
