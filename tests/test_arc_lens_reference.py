import numpy as np
import pytest
from scripts import s3_arc_lens_reference_report as M


def test_constant_offset_and_trial_contrasts():
    np.testing.assert_allclose(M.moments(np.full(3,2.)),[0.,4.])
    np.testing.assert_allclose(M.moments(np.array([0.,1.,2.])),[2.,5/3])
    for z in (np.zeros(1),np.ones((3,1)),np.array([1.,np.nan])):
        with pytest.raises(ValueError):
            M.moments(z)


def test_reference_sign_and_cross_swap():
    f,m,a,b = np.array([[4.,3.,0.],[1.,2.,0.],[1.,1.,0.],[0.,2.,0.]])
    x,v,err = M.contrasts(f,m,a,b)
    np.testing.assert_array_equal(x['HP'],[3.,1.,0.])
    np.testing.assert_array_equal(x['Same'],[3.,2.,0.])
    np.testing.assert_array_equal(x['Shift'],[4.,0.,0.])
    np.testing.assert_array_equal(x['Cross'],[4.,1.,0.])
    np.testing.assert_array_equal(v,[1.,-1.,0.])
    rev,u,_ = M.contrasts(f,m,b,a)
    np.testing.assert_array_equal(u,-v)
    np.testing.assert_array_equal(rev['Same'],x['Cross'])
    np.testing.assert_allclose(err[2],M.moments(m-b))


def test_ties_and_clearance():
    r = dict(j=0,d=np.arange(3.),inside=np.array([True,False,False]))
    x = {k:np.array([1.,0.,-1.]) for k in M.MODES}
    z = np.zeros((3,2))
    assert M.evaluate(r,x,np.zeros(3),z)['clear']
    assert not M.evaluate(r,x,np.ones(3),z)['clear']
    x['Cross'][1] = 1.
    assert not M.evaluate(r,x,np.zeros(3),z)['clear']


def test_pool_squares_before_rooting():
    rows = [dict(site=i,galaxy=i//2) for i in range(3)]
    data = {(i,n,'II','B'):dict(err=np.full((3,2),float(i*i)),terms=np.zeros((3,2)))
            for i in range(3) for n in M.T.PAIRS}
    _,err,_ = M.pool(rows,data,'II','B')
    np.testing.assert_allclose(err,1.5)


def test_preservation_and_repeat_require_the_same_disk():
    def direction(hp,cross,clear,full=False):
        pos = {k:dict(near=z) for k,z in [('HP',hp),('Cross',cross),('F',full)]}
        return dict(pos=pos,clear=clear)
    good = direction(True,True,True)
    lost = direction(True,False,False)
    gain = direction(False,True,True)
    assert M.gate([good,lost])==(False,False,False)
    assert M.gate([gain,lost])==(False,True,False)
    assert M.gate([gain,good])==(True,True,True)
    assert M.gate([direction(True,True,True,True)]*2)==(True,True,False)
