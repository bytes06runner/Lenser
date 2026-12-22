import numpy as np
import pytest

from scripts import s3_arc_lens_repeat_report as L


def test_observed_no_truth_or_labels_needed():
    def entry(v,e):
        return dict(terms=dict(joint=dict(observed=v, energy=e)))
    pair = [entry([2,-4],[1,7]),entry([6,2],[7,1])]
    np.testing.assert_allclose(L.observed(pair,'joint'),[2,-.5])
    pair[0]['terms']['joint']['q'] = np.nan
    np.testing.assert_allclose(L.observed(pair[::-1],'joint'),[2,-.5])
    pair[0]['terms']['joint']['energy'][0] = 0
    with pytest.raises(ValueError):
        L.observed(pair,'joint')


def test_opposite_change_only_and_same_index():
    x = np.array([[[3,0],[2,4]], [[0,7],[5,2]]],float)
    y = L.cross(x)
    np.testing.assert_allclose(y[:,2], [[8,-5],[-1,11]])
    np.testing.assert_array_equal(L.cross(x[::-1]),y[::-1])
    z = dict(scores=y, smooth=y.copy(), leaders=L.select(y))
    assert z['leaders'] == [[0],[1]]
    z['smooth'][0,1,0] = 5
    # Smooth change +2, other total +5 (mean 0), own total -1.
    np.testing.assert_allclose(L.losses(z,0), [2,2,3,1,1,1,6,3,.5,3])
    np.testing.assert_allclose(L.losses(z,1)[:4], [5,6.5,9,0])


def test_average_losses_before_tie_reduction_and_keep_absences():
    y = L.cross(np.array([[[1,1],[2,0]], [[0,-2],[0,-2]]],float))
    z = dict(scores=y, smooth=y, leaders=L.select(y))
    assert z['leaders'] == [[0,1],[]]
    np.testing.assert_allclose(L.losses(z,0)[:4],[1,1,1,0])
    assert L.losses(z,1) is None
    np.testing.assert_allclose(L.losses(z,1,grid=True)[:4],[0,0,1,0])


def test_coverage_and_hierarchical_weights():
    assert L.aggregate([('a',[None,None])]) == (None,'0/2','0/1',False)
    v = L.aggregate([('a',[1,3]),('a',[6,None]),('b',[10,None])])
    assert v == (7,'4/6','2/2',True)
    assert L.aggregate([('a',[1,None]),('b',[None,None])]) == (1,'1/4','1/2',False)


@pytest.mark.parametrize('bad',[np.zeros((1,2,3)),np.zeros((2,2,1)),np.full((2,2,2),np.inf)])
def test_invalid_maps(bad):
    with pytest.raises(ValueError):
        L.cross(bad)


def test_nearest_gap_distinct_from_regional(monkeypatch):
    r = dict(j=0, d=np.array([.1,.2,.5]), inside=np.array([True,True,False]))
    x = L.cross(np.array([[[1.,4.,-2.],[1.,4.,-2.]]]*2))
    f = dict(scores=x, direct=x)
    c = dict(scores=x*0, direct=x*0)
    monkeypatch.setattr(L.A,'assess',lambda *args: dict(direct=1.,paired=1.,gap=-3.,control=0.))
    for v in L.safety(r,dict(Control=c,Injection=f),0):
        assert v['gap']==-3 and v['win'] and not v['nearest']


def test_safety_conjunction_and_strict_improvement():
    base = dict(paired=.5,direct=.2,win=True,control=1.,nearest=False)
    improved = dict(base,nearest=True)
    assert L.protected([(base,None,improved)])
    assert not L.protected([(base,None,base)])
    for change in [dict(paired=.4),dict(direct=.1),dict(control=1.1),dict(win=False)]:
        assert not L.protected([(base,None,improved),(base,None,dict(base,**change))])


def test_single_uses_individual_energies_and_refuses_reused_noise():
    from scripts import s3_arc_lens_single_report as S

    def exposure(key, e):
        def t(x):
            return dict(observed=x,energy=e,q=[x,[0,0],[0,0]])
        return dict(normals=key,terms=dict(joint=t([2,4]),signed=t([1,6])))
    a,b = exposure('a',[1,16]),exposure('b',[4,1])
    z = S.single(a,b)
    assert z['leaders']==[[0],[1]]
    np.testing.assert_allclose(z['scores'][:,2],[[1.5,3],[0,4.5]])
    with pytest.raises(ValueError):
        S.single(a,a)
