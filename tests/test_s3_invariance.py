import numpy as np
import pytest
import yaml
for package in ('torch', 'scipy', 'sklearn', 'astropy', 'lenstronomy'):
    pytest.importorskip(package)
from scripts import s3_invariance as S


def test_paired_penalty_gradient_and_null():
    cfg = yaml.safe_load(S.CONFIG.read_text())
    rng = np.random.default_rng(563)
    x = rng.normal(size=(4, 15, 3, 6))
    w = S.train(x, cfg)['paired']
    z = ((x-w['mean'])/w['scale']).reshape(-1, 6)
    d = z[90:]-z[:90]
    err = (S.predict(x, w)-np.eye(3)).reshape(-1, 3)
    b = np.array(w['weight'])
    grad = .5*err.T@z + b/cfg['C'] + cfg['penalty']*b@d.T@d
    np.testing.assert_allclose(grad, 0, atol=1.e-4)
    x[2:] = x[:2]
    identical = S.train(x, cfg)
    for arm in ('paired', 'augmented'):
        np.testing.assert_allclose(S.predict(x, identical[arm]), S.predict(x, identical['reference']), atol=1.e-6)


def test_balanced_replay():
    cfg = dict(yaml.safe_load(S.CONFIG.read_text()), groups=10)
    x = np.random.default_rng(12).normal(size=(4, 10, 3, 4))
    w = S.train(x, cfg)['reference']
    result = S.evaluate(x, dict(original=w, reference=w, augmented=w, paired=w), cfg)
    assert result['contrasts']['paired']['augmented']['accuracy']['ci'] == [0., 0.]
    assert not result['screens']['paired']['gain']


def test_zero_penalty_is_same_as_training_on_pairs():
    cfg = dict(yaml.safe_load(S.CONFIG.read_text()), penalty=0.)
    x = np.random.default_rng(31).normal(size=(4, 8, 3, 4))
    w = S.train(x, cfg)
    assert w['augmented'] == w['paired']
