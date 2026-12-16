import numpy as np
import pytest
import yaml

for package in ('torch', 'scipy', 'sklearn', 'astropy', 'lenstronomy'):
    pytest.importorskip(package)

from scripts import s3_source_light as L


def test_positive_ray_traced_component():
    fit = L.G.AngularFit(.08, .15, 30., 14, 5)
    params = np.zeros(15)
    params[6] = .75
    u, v = fit.x-fit.dx@params[4:], fit.y-fit.dy@params[4:]
    light = fit.project(np.exp(-np.hypot(u-.12, v-.09)/.05)).reshape(fit.n, fit.n)
    sig = np.ones(light.size)
    positive = fit.source_features(params, light, sig, 6, [.02, .05])
    negative = fit.source_features(params, -light, sig, 6, [.02, .05])
    assert positive[2] > 0
    assert negative[2] == 0
    assert np.expm1(positive[2]) + np.expm1(positive[3]) == pytest.approx(np.mean(light**2))


def test_coarse_has_no_influence_on_fitted_weights():
    plan = dict(yaml.safe_load(L.CONFIG.read_text()), groups=10, bootstrap=100)
    x = np.random.default_rng(10).normal(size=(2, 3, 10, 3, 8))
    x[:, 2] = x[:, 1]
    first = L.assess(x, plan)
    assert first['methods']['source']['sampling_flip'] == 0.
    x[0, 2] += 1000.
    assert first == L.assess(x, plan)
    x[1] *= -1.
    assert first['fitted'] == L.assess(x, plan)['fitted']


def test_control_identity_and_guard():
    from scripts import s3_detector_control as D
    fit = L.G.AngularFit(.08, .15, 30., 10, 5)
    x = np.random.default_rng(98).normal(size=(20, 20))
    sig = np.ones(x.size)
    p = np.zeros(15)
    src = fit.source_features(p, x, sig, 4, [.03])
    assert src == fit.source_features(p, x, sig, 4, [.03], plane='detector')
    p[6] = .7
    assert src == fit.source_features(p, x, sig, 4, [.03], plane='detector')
    assert src != fit.source_features(p, x, sig, 4, [.03])
    with pytest.raises(ValueError):
        D.comparison(np.zeros(1), dict(split_hashes=['a']), dict(split_hashes=['b'], features=[]), {})
