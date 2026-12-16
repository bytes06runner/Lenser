import numpy as np
import pytest
import yaml
for package in ('torch', 'scipy', 'sklearn', 'astropy', 'lenstronomy'):
    pytest.importorskip(package)

from scripts import s3_hst_readout as R


def test_matching():
    plan = yaml.safe_load(R.CONFIG.read_text())
    cfg = yaml.safe_load(R.G.CONFIG.read_text())
    sim, lc, _ = R.G.H.setup(cfg)
    base, knots, blur = R.conditions(sim.s, plan)
    assert blur.psf_fwhm > base.psf_fwhm == knots.psf_fwhm
    assert base.source_amp == blur.source_amp
    assert knots.source_amp*knots.source_r_sersic**2 + (
        knots.source_knots*knots.source_knot_amp*knots.source_knot_r_sersic**2
    ) == pytest.approx(base.source_amp*base.source_r_sersic**2)
    groups = [[R.G.H.draw_group(R.G.H.dl.DeepLenseLikeSimulator(s), lc, cfg, 1, 2)[1]]
              for s in (base, knots, blur)]
    R.paired(groups)
    groups[2][0]['macro'] = 'wrong'
    with pytest.raises(ValueError):
        R.paired(groups)


def test_training_isolation_and_scene_bootstrap():
    plan = dict(yaml.safe_load(R.CONFIG.read_text()), groups=10, bootstrap=100)
    rng = np.random.default_rng(123)
    z = rng.normal(size=(2, 3, 10, 3, 3))
    f = rng.normal(size=z.shape)
    probs, weights = R.classify(z, f, plan)
    assert set(probs) == {'original', 'fits', 'combined', 'strength', 'logits'}
    z[1] += 30.
    f[1] *= 2
    assert R.classify(z, f, plan)[1] == weights
    # A single changed group is repeated under every condition. Resample it as a unit.
    perfect = np.broadcast_to(np.eye(3), z[1].shape)
    other = perfect.copy()
    other[:, 0] = np.roll(other[:, 0], 1, axis=-1)
    probs.update(combined=perfect, original=other)
    d = R.comparison(probs, plan)['combined_minus']['original']['accuracy']
    draws = np.random.default_rng(plan['seed']+1).integers(10, size=(100, 10))
    np.testing.assert_allclose(d['ci'], np.quantile((draws == 0).mean(1), [.025, .975]))
    assert d['mean'] == pytest.approx(.1)
