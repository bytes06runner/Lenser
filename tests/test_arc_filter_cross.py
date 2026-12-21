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
