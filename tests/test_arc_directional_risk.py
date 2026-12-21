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
