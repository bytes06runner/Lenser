import numpy as np
import pytest
import yaml

for package in ('torch','scipy','sklearn','astropy','lenstronomy'):
    pytest.importorskip(package)

from scripts import s3_joint as J, s3_placement as A
from lenser.joint_light import JointLight
from lenser.inference_gate import AngularFit


def experiment():
    cfg = dict(J.read_results(J.REFERENCE)['provenance']['config']['plan'],
               **yaml.safe_load(J.CONFIG.read_text()))
    old = A.read_results(A.H.P.PARENT)['provenance']['config']
    settings,cosmo,probe = A.H.P.B.instrument(old['plan'],old['inherited'])
    fit = AngularFit(.08,.151,31.,8,60)
    return JointLight(A.H.HaloScan(fit,cosmo,cfg),cfg)


@pytest.mark.parametrize('plane',['source','detector'])
def test_reconstructed_gradient_and_jacobian(plane):
    m = experiment()
    p = np.array([6.,6.,.7,5.,.06,-.02,.56,.02,-.01,.03,-.01,0.,.001,0.,0.,
                  -.1,.35,.07,-.05,.23,.09,.06])
    def pixel(x):
        return m.model(x,400.,plane)[0]
    _,jac,gradient,host = m.model(p,400.,plane)
    eps = 1.e-6
    for j,shift in enumerate(np.eye(len(p))*eps):
        fd = (pixel(p+shift)-pixel(p-shift))/(2*eps)
        np.testing.assert_allclose(fd,jac[:,j],atol=2e-4,rtol=1.e-5)
    h = m.scan.fields[:,:,17]
    fd = (m.model(p,400.,plane,eps*h)[0]-m.model(p,400.,plane,-eps*h)[0])/(2*eps)
    full = m.f.project(gradient[0]*h[0]+gradient[1]*h[1]).ravel()
    np.testing.assert_allclose(full,fd,atol=5e-6,rtol=1.e-5)
    assert np.array_equal(gradient[0],host[0]) == (plane=='detector')
    p[15] = 0
    np.testing.assert_allclose(pixel(p[:16]),m.f.forward(p[:15])[0],atol=1.e-9)


def test_flag_ties_and_budget():
    cal = [[dict(band=b,**{k:dict(score=i) for k in J.ARMS}) for i in range(5)]
           for b in ('low','high')]
    out = J.lock(cal,dict(low=2,high=3),{})
    for k in J.ARMS:
        assert sum(J.flags(s,k,out['cuts']) for s in cal[0])==2
        assert sum(J.flags(s,k,out['cuts']) for s in cal[1])==1
    cal[1][4]['source']['score'] = 3
    with pytest.raises(ValueError,match='ties'):
        J.lock(cal,dict(low=2,high=3),{})


def test_grouping_and_unconditional_denominator():
    def row(j):
        out = dict(start_status=[2],band='low',source_fit=dict(status=[],boundary=False),
                   detector_fit=dict(status=[],boundary=False))
        for arm in J.ARMS:
            out[arm] = dict(score=j,position=[0.,0.] if arm=='source' else [1.,1.])
        return out
    cfg = dict(groups=4,bootstrap=60,seed=3,slopes=[1.85,2.15],localization=.3,
               max_failed_fraction=.1,max_view_false=.1,max_smooth_loss=.1)
    cal = dict(cuts={arm:dict(low=0) for arm in J.ARMS})
    truth = [[dict(gamma=None if v<2 else cfg['slopes'][i%2],position=[0.,0.])
              for i in range(4)] for v in range(4)]
    scores = [[[row(0),row(1),row(2)] for _ in range(4)] for _ in range(4)]
    result = J.evaluate(scores,truth,cal,cfg)
    assert result['passed']
    assert result['clumpy']['reference']['ci'][0][0] == [1.,1.]
    for v in (1,3):
        for g in scores[v]:
            g[1]['source']['score'] = 0.
    r = J.evaluate(scores,truth,cal,cfg)
    assert not r['passed'] and r['checks']['position'] and not r['checks']['recovery']


def test_cosmos_matching_and_duplicate_rejection():
    from scripts import s3_joint_cosmos as T
    from lenser.sim.sources import pool_bucket
    ids = [i for i in range(100) if pool_bucket(i)==7][:2]
    def group(gid, v):
        return dict(id=[gid],galaxy=gid,position=[0.,1.], rotation=.2, concentration=12.,
                    truncation_over_Rs=3.,exp_time=1000.,modes=[],macro='lens',source=v,images=[v])
    cfg = dict(groups=2,bucket=7)
    x = [[group(gid,v) for gid in ids] for v in ('twin','real')]
    T.check(x,cfg)
    x[0][1]['rotation'] = 0.
    with pytest.raises(ValueError,match='rotation'):
        T.check(x,cfg)
    with pytest.raises(ValueError,match='selection'):
        T.check([[row[0]]*2 for row in x],cfg)


def test_sampling_control_keeps_flags_separate():
    from scripts import s3_joint_stress as S
    cfg = dict(groups=4,slopes=[1.85,2.15],bootstrap=100,seed=33,localization=.3)
    def result(x):
        return dict(start_status=[2],source_fit=dict(status=[]),band='low',
                    **{k:dict(score=0.,position=[x if k=='source' else 1.,0.]) for k in J.ARMS})
    truth = [[dict(position=[0.,0.],gamma=cfg['slopes'][i%2]) for i in range(4)]]*2
    scores = [[dict(negative=result(1),lower=result(v),fine=result(0)) for i in range(4)] for v in (0,1)]
    cuts = {k:dict(low=1.) for k in J.ARMS}
    res = S.evaluate(scores,truth,cfg,cuts)
    assert res['change_in_gain']['ci']==[-1.,-1.]
    assert res['views']['varied']['fine_near']==4
    assert res['views']['varied']['arms']['source']['located']==0
