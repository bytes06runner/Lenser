import numpy as np
import pytest

from scripts import s3_arc_lens_scale_report as M


def draws():
    return [dict(cells={'IIII':dict(q=[[1.,2.],[3.,4.],[5.,6.]],energy=[v,4.])})
            for v in (1.,7.)]


def test_raw_rows_and_normalization():
    x = draws()
    q,e = M.exposures(x,'IIIII')
    np.testing.assert_array_equal(q[0],[[5.,6.],[3.,4.]])
    np.testing.assert_array_equal(M.exposures(x,'CIIII')[0][0,1],[1.,2.])
    np.testing.assert_array_equal(q.mean(axis=0)/np.sqrt(e.mean(axis=0)),q[0]/2)
    x[0]['cells']['IIII']['energy'][0] = 0.
    with pytest.raises(ValueError):
        M.exposures(x,'IIIII')


def test_common_scale_invariant_endpoint_scale_changes_split():
    q,e = M.exposures(draws(),'IIIII')
    a,b = (q,e),(q*3,e*4)
    x = M.paths(a,b)
    np.testing.assert_allclose(x[1.][0,0],q[0]*.75)
    np.testing.assert_allclose(x[1.][0,1],-q[0]*.5)
    np.testing.assert_allclose(x[1.],M.split(a,b,1.7,1.7))
    for s in (.5,2.):
        assert not np.allclose(x[1.],x[s])
        np.testing.assert_allclose(x[1.].sum(axis=1),x[s].sum(axis=1))
    with pytest.raises(ValueError):
        M.split(a,b,0.,1.)


def test_moving_rival_cost_and_halo_only_reference():
    a = np.array([[2.,1.,0.],[1.,3.,0.]])
    b = np.array([[1.,0.,3.],[2.,0.,2.]])
    v = np.tile(np.stack([b-a,np.zeros_like(a)]),(3,1,1,1))
    out = M.trace(a,b,v,0)
    assert out['full_cost']==5 and out['direct_cost']==3
    assert out['full_gap']==-1 and out['direct_gap']==-3
    np.testing.assert_array_equal(out['full'][0],[4.,0.])
    np.testing.assert_array_equal(out['target'][0],[-1.,0.])
