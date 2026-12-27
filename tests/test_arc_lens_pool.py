import numpy as np
import pytest

from scripts import s3_arc_lens_pool as M


def test_pool_before_solving_and_exposure_order():
    a,b = np.diag([1.,3.]),np.diag([7.,1.])
    k = M.pool([a,b,a,b])
    np.testing.assert_array_equal(k,np.diag([4.,2.]))
    np.testing.assert_array_equal(M.pool([b,b,a,a]),k)
    x = np.array([4.,2.])
    t = np.eye(2)
    raw,en = M.score(x,np.zeros(2),t,k)
    np.testing.assert_allclose(raw,[1.,1.])
    np.testing.assert_allclose(en,[.25,.5])
    assert not np.allclose(raw,(np.linalg.solve(a,x)+np.linalg.solve(b,x))/2)


def test_bad_covar_or_template():
    k = np.eye(2)
    with pytest.raises(np.linalg.LinAlgError):
        M.pool([k,-.1*k])
    with pytest.raises(ValueError):
        M.pool([k,np.array([[1.,0.],[.1,1.]])])
    with pytest.raises(ValueError):
        M.score(np.ones(2),np.zeros(2),np.zeros((2,1)),k)


def test_changing_truth_split_leaves_observed_score_unchanged():
    x = np.array([4.,5.])
    def record(signal):
        held = np.column_stack([x,x-signal,signal])
        return M.measured(x,held,np.ones(2),np.eye(2),np.eye(2))
    a,b = record(x),record(x/2)
    assert a['observed']==b['observed'] and a['energy']==b['energy']
    assert a['q']!=b['q']



def test_pool_all_permutations():
    from itertools import permutations
    mats = [np.array([[1.+i,.2],[.2,1.+i*i]]) for i in range(4)]
    for order in permutations(mats):
        np.testing.assert_allclose(M.pool(order),np.mean(mats,axis=0))


def test_trust_observation_and_check_parts():
    from scripts import s3_arc_lens_pool_report as B
    cells = [dict(observed=[2.,0.],energy=[1.,1.],q=[[3.,1.],[-1.,-1.],[0.,0.]]),
             dict(observed=[4.,2.],energy=[7.,1.],q=[[3.,1.],[1.,1.],[0.,0.]])]
    full,parts = B.normalize(cells)
    np.testing.assert_allclose(full,[1.5,1.])
    np.testing.assert_array_equal(parts[0],0.)
    cells[0]['observed'][0] += 1
    with pytest.raises(AssertionError):
        B.normalize(cells)


def test_any_failed_requirement_prevents_promotion():
    from scripts import s3_arc_lens_pool_report as B
    native = dict(near=False,region=True,clear=False,peak=1.,direct=3.,lift=1.)
    new = dict(native,near=True,clear=True)
    d = dict(Native=native,Pool=new)
    def screen(alt=d,checks=(True,True)):
        return all(B.gates([[d,alt]],[d,alt],[d,alt],checks).values())
    assert screen()
    assert not screen(checks=(True,False))
    for change in [dict(region=False),dict(clear=False),dict(peak=1.1),dict(direct=2.),dict(lift=.95)]:
        assert not screen(dict(Native=native,Pool=dict(new,**change)))
    other = dict(Native=native,Pool=dict(new,peak=2.))
    assert not all(B.gates([[d,d]],[d,d],[d,d,other],[True]).values())


def test_nearest_clearance_and_reopening():
    from scripts import s3_arc_lens_pool_report as B
    r = dict(j=0,d=np.arange(3.),inside=np.array([True,False,False]))
    def item(z):
        x = np.array(z,float)
        ref = np.array([0.,3.,1.])
        return dict(B.evaluate(r,(x,np.stack([x,0*x])),(ref,None)),j=0)
    a,b = item([3.,2.,0.]),item([4.,1.,3.])
    assert a['near'] and not a['clear'] and b['clear']
    d = B.difference(a,b)
    np.testing.assert_allclose(d[5:],[2.,0.,2.])
    assert d[3]==0.


def test_margin_gate_uses_native_scale():
    from scripts import s3_arc_lens_pool_report as B
    d = dict(Native=dict(gap=1e3),Pool=dict(gap=1e3+1e-5))
    assert not B.improves([dict(galaxy='g')],[[d,d]],[0,0,0,1e-5])
