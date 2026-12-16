import numpy as np
import pytest
import yaml
for package in ('torch', 'scipy', 'sklearn', 'astropy', 'lenstronomy'):
    pytest.importorskip(package)

from scripts import s3_scan_control as C


def test_profile_scan_has_matched_control_and_stable_position():
    cfg = yaml.safe_load(C.H.CONFIG.read_text())
    old = C.read_results(C.H.P.PARENT)['provenance']['config']
    settings, cosmo, probe = C.H.P.B.instrument(old['plan'], old['inherited'])
    scan = C.H.HaloScan(probe.fit, cosmo, cfg)
    sim = C.H.H.dl.DeepLenseLikeSimulator(settings[0])
    data, _ = C.H.scenes(sim, cosmo, dict(cfg, seed=3), 1, 1, gamma=2.15)
    first = scan.measure(data[0])
    result = scan.measure(data[0], extended=True)
    assert first['knots'] == result['knots']
    for name, ref in [('scaled', 'knots'), ('joint', 'profile')]:
        assert result[name]['position'] == result[ref]['position']
        assert abs(result[name]['score']) <= abs(result[ref]['score'])


def test_grouped_localization_contrast():
    cfg = yaml.safe_load(C.H.CONFIG.read_text())
    cfg.update(yaml.safe_load(C.CONFIG.read_text()))
    cfg.update(groups=10, bootstrap=150)
    def m(v):
        return {k:dict(position=[1. if k == 'knots' else 0., 0.], score=v) for k in C.METHODS}
    cal = [[[m(i)] for i in range(10)]]*4
    cuts = C.lock(cal, cfg)
    truth = [[dict(parameters=[dict(angular=dict(center_x=0., center_y=0.))]*2)]*10]*4
    values = [[[m(i), m(-1), m(20)] for i in range(10)]]*4
    summary = C.evaluate(values, truth, cuts, cfg)
    assert summary['contrasts']['knots']['upper']['ci'] == [1., 1.]
    assert summary['contrasts']['scaled']['upper']['ci'] == [0., 0.]
    assert not summary['screens']['beyond_scale']
