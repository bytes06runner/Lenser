import numpy as np
import pytest
import yaml

for package in ('torch', 'scipy', 'sklearn', 'astropy', 'lenstronomy'):
    pytest.importorskip(package)

from scripts import s3_cross_arc as D


@pytest.mark.parametrize('sampling', [2, 4])
def test_unseen_pixels_do_not_enter_forecast(sampling):
    fit = D.G.AngularFit(.08, .151, 30., 20, 20, sampling=sampling)
    params = np.array([9., 7., -.1, 6., .05, .1, 1., .01, -.02, .05, .01, .003, .001, -.01, .005])
    y, jac = fit.forward(params)
    h = np.linspace(-1., 1., len(params))
    expected = (fit.forward(params+1.e-6*h)[0]-fit.forward(params-1.e-6*h)[0])/2.e-6
    np.testing.assert_allclose(jac@h, expected, atol=1.e-4, rtol=1.e-5)
    image = y.reshape(fit.n, fit.n) + np.random.default_rng(81).normal(0., 30., (fit.n, fit.n))
    for direction in (False, True):
        train, test = D.C.masks(fit, 3, direction)
        assert not np.any(train & test)
        modified = np.where(train, image, 1.e8)
        a = D.C.forecast(fit, image, train, test, 5, [.03])
        b = D.C.forecast(fit, modified, train, test, 5, [.03])
        for original, changed in zip(a[:2], b[:2]):
            np.testing.assert_array_equal(original, changed)
        assert a[2] == b[2]
        assert a[1][test].sum() > 0
        assert np.sum(a[1][test]**2) == pytest.approx(np.sum(a[1][::-1][test]**2))
    with pytest.raises(ValueError):
        D.C.masks(fit, 1)
    with pytest.raises(ValueError):
        D.C.forecast(fit, image, train, train, 5, [.03])


def test_pair_before_resampling():
    cfg = dict(yaml.safe_load(D.CONFIG.read_text()), groups=12, bootstrap=199)
    pairs = [[dict(bound_hits=0, rigid=1, flexible=1, baseline=3., reflected=3., source=2., matched=1),
              dict(bound_hits=0, rigid=1, flexible=1, baseline=1., reflected=1., source=1., matched=0)]
             for _ in range(12)]
    data = dict(smooth=[pairs, pairs], knots=[pairs, pairs])
    summary = D.C.summary(data, cfg)
    assert summary['promising']
    assert summary['summary']['knots']['fine']['ci'] == [.25, .25]
    pairs[0][1]['rigid'] = 0
    assert not D.C.summary(data, cfg)['promising']
