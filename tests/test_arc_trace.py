import numpy as np
import pytest
from scripts import s3_arc_sector_trace as T


def test_reversed_image_is_not_necessarily_opposite():
    a = np.eye(2)*.5
    b = a[::-1]
    z = np.zeros_like(a)
    rows = T.choices([a,b,a,z])
    assert T.best(rows[0],'reverse')==(0.,1.,1)
    assert T.best(rows[0],'same')==(1.,1.,2)
    assert T.best(rows[0],'any_parity')==(1.,1.,None)
    assert T.best(rows[3],'reverse')==(0.,0.,None)
    with pytest.raises(ValueError):
        T.choices([a,b,z])


def test_mass_preserves_off_grid_loss():
    from scipy.sparse import csr_matrix
    p = csr_matrix([[2.,0.],[0.,0.],[1.,0.]])
    q = csr_matrix([[0.,0.],[0.,1.],[0.,1.]])
    w = np.array([True,True,False])
    np.testing.assert_allclose(T.mass([p,q],w,2.),[[.5,0.],[0.,.25]])


def test_protection_against_independent_constrained_system():
    from lenser import arc_protected as H
    rng = np.random.default_rng(336)
    a = np.arange(12)<5
    b = np.arange(12)>6
    x = rng.normal(size=(len(a),8))
    w = np.eye(len(a))+x@x.T
    v = w+np.ones_like(w)
    t = rng.normal(size=len(a))
    bb = w[np.ix_(b,b)]
    ab = w[np.ix_(a,b)]
    kkt = np.block([[bb,t[b,None]],[t[None,b],np.zeros((1,1))]])
    ans = np.linalg.solve(kkt,np.vstack([ab.T,np.zeros(a.sum())]))[:-1].T
    g = H.gain(w,a,b,t)
    np.testing.assert_allclose(g,ans,atol=1.e-10)
    np.testing.assert_allclose(H.remove(t,a,b,g),t[a])
    op = np.eye(len(a))[a]-g@np.eye(len(a))[b]
    np.testing.assert_allclose(H.propagate(v,a,b,g),op@v@op.T)
    np.testing.assert_allclose(H.gain(w,a,b,np.zeros_like(t)),np.linalg.solve(bb,ab.T).T)
    np.testing.assert_allclose(H.gain(w,a,b,-2*t),g)
    with pytest.raises(ValueError):
        H.gain(w,a,a,t)


def test_no_or_single_informative_donor():
    from lenser import arc_protected as H
    a = np.array([True,False])
    w = np.eye(len(a))+1
    for b in (~a,np.zeros_like(a)):
        g = H.gain(w,a,b,np.ones(len(a)))
        np.testing.assert_allclose(g,0.)
        np.testing.assert_allclose(H.propagate(w,a,b,g),w[np.ix_(a,a)])


def test_joint_is_target_plus_conditional_donor_even_with_correlations():
    from scripts.s3_arc_joint_pixels import joint
    rng = np.random.default_rng(337)
    r = rng.normal(size=10)
    t = rng.normal(size=(10,2))
    x = rng.normal(size=(10,6))
    v = x@x.T+np.eye(10)
    a = np.arange(10)%3==1
    b = np.arange(10)%3==0
    z,_ = joint(v,r,t,a,b)
    g = v[np.ix_(b,a)]@np.linalg.inv(v[np.ix_(a,a)])
    w = v[np.ix_(b,b)]-g@v[np.ix_(a,b)]
    d = t[b]-g@t[a]
    y = r[b]-g@r[a]
    np.testing.assert_allclose(z['increment'],((y[:,None]-.5*d)*np.linalg.solve(w,d)).sum(0))
    base,_ = joint(v,r,t,a,np.zeros_like(a))
    np.testing.assert_allclose(z['scores'],np.add(z['increment'],base['scores']))
    with pytest.raises(ValueError):
        joint(v,r,t,a,a)


def test_fine_disk_symmetric_and_center_first():
    from scripts.s3_arc_fine_disk import offsets,evidence
    p = offsets(.08,.3)
    assert np.linalg.norm(p[0])==0 and np.linalg.norm(p,axis=1).max()<=.3
    points = set(map(tuple,p))
    assert len(points)==len(p) and set(map(tuple,-p))==points
    assert evidence(np.zeros(len(p)))['winner']==0
    v = np.array([-.3,.6,.1])
    assert evidence(v+1000)['mixture']==pytest.approx(np.log(np.exp(v).mean())+1000)
    with pytest.raises(ValueError):
        evidence(np.array([np.nan]))


def test_frozen_interventions_keep_cost_and_rerank():
    from scripts.s3_arc_fine_terms import interventions
    q = dict(terms=[[10.,-3.],[1.,3.],[0.,5.]],energy=[4.,2.])
    v,_ = interventions(q,[9.,4.])
    np.testing.assert_array_equal(v,[[9.,4.],[9.,-1.],[-1.,7.],[-1.,2.]])
    with pytest.raises(AssertionError):
        interventions(q,[9.,5.])


def test_repeat_uses_aligned_scores_before_selection():
    from scripts.s3_arc_fine_repeat import repeat
    grid = np.array([[0.,0.],[1.,0.],[-1.,0.]])
    vals = [[3.,4.,0.],[3.,0.,4.]]
    z = repeat([grid,grid],vals)
    assert z[2]==0 and z[0]==z[-1]==3.
    np.testing.assert_array_equal(z[3],[1,2])
    with pytest.raises(AssertionError):
        repeat([grid,grid[::-1]],vals)


def test_two_way_transfer_rejects_reversals_and_ties():
    from scripts.s3_arc_repeat_transfer import transfer
    a = np.arange(3)
    v = [[0.,3.,1.],[0.,2.,4.]]
    p,h,i,_ = transfer([a,a],v)
    np.testing.assert_array_equal(p,[1,2])
    np.testing.assert_array_equal(h,[2.,1.])
    assert i==1 and transfer([a,a],v[::-1])[2]==i
    assert transfer([a,a],[[0.,3.,1.],[0.,1.,4.]])[2]==0
    assert transfer([a,a],[[0.,3.,1.],[0.,-1.,4.]])[2]==0
    assert transfer([a,a],[[0.,1.,4.],[0.,2.,4.]])[2]==2
    with pytest.raises(AssertionError):
        transfer([a,a[::-1]],v)
