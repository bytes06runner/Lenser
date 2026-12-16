import numpy as np
import pytest
import yaml

for package in ('torch', 'scipy', 'sklearn', 'astropy', 'lenstronomy'):
    pytest.importorskip(package)

from scripts import s3_profile as P


def test_flux_and_slope():
    cfg = yaml.safe_load(P.CONFIG.read_text())
    parent = P.read_results(P.PARENT)
    old = parent['provenance']['config']
    (_, s), _, _ = P.B.instrument(old['plan'], old['inherited'])
    rng = np.random.default_rng(70)
    changed = P.change_source(s, rng, cfg)
    def flux(setting):
        return (setting.source_amp*setting.source_r_sersic**2 +
                setting.source_knots*setting.source_knot_amp*setting.source_knot_r_sersic**2)
    assert flux(s) == pytest.approx(flux(changed))
    seed = P.H.dl.image_seed(17, 0, 0, 25)
    noise = rng.normal(size=(2, s.num_pix, s.num_pix))
    ims, a = P.triplet(s, seed, None, noise)
    other, b = P.triplet(s, seed, 2., noise)
    assert a['population'] == b['population']
    np.testing.assert_allclose(ims, other, atol=.01, rtol=1.e-4)


def test_same_scores_different_held_scene_mix():
    parent = P.read_results(P.PARENT)
    w = parent['results']['fitted']
    rng = np.random.default_rng(44)
    x = rng.normal(size=(4, 10, 3, 30))
    cfg = dict(yaml.safe_load(P.CONFIG.read_text()), groups=10, bootstrap=100)
    first = P.evaluate(x, w, cfg)
    x[1:] *= -1
    second = P.evaluate(x, w, cfg)
    for k in first['methods']:
        assert first['methods'][k]['repeat'] == second['methods'][k]['repeat']
