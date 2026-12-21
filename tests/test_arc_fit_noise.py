import itertools
import numpy as np
import pytest
from lenser import arc_fit_noise as F


def sample():
    rng = np.random.default_rng(366)
    return (rng.normal(size=(2,4,3)), rng.normal(size=(2,3)),
            rng.normal(size=3), rng.normal(size=4),
            rng.uniform(.1,2,3), rng.uniform(.1,2,4))


def test_risk_and_disagreement_by_all_symmetric_noise_draws():
    a,y,x,h,e,s = sample()
    result = F.cross(a,y,x,h,e,s)
    errors = []
    for signs in itertools.product([-1,1], repeat=len(x)):
        u,v = [(h-op@(x+e*signs))/s for op in a]
        errors.append([np.mean(w*w) for w in (u,v,u-v)])
    F.close(np.array(result['risks'])[:,2],np.mean(errors,axis=0))
    F.close(np.sum(np.array(result['energy'])[:,:3], axis=1), np.array(result['energy'])[:,3])


def test_identical_states_counts_and_zero_noise():
    a,y,x,h,e,s = sample()
    same = F.cross(a[[0,0]],y,x,h,e,s)
    F.close(np.array(same['effects'])[[1,3]], 0.)
    F.close(same['risks'][2], 0.)
    r = F.cross(a,np.stack([x,x]),x,h,e*0,s)
    F.close(r['effects'][2:],0.)
    F.close(np.array(r['risks'])[:,1],0.)
    F.close(r['mean_shift'],0.)


def test_interaction_only_and_permutation():
    a,y,x,h,e,s = sample()
    r = F.cross(np.stack([a[0],-a[0]]),np.stack([y[0],-y[0]]),x*0,h*0,e,s)
    F.close(r['effects'][:3],0.)
    F.close(r['effects'][3],-(a[0]@y[0])/s)
    orig = F.cross(a,y,x,h,e,s)
    flip = F.cross(a[:,::-1,::-1],y[:,::-1],x[::-1],h[::-1],e[::-1],s[::-1])
    for key in ['risks','energy','mean_shift']:
        F.close(orig[key], flip[key])
    F.close(orig['effects'],np.array(flip['effects'])[:,::-1])
    meta = dict(keep=e,held=s,grid=a,optics='a',sky=.1,mean=h)
    with pytest.raises(ValueError,match='ordered'):
        F.matched(meta,dict(meta,held=s[::-1]))


def test_projection_uses_native_precision_all_offsets_and_signed_cost():
    a,y,x,h,e,s = sample()
    r = F.cross(a,y,x,h,e,s)
    rng = np.random.default_rng(7)
    z = rng.normal(size=(4,4))
    cov = z@z.T+np.eye(4)
    lower = np.linalg.cholesky(cov)
    bank = rng.normal(size=(4,7))
    bank[:,1] = bank[:,0]
    noise = rng.normal(size=4)
    weight = np.linalg.solve(cov,bank)
    scores = np.sum((h[:,None]+noise[:,None]-(a[1]@y[1])[:,None]-.5*bank)*weight,axis=0)
    v = F.project(lower,np.linalg.solve(lower,bank),s,noise,r,1,scores)
    F.close(v['effects'],(r['effects']*s)@(weight[:,1:]-weight[:,:1]))
    F.close(np.array(v['cells'])[:,0],0.)
    with pytest.raises(AssertionError):
        F.project(lower,np.linalg.solve(lower,bank),s,noise,r,0,scores)


def test_route_requires_unanimous_galaxy_metrics_and_ignores_roundoff():
    a = [[1.,2.,3.,4.]]*3
    assert F.route({1:a,2:a}) == 'interaction'
    assert F.route({1:a,2:[*a[:2],[4,3,2,1]]}) == 'mixed'
    assert F.route({1:[[1,1+np.finfo(float).eps,0,0]]*3}) == 'mixed'


def test_equal_site_means_before_galaxy_vote_and_missing_metric_refusal():
    from scripts.s3_arc_fit_noise_report import aggregate
    x = np.tile([1,0,0,0], (3,1))
    y = np.tile([0,2,0,0], (3,1))
    g = aggregate({(1,1):(x,None),(1,2):(y,None),(2,1):(x,None)})
    F.close(g[1], (x+y)/2)
    assert F.route(g) == 'mixed'
    with pytest.raises(ValueError, match='missing'):
        F.route({1:x[:2]})
    with pytest.raises(ValueError, match='incomplete'):
        aggregate({(1,1):(x[:2],None)})
