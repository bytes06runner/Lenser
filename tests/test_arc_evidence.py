import numpy as np
import pytest
from scipy.special import logsumexp
from lenser import arc_evidence as E


@pytest.mark.parametrize('zero',[False,True])
def test_mixture_matches_direct_gaussian_density(zero):
    rng = np.random.default_rng(321)
    x = rng.normal(size=(21,4))
    if zero:
        x[:,-1] = 0.
    ext,t = x[:14],x[14:]
    out = E.score(ext.T@ext,t.T@t,len(t),0.)
    def density(y):
        c = np.eye(len(y))+np.outer(y[:,-1],y[:,-1])
        r = y[:,0,None]-np.column_stack([np.zeros(len(y)),y[:,1:3]])
        costs = [.5*np.sum(r*r,axis=0),
                 .5*(np.sum(r*np.linalg.solve(c,r),axis=0)+np.linalg.slogdet(c)[1])]
        return logsumexp(-np.array(costs),axis=0)-np.log(2.)
    all_data,exterior = density(x),density(ext)
    for arm,p in [('joint',all_data),('exterior',exterior),('conditional',all_data-exterior)]:
        np.testing.assert_allclose(out['scores'][arm],p[1:]-p[0],atol=1.e-10)
    assert out['loss']['mixture'] == pytest.approx((exterior[0]-all_data[0])/len(t))
    if zero:
        np.testing.assert_allclose(out['scores']['joint'],out['scores']['joint_base'])


def test_truth_and_other_inputs_never_used():
    rng = np.random.default_rng(321)
    z = rng.normal(size=(30,7))
    table = z.T@z
    def run():
        return E.score(*E.image_products(dict(exterior=table,target=table)),30,0.)
    before = run()
    table[:,1:4] = table[1:4] = np.nan
    assert before == run()
    with pytest.raises(ValueError):
        E.score(table,table,30,0.)


def test_displaced_peak_rejects_even_with_a_better_nearby_response():
    from scripts.s3_arc_evidence_report import screen
    def example(site, scene, group, joint):
        arm = dict(scores=dict(base=[0., 0.],joint=[joint,joint]),loss=dict(base=0.,mixture=0.))
        return dict(key=[0,site,scene,0],group=group,arms=dict(base=arm))
    cases = [example(0,j,'repeat',-1.) for j in (0,1)]+[example(1,j,'near',float(j)) for j in (0,1)]
    assert screen(cases,'base','joint','mixture')[-1]
    cases += [example(2,j,'other',.1) for j in (0,1)]
    assert not screen(cases,'base','joint','mixture')[-1]
    with pytest.raises(ValueError):
        screen(cases+cases,'base','joint','mixture')
