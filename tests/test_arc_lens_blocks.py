import numpy as np
import pytest

from scripts import s3_arc_lens_blocks as M


def test_independent_block_and_template_owners():
    fits = {}
    for i,c in enumerate('CI'):
        m = np.diag([2.+i,1.+i])
        s = np.outer([1.,i],[1.,i])
        l = np.outer([1.+i,-1.],[1.+i,-1.])
        blocks,_ = M.A.split(m+s+l,m+s,m.diagonal())
        fits[c] = dict(mu=np.array([1.,2.+i]),cov=m+s+l,blocks=blocks,
                       template=np.array([[2.,i],[1.,-1.]]))
    cells,cond = M.project(fits,np.array([3.,4.]),np.array([1.,-3.]))
    assert set(cond)==set(M.CODES) and len(cells)==16
    for (t,a,b,c),x in cells.items():
        cov = fits[a]['blocks'][0]+fits[b]['blocks'][1]+fits[c]['blocks'][2]
        y = fits[t]['template']
        inv = np.linalg.inv(cov)
        np.testing.assert_allclose(x['energy'],np.diag(y.T@inv@y))
        parts = np.array([[2.,2.],[2.,1.],[1.,-3.]])
        np.testing.assert_allclose(x['q'],parts@inv@y,atol=1e-12)
        np.testing.assert_allclose(cond[a+b+c],np.linalg.cond(cov))


def test_no_repair_of_indefinite_source():
    with pytest.raises(ValueError):
        M.A.split(2*np.eye(2),np.eye(2),np.array([1.,1.1]))
    with pytest.raises(ValueError):
        M.path(-1)


def test_order_average_shares_interactions_and_restores_every_path():
    from scripts import s3_arc_lens_blocks_report as R
    cells = {}
    for k in M.CODES:
        m,s,l = (int(x=='C') for x in k)
        cells[k] = 10+m+2*s+3*l+4*m*s-2*s*l+9*m*s*l
    v,d = R.effects(cells)
    np.testing.assert_allclose(v[0],[6,6,5])
    np.testing.assert_allclose(d,[4,0,-2,9])
    np.testing.assert_allclose(v[1+R.ORDERS.index('MSL')],[1,6,10])
    np.testing.assert_allclose(v[1+R.ORDERS.index('LSM')],[14,0,3])
    np.testing.assert_allclose(v.sum(axis=1),17)
    cells.pop('CIC')
    with pytest.raises(ValueError):
        R.effects(cells)


def test_trial_contrasts_and_ambiguous_leads():
    from scripts import s3_arc_lens_blocks_report as R
    x = np.array([[0.,2.,1.],[4.,4.,4.]])
    np.testing.assert_allclose(R.contrasts(x),[2.,0.])
    np.testing.assert_allclose(R.contrasts(x+10),R.contrasts(x))
    assert R.leader([1.,.2,1.+1e-9])=='?'
    assert R.stable({'S','L'})=='mixed'
    assert R.stable({'S','?'})=='mixed'
    assert R.stable({'L'})=='L'


def test_reversed_draws_and_fixed_prediction_identity():
    from scripts import s3_arc_lens_blocks_report as R
    draws = [dict(cells={k:dict(q=np.arange(6).reshape(3,2)+i,energy=[v,4.])
                         for i,k in enumerate(R.FILTERS)}) for v in (1.,7.)]
    x,s = R.maps(draws)
    assert set(x)==set(R.CODES)
    for i,k in enumerate(R.FILTERS):
        h = x['H'+k]
        np.testing.assert_allclose(h,(np.array([4.,5.])+i)/2)
        for j,p in enumerate('CI'):
            np.testing.assert_allclose(s[p+k],(np.array([0.,1.])+i+2*j)/2)
            np.testing.assert_allclose(x[p+k],s[p+k]+h)
    draws[0]['cells']['IICC']['energy'][0] = 0.
    with pytest.raises(ValueError):
        R.maps(draws)
