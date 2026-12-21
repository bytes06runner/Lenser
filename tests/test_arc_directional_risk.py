from itertools import product

import numpy as np
import pytest

from scripts import s3_arc_directional_risk as T


def fixture():
    e = np.array([True,False,True,False,False])
    h = np.array([False,True,False,False,True])
    p = np.array([[1.,-.4],[.6,.3]])
    mu = np.array([4.,-1.,2.,12.,2.])
    raw = np.array([[1.,1.,3.,-.4],[.5,.5,-1.,.2]])
    blocks = [np.diag([2.,3.]),np.ones((2,2)),np.diag([.2,.9])]
    cov = sum(blocks)
    low = np.linalg.cholesky(cov)
    return dict(keep=e,held=h,op=p,sky=1.,mean=mu,raw=raw,cov=cov,lower=low,
                templates=np.linalg.solve(low,raw),y=np.full(5,np.nan)),blocks


def test_all_noise_signs_reproduce_predicted_error_and_zero_contrast():
    s,blocks = fixture()
    mu = s['mean']
    # Exhaust independent signs with the simulator's first two moments.
    rows = [T.directional(s,blocks,mu+np.sqrt(abs(mu)+1.)*signs)
            for signs in product((-1.,1.),repeat=len(mu))]
    z = rows[0]
    assert z['zero']==[True,False,False]
    observed = np.array([v['observed'] for v in rows])
    np.testing.assert_allclose(observed.mean(0),z['bias'])
    np.testing.assert_allclose(observed.var(0),np.add(z['held_var'],z['exterior_var']))
    np.testing.assert_allclose((observed**2).mean(0),
        np.square(z['bias'])+np.add(z['held_var'],z['exterior_var']))
    assert np.all(observed[:,0]==0)


def test_opposite_held_noise_and_exterior_are_distinct():
    s,blocks = fixture()
    y = s['mean']+np.arange(1.,6.)
    v = T.directional(s,blocks,y)
    raw = s['raw']
    a = np.linalg.lstsq(s['cov'],raw[:,1:]-raw[:,:1],rcond=None)[0]
    np.testing.assert_allclose(v['held_noise'],np.array([2.,5.])@a)
    np.testing.assert_allclose(v['exterior_noise'],-(s['op']@[1.,3.])@a)
    for key,m in zip(('measurement','source','lens'),blocks,strict=True):
        np.testing.assert_allclose(v[key],np.diag(a.T@m@a))
    s['held'][0] = True
    with pytest.raises(ValueError):
        T.directional(s,blocks,y)


def test_correct_crossed_cell_and_not_native_held_noise():
    s,blocks = fixture()
    v = T.directional(s,blocks,s['mean']+1.)
    crossed = np.add(v['bias'],v['exterior_noise'])
    bank = dict(cells=[None,crossed,crossed+1,None],noise=[999]*3)
    mu = s['mean']
    h = s['held']
    bias = (mu[h]-s['op']@mu[s['keep']])/np.sqrt(abs(mu[h])+s['sky']**2)
    native = dict(banks=[bank,bank],bias=[bias.tolist(),(bias+1).tolist()])
    T.check_bias(s,native,0,v)
    with pytest.raises(AssertionError):
        T.check_bias(s,native,1,v)
    T.replay(v,native,0)
    with pytest.raises(AssertionError):
        T.replay(v,native,1)


def test_tau_exact_ties_and_undefined():
    from scipy.stats import kendalltau
    from scripts.s3_arc_directional_risk_report import tau
    x = np.array([1.,2.,3.,4.,2.])
    y = np.array([3.,3.,2.,6.,7.])
    assert tau(x,y)==pytest.approx(kendalltau(x,y).statistic)
    assert np.isnan(tau(x,np.ones_like(x)))
    assert np.isnan(tau(x[:0],y[:0]))


def test_scale_ratio_uses_equal_disk_means_and_keeps_zero_offsets():
    from scripts.s3_arc_directional_risk_report import metrics,average
    s,blocks = fixture()
    v = T.directional(s,blocks,s['mean']+1.)
    entry = metrics(v)
    assert entry[2:]==(1,3)
    assert entry[0][0]==pytest.approx(np.mean(v['quoted']))
    m2 = entry[0].copy()
    m2[0] *= 5
    other = (m2,np.full((3,3),np.nan),0,8)
    means,ranks,z,n = average([entry,other])
    assert np.isnan(ranks).all() and (z,n)==(1,11)
    assert means[1]/means[0]==pytest.approx(entry[0][1]/(3*entry[0][0]))
    v['observed'][0] = 1.
    with pytest.raises(ValueError):
        metrics(v)


def test_omission_breaks_consistency_and_no_imputation():
    from scripts.s3_arc_directional_risk_report import groups,summary,checks
    def row(rank):
        return np.ones(10),np.tile([rank,0.,.5],(3,1)),0,4
    data = {(1,i):[row(.7),row(.6)] for i in range(2)}
    assert summary(*groups(data)[:2])
    data[1,0][0] = row(-.1)
    full,omit,_ = groups(data)
    assert checks(full[1,'all','AB'],0)[1]=='+'
    assert not summary(full,omit)
    assert checks(row(np.nan),0)[1]=='undefined'
    assert checks(row(0.),0)[1]=='tie'
    with pytest.raises(ValueError):
        groups({(1,0):[row(.5)]})
