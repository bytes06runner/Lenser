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


def test_revised_smoothing_and_peak_are_mask_safe():
    _, m, _ = fixture()
    f = m.f
    _, keep = P.masks(f, [.36, .23], 1.)
    image = np.full(keep.shape, 1000.)
    image[~keep] = 1.e7
    sigma = f.solve_image(image, keep, normalize_mask=True)[3]
    np.testing.assert_allclose(sigma[keep.ravel()]**2, f.sky**2+1000.)
    x, peak, record = P.fit(m, image, keep, scale_mask=keep, normalize_mask=True)
    image[~keep] = -100.
    y, other, changed = P.fit(m, image, keep, scale_mask=keep, normalize_mask=True)
    np.testing.assert_array_equal(x, y)
    assert peak == other == 1000. and record == changed


def test_production_masks_separate_optical_support():
    from scripts import s3_patch as patch
    from lenser.source_grid import optics
    f = patch.S.S.P.instrument()[2].fit
    mat = optics(f)
    settings = patch.plan(True)['settings']
    for row in patch.S.read_results(patch.OUT)['results']['rows']:
        core, keep = P.masks(f, row['position'], settings['widths_fwhm'])
        assert core.sum() == row['pixels'] and keep.sum() == row['keep']
        inner = mat[core.ravel()].sum(axis=0)
        outer = mat[keep.ravel()].sum(axis=0)
        assert not np.any(np.asarray(inner)*np.asarray(outer))


def test_ranking_omits_duplicate_copies_of_same_galaxy():
    from scripts.s3_patch_report import order
    z = np.array([[0., 4.], [1., 1.], [5., 2.]])
    draws = [0, 0, 1, 2]
    wins = [float(z[i, 1] > z[j, 0])+.5*(z[i, 1] == z[j, 0])
            for i in draws for j in draws if i != j]
    assert np.isclose(order(z, np.bincount(draws)[None])[0], np.mean(wins))
