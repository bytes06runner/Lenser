import numpy as np
import pytest
import yaml

for package in ('torch', 'scipy', 'sklearn', 'astropy', 'lenstronomy'):
    pytest.importorskip(package)

from scripts import s3_halo_scan as S
from lenser.halo_scan import response


def test_marginal_response():
    rng = np.random.default_rng(194)
    jac = rng.normal(size=(100, 7))
    z = rng.normal(size=(100, 5))
    y = rng.normal(size=100)
    result = response(y, jac, z)
    for score, vector in zip(result, z.T):
        residual = vector - jac@np.linalg.lstsq(jac, vector, rcond=None)[0]
        assert score == pytest.approx(y@residual/np.linalg.norm(residual))
    np.testing.assert_allclose(response(y+jac[:, 0], jac, z), result, atol=1.e-9)
    with pytest.raises(ValueError):
        response(y, jac, jac)


def test_scan_and_mass_pairing():
    cfg = yaml.safe_load(S.CONFIG.read_text())
    old = S.read_results(S.P.PARENT)['provenance']['config']
    settings, cosmo, probe = S.P.B.instrument(old['plan'], old['inherited'])
    scan = S.HaloScan(probe.fit, cosmo, cfg)
    assert len(scan.grid) == len(cfg['scan']['radii'])*cfg['scan']['angles']
    sim = S.H.dl.DeepLenseLikeSimulator(settings[0])
    a, r = S.scenes(sim, cosmo, dict(cfg, seed=101), 1, 3)
    assert len(a) == 3 and len(set(r['images'])) == 3
    for m, p in zip(cfg['masses'], r['parameters']):
        assert p['parent_M200c_msun'] == m
        for k in ('center_x', 'center_y'):
            assert p['angular'][k] == r['parameters'][0]['angular'][k]
    scores = scan.measure(a[0])
    assert all(scores[k]['position'] in scan.grid.tolist() for k in ('standard', 'knots'))


def test_false_alarm_threshold_and_localization():
    cfg = dict(yaml.safe_load(S.CONFIG.read_text()), groups=10, bootstrap=50)
    def record(value, x):
        return {k: dict(score=value, position=[x, 0]) for k in ('standard', 'knots')}
    cuts = S.lock([[[record(i, 0)] for i in range(10)]]*2, cfg)
    assert cuts['standard']['calibration_rate'] == .1
    truth = [[dict(parameters=[dict(angular=dict(center_x=0, center_y=0))]*2)]*10]*2
    data = [[[record(i, 0), record(20, 1), record(20, 0)] for i in range(10)]]*2
    row = S.evaluate(data, truth, cuts, cfg, np.zeros((1, 2)))['smooth']['knots']
    assert row['false_flags'] == 1
    low, high = row['masses'].values()
    assert low['recovery'] == high['recovery'] == 1.
    assert low['localized_recovery'] == 0. and high['localized_recovery'] == 1.
    assert high['gained'] == 9 and high['lost'] == 0
