import numpy as np
import pytest
import yaml
from scripts import s3_residual_cuts as R


def row(z, scale=1., x=0.):
    return dict(profile=dict(position=[x,0.], score=z*scale), joint=dict(position=[x,0.], score=z),
                capped=False)


def test_paired_maxima_and_negative_only_calibration():
    cfg = yaml.safe_load(R.CONFIG.read_text())
    a = R.read_results(R.CONTROL)['results']
    ref = R.calibrate(a, cfg)
    assert ref['counts']['low']['flags']+ref['counts']['high']['flags'] == ref['counts']['pooled']['flags']
    a['scores'][1] = []
    assert ref == R.calibrate(a, cfg)
    s = row(2.)
    s['joint']['position'][0] = 1.
    with pytest.raises(ValueError):
        R.features(s)
    for bad in (row(0), row(np.inf), row(1.,.5)):
        with pytest.raises(ValueError):
            R.features(bad)


def test_injected_image_gets_own_cut_and_correct_winner_may_be_missed():
    cfg = dict(seed=1, groups=4, slopes=[1.85,2.15], scale_split=1.3,
               bootstrap=100, localization=.3, max_view_false=.1)
    rows = [[[row(1.), row(4., 2.), row(4.)] for _ in range(4)] for _ in R.VIEWS]
    truth = [[dict(position=[0.,0.], gamma=cfg['slopes'][i%2] if v>=2 else None)
              for i in range(4)] for v in range(4)]
    cuts = dict(low=3., high=6., pooled=4., historical=9.)
    res = R.evaluate(rows, truth, cuts, cfg)
    assert res['screen'] and res['ci'] == [1.,1.]
    smooth = res['views']['smooth']
    assert smooth['split']['missed'] == [4,0]
    assert smooth['pooled']['located'] == [0,0]
    rows[0][0][2] = row(4., x=.5)
    rows[0][0][0] = row(5.)
    res = R.evaluate(rows, truth, cuts, cfg)
    assert not res['screen']
    assert res['views']['smooth']['split']['wrong'] == [0,1]
    truth[2].reverse()
    with pytest.raises(ValueError, match='slope'):
        R.evaluate(rows, truth, cuts, cfg)


def test_residual_table_replay():
    from scripts import s3_residual_report
    assert s3_residual_report.report() == (R.ROOT/'docs/generated/P6_residual.md').read_text()


def test_worst_cell_cut_and_pooled_budget():
    from scripts import s3_matched_cuts as M
    batch = R.read_results(M.SPENT)
    cfg = dict(batch['provenance']['config']['plan'], **yaml.safe_load(M.CONFIG.read_text()))
    spent = batch['results']
    ref = M.lock(spent, cfg)
    assert sum(ref['pooled']) == sum(ref['split'])
    for view in spent['scores']:
        for g in view:
            g[1:] = []
        for name in ['low','high']:
            z = [s for s,scale in (R.features(g[0]) for g in view)
                 if (scale <= cfg['scale_split']) == (name == 'low')]
            assert sum(s > ref['cuts'][name] for s in z) <= len(z)*cfg['guard_fraction']
    assert M.lock(spent, cfg) == ref
    with pytest.raises(ValueError, match='empty'):
        M.lock(spent, dict(cfg, scale_split=1.e6))


def test_matched_table_replay_and_fresh_images():
    from scripts import s3_matched_report as T
    trial, _ = T.verified()
    old = R.read_results(T.M.SPENT)['results']
    for key in ('images','macro','source'):
        def values(batch):
            return {v for view in batch['truth'] for row in view
                    for v in (row[key] if key == 'images' else [row[key]])}
        assert values(trial).isdisjoint(values(old))
    assert T.report() == (R.ROOT/'docs/generated/P6_matched.md').read_text()
