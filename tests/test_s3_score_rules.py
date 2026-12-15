import numpy as np
from scripts import s3_score_rules as D


def test_no_context_or_logit_shift_leaks_into_readout():
    scores = np.random.default_rng(11).normal(size=(24, len(D.R.NAMES), 3))
    a = D.features(scores)
    b = D.features(scores[:1] + scores[:1, :, 0:1])
    for name in a:
        np.testing.assert_allclose(a[name][:1], b[name], atol=1.e-12)


def test_held_triplet_order_never_enters_fit_or_prediction():
    scores = np.random.default_rng(73).normal(size=(222, len(D.R.NAMES), 3, 3))
    fit = np.arange(len(scores)) < 180
    a = D.predict(scores, fit)
    scores[~fit] = scores[~fit, :, ::-1]
    b = D.predict(scores, fit)
    for name in a:
        np.testing.assert_allclose(a[name][fit], b[name][fit])
        np.testing.assert_allclose(a[name][~fit], b[name][~fit, ::-1])


def test_score_fit_excludes_clean_anchors_and_held_data():
    z, ids, keys, tags = fixture()
    fit = D.R.M.grouped(ids, keys, tags)[1]
    a = D.evaluate(z, ids, keys, tags, n_boot=4)
    z[~fit | (tags == 'clean'), :, :, 0] += 3.
    b = D.evaluate(z, ids, keys, tags, n_boot=4)
    assert a['calibration'] == b['calibration']
    assert a['cuts'] == b['cuts']
    assert a['groups']['clean']['mean_brier_change']['original']['delta'] == 0


def fixture():
    tags = np.repeat(['clean', 'shifted_plain', 'shifted_varied'], [70, 70, 210])
    ids = np.r_[np.arange(70), np.arange(280)]
    z = np.random.default_rng(17).normal(size=(len(tags), len(D.R.NAMES), 3, 3))
    return z, ids, ids.copy(), tags
