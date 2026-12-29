"""Hand-set algebra only. Never sample a stream or construct a D-471 scene here."""

import hashlib
from math import exp, log, pi, sqrt

import numpy as np
import pytest

from conftest import sim_extra
from lenser import d471_render as render


def test_keys_use_only_fixture_components_and_canonical_fields():
    spec = {"sources": {"namespace": "toy", "master": 37, "fixture_groups": 8}}
    shared = ("lens", "centroid", "magnitude")
    single = ("morphology", "injection", "shot-common", "shot-extra", "sky")
    expected = {name: hashlib.sha256(f"toy|37|fixture|7|shared|{name}".encode()).hexdigest()
                for name in shared}
    expected.update({name: hashlib.sha256(f"toy|37|fixture|7|0|{name}".encode()).hexdigest()
                     for name in single})
    assert render.stream_keys(spec, 7) == expected
    assert set(expected.values()).isdisjoint(render.stream_keys(spec, 0).values())
    for bad in (-1, 8, False, 1., "1"):
        with pytest.raises(ValueError):
            render.stream_keys(spec, bad)


def test_centred_lattice_and_unlensed_units():
    obs = dict(pixels=2, scale_arcsec=0.5, seconds=12, zp=23.)
    x, y = render._grid(obs, 2)
    np.testing.assert_array_equal(x[0], [-0.375, -0.125, 0.125, 0.375])
    np.testing.assert_array_equal(y, x.T)
    assert render._centred(x, y, obs, 2)
    assert not render._centred(y, x, obs, 2)
    assert not render._centred(x + 0.125, y, obs, 2)
    assert render._brightness(0, 0, 0.5) == pytest.approx(2/pi)
    assert render._brightness(0.3, -0.4, 0.5) == pytest.approx(2/(pi*exp(1)))
    assert render._electrons(obs, 20.5) == pytest.approx(120.)


@sim_extra
def test_blur_precedes_binning_and_crop_with_zero_padding():
    # One subpixel immediately outside the crop. Its light can enter the crop.
    obs = dict(pixels=4, crop=2, scale_arcsec=0.5, fwhm_arcsec=sqrt(8*log(2))/8)
    light = np.zeros((8, 8))
    light[2, 1] = 16  # one electron in 1/16 square arcsec
    kernel = np.exp(-2. * np.arange(-3, 4)**2)
    kernel /= kernel.sum()
    expected = np.outer([kernel[3:5].sum(), kernel[5:].sum()],
                        [kernel[4:6].sum(), kernel[6].item()])
    np.testing.assert_allclose(render._detector(light, obs, 2), expected, atol=1e-16)
    # The corner loses the part of the unit-sum kernel falling off the array.
    obs["crop"] = 4
    light[2, 1], light[0, 0] = 0, 16
    assert render._detector(light, obs, 2).sum() == pytest.approx(kernel[3:].sum()**2)


@sim_extra
def test_backward_ray_and_double_angle_shear():
    lens = dict(theta_E=1., gamma=2., q=1., phi=0., shear=0.1, psi=pi/4)
    x, y = np.array([3., -4.]), np.array([4., 3.])
    bx, by = render._macro(x, y, lens)
    # An isothermal sphere bends each ray by one arcsec along its radius.
    np.testing.assert_allclose(bx, x - x/5 - 0.1*y)
    np.testing.assert_allclose(by, y - y/5 - 0.1*x)


@sim_extra
def test_elliptical_lens_rotates_counterclockwise():
    lens = dict(theta_E=1., gamma=2., q=0.5, phi=0., shear=0., psi=0.)
    x, y = np.array([2., 0.]), np.array([0., 2.])
    bx, by = render._macro(x, y, lens)
    assert not np.isclose(bx[0], by[1])
    lens["phi"] = pi/4
    rotated = render._macro((x - y)/sqrt(2), (x + y)/sqrt(2), lens)
    np.testing.assert_allclose(rotated, [(bx - by)/sqrt(2), (bx + by)/sqrt(2)])


@sim_extra
def test_projected_shell_integral_and_parent_mass_to_signed_angles():
    from astropy.cosmology import FlatLambdaCDM

    # At x=tau=1 the analytic projected mass simplifies. Removing truncation
    # instead gives the parent NFW cylinder at its scale radius.
    assert render._cylinder(1., 1.) == pytest.approx((2 + pi - sqrt(2)*pi)/4, abs=1e-11)
    assert render._cylinder(1., 1e9) == pytest.approx(1 - log(2), abs=1e-11)
    cosmology = FlatLambdaCDM(H0=67., Om0=0.32)
    redshifts = (0.3, 1.5)
    halo = dict(x=-0.3, y=0.4, mass_msun=1e8, concentration=8., truncation_rs=1.5)
    args = render._halo(cosmology, redshifts, halo)
    errors = render._deflection_errors(cosmology, redshifts, halo, args)
    assert len(errors) == 3 and max(errors) <= 1e-4
    args["alpha_Rs"] *= -1
    assert min(render._deflection_errors(cosmology, redshifts, halo, args)) > 1.99


def test_poisson_recipient_shared_background_and_negative_counts():
    obs = dict(seconds=10, scale_arcsec=0.5, sky_mag_arcsec2=20., zp=22.5, read_e=3.)
    mu = np.array([[7., 1., 0.], [2., 4., 0.]])
    common, extra, side, sigma = render._noise_terms(mu, obs)
    np.testing.assert_array_equal(common, [2., 1., 0.])
    np.testing.assert_array_equal(extra, [5., 3., 0.])
    assert sigma**2 == pytest.approx(25 + 9)
    assert render._moments_ok(mu, obs, common, extra, side, sigma)
    assert not render._moments_ok(mu, obs, common, extra, side[::-1], sigma)
    assert not render._moments_ok(mu, obs, common, extra, side, sqrt(25 + 18))
    mixed = render._combine(np.array([1, 2, 0]), np.array([3, 4, 0]), -1., side, 2.)
    np.testing.assert_array_equal(mixed, [[2., 0., -2.], [-1., 4., -2.]])


def test_convergence_uses_fine_denominators_and_signed_changes():
    fine = np.array([[100., 0.], [110., 0.]])
    coarse = np.array([[101., 0.], [110., 0.]])
    clean, change, checks = render._convergence(coarse, fine)
    assert clean == [0.01, 0.] and change == 0.10 and all(checks.values())
    coarse[1, 0] -= 1
    _, change, checks = render._convergence(coarse, fine)
    assert change == 0.2 and not checks["change_4x"] and checks["clean_4x"]
    _, reversal, _ = render._convergence(fine[::-1], fine)
    assert reversal == 2.
    tiny = np.array([[1.], [np.nextafter(1., 2.)]])
    assert not render._convergence(tiny, tiny)[2]["resolved"]
    with pytest.raises(ArithmeticError):
        render._convergence(coarse, np.ones_like(fine))
    with pytest.raises(ArithmeticError):
        render._relative(np.array([np.nan]), np.ones(1))
