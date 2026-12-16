import numpy as np
import pytest
import yaml

for package in ('torch', 'scipy', 'sklearn', 'astropy', 'lenstronomy'):
    pytest.importorskip(package)

from scripts import s3_placement as A


def test_same_negative_and_peak_as_original_scan():
    cfg = dict(A.read_results(A.PARENT)['provenance']['config']['plan'],
               **yaml.safe_load(A.CONFIG.read_text()))
    cfg['seed'] = 193
    old = A.read_results(A.H.P.PARENT)['provenance']['config']
    settings, cosmo, _ = A.H.P.B.instrument(old['plan'], old['inherited'])
    sim = A.simulator.dl.DeepLenseLikeSimulator(settings[1])
    ims, r = A.draw(sim, cosmo, cfg, 0, 1.85)
    previous, _ = A.H.scenes(sim, cosmo, cfg, 1, 0, gamma=1.85)
    np.testing.assert_array_equal(ims[0], previous[0])
    np.testing.assert_array_equal(ims[1], previous[-1])
    r0, r1 = cfg['annulus_arcsec']
    assert r0 <= np.linalg.norm(r['positions'][1]) <= r1
    assert len(set(r['images'])) == 3


def test_best_pixel_baseline_uses_same_threshold():
    def record(x):
        return dict(peak=[0.,0.], **{name:dict(score=x, position=[1.,0.]) for name in A.C.METHODS})
    cfg = dict(groups=4, seed=100, bootstrap=100, localization=.3)
    truth = [[dict(positions=[[0.,0.],[1.,0.]])]*4]*4
    rows = [[[record(-1), record(1), record(i)] for i in range(4)]]*4
    cuts = {k:dict(cut=0.) for k in A.C.METHODS}
    result = A.evaluate(rows, truth, cuts, cfg, np.array([[0.,0.],[1.,0.]]))
    assert result['smooth']['joint']['area']['located']['hits'] == 3
    assert result['smooth']['joint']['area']['brightest']['hits'] == 0
    assert result['smooth']['joint']['peak']['gain_vs_brightest']['mean'] == -1.
