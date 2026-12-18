import numpy as np
from lenser import patch_prediction as P
from test_s3_positive import fixture


def test_exclusion_and_hidden_pixels_do_not_affect_fit():
    _, m, _ = fixture()
    f = m.f
    core, keep = P.masks(f, [.36, .23], 1.)
    inside = m.blur[core.ravel()].sum(axis=0)
    outside = m.blur[keep.ravel()].sum(axis=0)
    assert not np.any(np.asarray(inside)*np.asarray(outside))
    image = 10. + 1000.*np.exp(-((f.radius-.55)/.2)**2)
    x, peak, record = P.fit(m, image, keep)
    image[~keep] = 1.e7
    y, other, changed = P.fit(m, image, keep)
    np.testing.assert_array_equal(x, y)
    assert other == peak and record == changed


def test_fixed_prediction_gain():
    rng = np.random.default_rng(66)
    base, halo, data = rng.normal(10., 1., (3, 19))
    score = P.score(data, [base, halo], 2.)
    assert np.isclose(score['score'], .5*np.sum(((data-base)**2-(data-halo)**2)/(4+base)))
