import numpy as np
import pytest
import yaml

for package in ('torch', 'scipy', 'sklearn', 'astropy', 'lenstronomy'):
    pytest.importorskip(package)

from scripts import s3_hst_gate as G
from lenser.hashing import LeakageError


def plan():
    return yaml.safe_load(G.CONFIG.read_text())


def test_angular_jacobian():
    fit = G.AngularFit(.08, .08, 20., 9, 5)
    p = np.array([9., 7., -.1, 6., .05, .1, 1., .01, -.02, .05, .01, .003, .001, -.01, .005])
    for v in (p[:11], p):
        _, deriv = fit.forward(v)
        for i, e in enumerate(np.eye(len(v))*1.e-6):
            approx = (fit.forward(v+e)[0]-fit.forward(v-e)[0])/2.e-6
            np.testing.assert_allclose(approx, deriv[:, i], rtol=1.e-5, atol=2.e-5)
    with pytest.raises(ValueError):
        fit(np.full((32, 32), np.nan))


def test_groups_physics_and_identity():
    cfg = plan()
    sim, cosmo, _ = G.H.setup(cfg)
    groups = []
    for side in (0, 1):
        images, row = G.H.draw_group(sim, cosmo, cfg, side, 0)
        assert images.shape == (2, 4, sim.s.num_pix, sim.s.num_pix)
        assert row['min_kappa_on_ring'] > 0 and row['family'] == cfg['families'][side]
        assert row['id'] == [side, 0, 0]
        halo = row['injection']
        assert halo['distance_to_peak_arcsec'][0] == pytest.approx(halo['peak_offset_arcsec'])
        par = halo['angular']
        _, _, c, _, m = cosmo.nfw_angle2physical(par['Rs'], par['alpha_Rs'])
        assert m == pytest.approx(halo['parent_M200c_msun'], rel=1.e-3)
        assert c == pytest.approx(halo['concentration'], rel=1.e-3)
        groups.append([row])
        again, _ = G.H.draw_group(sim, cosmo, cfg, side, 0)
        np.testing.assert_array_equal(images, again)
        fit = G.AngularFit(sim.s.pix_scale, sim.s.psf_fwhm, row['exp_time']*sim.s.background_rms, **cfg['fit'])
        values, record = fit(images[0, 0])
        assert record['rigid_cost'] >= record['flexible_cost']
        assert np.isfinite(values).all()
    G.validate(groups)
    with pytest.raises(LeakageError):
        G.validate([groups[0], groups[0]])


def test_shared_noise_zero_angular():
    cfg = plan()
    cfg['changes'].update(multipole_a3_sigma=1.e-100, multipole_a4_sigma=1.e-100)
    sim, cosmo, _ = G.H.setup(cfg)
    images, _ = G.H.draw_group(sim, cosmo, cfg, 0, 1)
    np.testing.assert_allclose(images[0], images[1], atol=1.e-9)
    assert not np.allclose(images[0, 0], images[0, 3])


def test_budget_per_draw_with_ties():
    scores = np.ones((2, 5, 3))
    tie = np.arange(30).reshape(scores.shape)
    expected = np.ones_like(scores, bool)
    expected[:, -1] = False
    np.testing.assert_array_equal(G.select(scores, tie, .8), expected)


def test_locked_gate_no_holdout_or_injection_leakage():
    cfg = dict(plan(), bootstrap=50)
    rng = np.random.default_rng(87)
    z = rng.normal(size=(2, 25, 2, 4, 3))
    f = rng.normal(size=(2, 25, 2, 3, 3))
    first = G.evaluate(z, f, cfg)
    z[..., 3, :] *= -1
    second = G.evaluate(z, f, cfg)
    for k in ('plain', 'angular'):
        assert first['development'][k]['methods'] == second['development'][k]['methods']
    z[1] *= -2
    f[1] += 10.
    last = G.evaluate(z, f, cfg)
    for k in ('thresholds', 'binary_threshold', 'fitted'):
        assert first[k] == last[k]
    for k in ('plain', 'angular'):
        raw = first['development'][k]['methods']['raw']
        assert raw['delta_ci'] == [0., 0.]
        assert raw['fixed']['accepted'] == 60
        assert raw['fixed']['risk'] == raw['fixed']['errors']/60
