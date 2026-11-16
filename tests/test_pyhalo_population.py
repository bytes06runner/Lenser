"""U4: pyHalo CDM populations in the simulator (docs/research/P3b_physical_populations.md)."""

import dataclasses
import importlib.util

import numpy as np
import pytest

from lenser.sim import deeplense_like as dl

halo_needed = pytest.mark.skipif(
    not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy", "pyHalo", "colossus", "mcfit")),
    reason="needs the sim and halo extras")


def test_settings_validate_substructure_model():
    assert dl.SimSettings().substructure_model == "deeplensesim_point_masses"   # recipe default unchanged
    with pytest.raises(ValueError):
        dl.SimSettings(substructure_model="wdm_magic")


def test_seeded_global_numpy_restores_state():
    np.random.seed(5)
    before = np.random.get_state()[1].copy()
    with dl.seeded_global_numpy(123):
        a = np.random.random(3)
    with dl.seeded_global_numpy(123):
        b = np.random.random(3)
    assert np.array_equal(a, b)
    assert np.array_equal(np.random.get_state()[1], before)


@pytest.fixture(scope="module")
def pyhalo_sim():
    s = dataclasses.replace(dl.SimSettings(), num_pix=40, pix_scale=0.15, noise=False, substructure_model="pyhalo_cdm",
                            pyhalo_log_mlow=8.0, pyhalo_log_mhigh=10.0)
    return dl.DeepLenseLikeSimulator(s)


@halo_needed
def test_same_seed_same_realization_and_image(pyhalo_sim):
    a, pa = pyhalo_sim.simulate("cdm", dl.image_seed(1, 0, 1, 0))
    b, pb = pyhalo_sim.simulate("cdm", dl.image_seed(1, 0, 1, 0))
    c, pc = pyhalo_sim.simulate("cdm", dl.image_seed(1, 0, 1, 1))
    assert np.array_equal(a, b) and pa == pb
    assert pa["n_halos"] > 0 and pa["n_subhalos"] == pa["n_halos"]      # subhaloes only (no line of sight)
    assert pc["subhalo_total_mass"] != pa["subhalo_total_mass"]


@halo_needed
def test_drawing_a_realization_does_not_disturb_global_numpy(pyhalo_sim):
    np.random.seed(9)
    expected = np.random.random(4)
    np.random.seed(9)
    pyhalo_sim.draw("cdm", dl.image_seed(2, 0, 1, 0))
    assert np.array_equal(np.random.random(4), expected)


@halo_needed
def test_subhaloes_only_sit_at_the_lens_redshift_and_other_classes_are_unchanged(pyhalo_sim):
    parts = pyhalo_sim.draw("cdm", dl.image_seed(3, 0, 1, 0))
    assert parts.lens_redshifts is not None and set(parts.lens_redshifts) == {pyhalo_sim.s.z_lens}
    recipe = dl.DeepLenseLikeSimulator(dataclasses.replace(pyhalo_sim.s, substructure_model="deeplensesim_point_masses"))
    for label, k in (("no_sub", 0), ("axion", 2)):
        a, _ = pyhalo_sim.simulate(label, dl.image_seed(3, 0, k, 0))
        b, _ = recipe.simulate(label, dl.image_seed(3, 0, k, 0))
        assert np.array_equal(a, b)


@halo_needed
def test_more_sigma_sub_gives_more_subhaloes_on_average(pyhalo_sim):
    hi = dl.DeepLenseLikeSimulator(dataclasses.replace(pyhalo_sim.s, pyhalo_sigma_sub=0.1))
    n_lo = np.mean([pyhalo_sim.draw("cdm", dl.image_seed(4, 0, 1, i)).params["n_halos"] for i in range(4)])
    n_hi = np.mean([hi.draw("cdm", dl.image_seed(4, 0, 1, i)).params["n_halos"] for i in range(4)])
    assert n_hi > 2 * n_lo


@halo_needed
def test_line_of_sight_haloes_use_multi_plane(pyhalo_sim):
    los = dl.DeepLenseLikeSimulator(dataclasses.replace(pyhalo_sim.s, pyhalo_los_normalization=1.0, pyhalo_log_mlow=9.0))
    parts = los.draw("cdm", dl.image_seed(5, 0, 1, 0))
    assert len(set(parts.lens_redshifts)) > 1
    img, p = los.simulate("cdm", dl.image_seed(5, 0, 1, 0))
    # D-055: line-of-sight haloes are a separate realization, counted in n_los_halos; n_halos stays the subhaloes
    assert np.isfinite(img).all() and p["n_los_halos"] > 0 and p["n_halos"] == p["n_subhalos"]


@halo_needed
def test_information_limit_works_with_pyhalo_populations(pyhalo_sim):
    from lenser import information as I

    info = I.image_information(pyhalo_sim, "cdm", dl.image_seed(6, 0, 1, 0))
    assert 0.0 <= info["snr_marginalised"] <= info["snr_oracle"]


@halo_needed
def test_host_mass_is_the_sis_m200_of_this_lens(pyhalo_sim):
    """D-046 (re-check N1): pyHalo's host is the SIS M200 implied by the image's Einstein radius."""
    p = pyhalo_sim.draw("cdm", dl.image_seed(7, 0, 1, 0)).params
    s = pyhalo_sim.s
    expected = dl.sis_host_log_m200(p["theta_E"], s.z_lens, s.z_source, s.H0, s.Om0, s.Ob0)["log_m200"]
    assert p["pyhalo_log_m_host"] == pytest.approx(expected)
    spread = dl.DeepLenseLikeSimulator(dataclasses.replace(s, main_halo_log10_mass_sigma=0.2))
    q = spread.draw("cdm", dl.image_seed(7, 0, 1, 0)).params
    assert (q["pyhalo_log_m_host"] > p["pyhalo_log_m_host"]) == (q["theta_E"] > p["theta_E"])   # follows the lens
    fixed = dl.DeepLenseLikeSimulator(dataclasses.replace(s, pyhalo_log_m_host=13.3))
    assert fixed.draw("cdm", dl.image_seed(7, 0, 1, 0)).params["pyhalo_log_m_host"] == 13.3


def test_sis_m200_is_self_consistent():
    """Independent check: the mean density inside r200 is 200 rho_crit, and sigma reproduces theta_E."""
    import math

    if importlib.util.find_spec("astropy") is None:
        pytest.skip("needs astropy")
    from astropy import constants as const
    from astropy import units as u
    from astropy.cosmology import FlatLambdaCDM

    out = dl.sis_host_log_m200(1.3, 0.5, 1.0, 70.0, 0.3, 0.05)
    cosmo = FlatLambdaCDM(H0=70.0, Om0=0.3, Ob0=0.05)
    m = 10 ** out["log_m200"] * u.M_sun
    r = out["r200_kpc"] * u.kpc
    mean_density = (m / (4.0 / 3.0 * math.pi * r ** 3)).to(u.kg / u.m ** 3)
    assert (mean_density / cosmo.critical_density(0.5).to(u.kg / u.m ** 3)).value == pytest.approx(200.0, rel=1e-6)
    sigma = out["sigma_v_km_s"] * u.km / u.s
    theta = (4 * math.pi * (sigma / const.c) ** 2 * dl.angular_diameter_distance_between(cosmo, 0.5, 1.0)
             / cosmo.angular_diameter_distance(1.0)).decompose().value
    assert (theta * u.rad).to(u.arcsec).value == pytest.approx(1.3, rel=1e-6)
    assert dl.sis_host_log_m200(2.0, 0.5, 1.0, 70.0, 0.3, 0.05)["log_m200"] > out["log_m200"]
