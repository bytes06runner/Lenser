import numpy as np
import pytest

from scripts import s3_arc_filter_cross as C


def bank(raw, lower):
    return dict(raw=raw, lower=lower, templates=np.linalg.solve(lower, raw), cov=lower@lower.T)


def test_correlated_cross_matches_independent_projection_and_keeps_zero():
    rng = np.random.default_rng(144)
    states = []
    for _ in range(2):
        raw = rng.normal(size=(6,5))
        raw[:,2] = raw[:,0]
        states.append(bank(raw,np.eye(6)+.2*np.tril(rng.normal(size=(6,6)))))
    r = rng.normal(size=(len(C.S.ARMS),6))
    q = C.crossed(states,r)
    expected = []
    for b in states:
        for c in states:
            solve = np.linalg.lstsq(c['cov'],b['raw'],rcond=None)[0]
            v = r @ solve
            expected.append(v[:,1:]-v[:,:1])
    np.testing.assert_allclose(q,expected,atol=1e-12)
    assert np.all(q[:,:,1] == 0.)
    ref = dict(banks=[expected[0],expected[-1]])
    effects = C.validate(q,ref)
    np.testing.assert_allclose(effects[3],(q[0]-q[1]-q[2]+q[3])/4,atol=1e-12)
    with pytest.raises(AssertionError):
        C.validate(q[::-1],ref)
    states[0]['raw'][1,1] += 1
    with pytest.raises(AssertionError):
        C.crossed(states,r)


@pytest.mark.parametrize('change,index',[('pattern',1),('weight',2)])
def test_single_change_only_moves_the_intended_contrast(change,index):
    raw = np.array([[1.,2.,3.],[0.,-1.,1.]])
    lower = np.array([[1.,0.],[.5,2.]])
    a = bank(raw,lower)
    b = bank(2*raw,lower) if change=='pattern' else bank(raw,lower*2)
    cells = C.crossed([a,b],np.ones((len(C.S.ARMS),2)))
    effects = C.validate(cells,dict(banks=cells[[0,3]]))
    assert np.linalg.norm(effects[index])>0
    np.testing.assert_allclose(effects[[3-index,3]],0,atol=1e-15)


@pytest.mark.parametrize('signs,expected', [
    ([1,1,-1,-1],'pattern'), ([-1,1,-1,1],'weights'),
    ([1,-1,-1,-1],'mixed'), ([-1,0,-1,1],'mixed'),
    ([0,-1,-1,1],'tie'), ([-1,1,1,-1],'same')])
def test_swap_paths_require_strict_agreement(signs,expected):
    from scripts.s3_arc_filter_cross_report import reversal
    base = np.ones(4)
    assert reversal(base,base+np.asarray(signs)) == expected
    assert reversal(base,base-np.asarray(signs)) == expected
    assert reversal(base,base+np.asarray(signs)*np.finfo(float).eps) == 'tie'


def test_energy_change_can_be_negative_with_nonzero_change_energy():
    from scripts.s3_arc_filter_cross_report import measure
    q = np.zeros((4,len(C.S.ARMS),3))
    q[:,C.S.ARMS.index('padded')] = 2
    q[:,C.S.ARMS.index('rays')] = -1
    effects,energy = measure(q,dict(banks=q[[0,3]]))
    np.testing.assert_allclose(energy[1]-energy[0],-3)
    np.testing.assert_allclose(effects[4],[9,0,0,0])


def test_aggregate_before_explaining_reversals_and_keep_anchors():
    from scripts.s3_arc_filter_cross_report import group, verdict, leader, tally, ROWS
    sites = {}
    for a in ('A','B'):
        for d,magnitude in enumerate((1.,1.,-3.)):
            energy = np.full((4,4),5.)
            energy[1] += np.array([1.,1.,-1.,-1.])*magnitude
            energy[2:] += 1.
            sites[4,d,a] = np.zeros((len(ROWS),4)),energy
    galaxies = group(sites)
    assert len(galaxies)==2 and verdict(galaxies)=='pattern'
    assert tally(galaxies)['pattern']==2
    assert galaxies[4,'all','A'][1][1,0]<5
    assert leader([300.,.1,.1,.1])=='tie'
    assert leader([300.,.1,.1,.2])=='interaction'
    sites.pop((4,0,'A'))
    with pytest.raises(ValueError):
        group(sites)


def test_mean_can_reverse_without_any_individual_reversal():
    from scripts.s3_arc_filter_cross_report import group, sensitivity, ROWS
    sites = {}
    for a in ('A','B'):
        for d,shift in enumerate(([-2.,-1.,-2.,-1.],[1.,2.,1.,2.])):
            energy = np.full((4,4),3.)
            energy[1] += shift
            sites[4,d,a] = np.zeros((len(ROWS),4)),energy
    assert list(sensitivity(sites, group(sites))) == [
        (4,a,'rays','weights',2,0,0,0) for a in ('A','B')]
