import numpy as np
import pytest
from scripts import s3_arc_exterior_warning as E


def test_only_exterior_crosses_boundary():
    image = np.arange(9.).reshape(3,3)
    e = np.arange(9)%2==0
    x = E.visible(image,e)
    image.ravel()[~e] = np.nan
    np.testing.assert_array_equal(E.visible(image,e),x)
    image.ravel()[e] = np.nan
    with pytest.raises(ValueError):
        E.visible(image,e)
    with pytest.raises(ValueError):
        E.reconstruct(None,x,e,e,None)


def test_signed_projection_and_order_invariant_normalization():
    t = np.array([[2.,1.],[1.,-1.]])
    q,d = E.project(t,np.diag([2.,1.]),np.array([-1.,2.]))
    np.testing.assert_allclose(q,[1.,-2.5])
    np.testing.assert_allclose(d,[3.,1.5])
    a,b = np.stack([q,q*3]),np.stack([d,d*7])
    np.testing.assert_allclose(E.standardize(a,b),q/np.sqrt(d))
    np.testing.assert_array_equal(E.standardize(a,b),E.standardize(a[::-1],b[::-1]))
    with pytest.raises(ValueError):
        E.standardize(a,b*0)


def test_poisoned_excluded_inputs_and_signed_prediction():
    e = np.array([True,False,False,True])
    x = np.array([1.,2.,3.,4.])
    rng = np.random.default_rng(402)
    for replacement in (0.,np.nan,1.e20,rng.normal(size=2)):
        modified = x.copy()
        modified[~e] = replacement
        np.testing.assert_array_equal(E.visible(modified,e),E.visible(x,e))
    t = np.eye(2)
    cov = np.array([[2.,1.],[1.,3.]])
    v = np.array([1.,-2.])
    np.testing.assert_allclose(E.project(t,cov,-v)[0],-E.project(t,cov,v)[0])
    np.testing.assert_array_equal(E.project(t,cov,v-v)[0],np.zeros(2))


def test_warning_ties_and_rank():
    from scripts import s3_arc_exterior_warning_report as R
    for v in ([0.,-1.],[1.,1.],[-2.,-1.]):
        assert R.flag(np.array(v)) is None
    assert R.flag(np.array([0.,1.]))==1
    x = np.array([1.,1.,2.])
    assert R.concordance(x,x)==pytest.approx(2/3)
    assert R.concordance(x,-x)==pytest.approx(-2/3)
    assert R.concordance(x,x*0)==0
    with pytest.raises(ValueError):
        R.flag(np.array([np.nan,1.]))


def test_screen_vetoes_warning_on_nearest_or_winner():
    from scripts import s3_arc_exterior_warning_report as R
    safe = dict(hit=False,veto=False,rise=False)
    def row(peaks,flag,inj=safe):
        return dict(control={'a':dict(peaks=peaks,flag=flag,smooth_tau=.2,total_tau=.4)},
                    injected={'a':inj})
    assert R.screen([row([1],1),row([],None)],'a')[1]
    for key in safe:
        assert not R.screen([row([1],1,dict(safe,**{key:True}))],'a')[1]
    for bad in (row([1],0),row([1,2],1),row([],0)):
        assert not R.screen([row([1],1),bad],'a')[1]


def test_profile_audit_rejects_a_broken_tie_even_with_same_sort_order():
    from scripts.s3_arc_exterior_warning_check import check_profile
    def pair(change):
        return [dict(scores=[1.,1.+change],terms=[[0.,0.]]*3+[[-1.,-1.]])]*2
    assert check_profile(pair(0),pair(0))==2
    with pytest.raises(ValueError,match='ties'):
        check_profile(pair(1.e-9),pair(0))
