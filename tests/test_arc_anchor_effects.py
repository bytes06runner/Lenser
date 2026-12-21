import numpy as np
import pytest

from scripts import s3_arc_anchor_effects as A


def example(seed):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(7,3))
    x[:,:2] = np.arange(14).reshape(7,2)
    c = rng.normal(size=(3,3))
    return dict(cols=np.column_stack((x.sum(axis=1),x)), e=np.arange(7)<3, h=np.arange(7)>3,
                grid=np.arange(8).reshape(4,2), shot=np.arange(1.,8.),
                O=rng.normal(size=(3,3)), T=rng.normal(size=(7,4)), C=np.eye(3)+c@c.T)


def test_common_noise_and_explicit_pixel_operator():
    a,b = example(42),example(63)
    r = A.cross(a,b)
    mu = (a['cols'][:,0]+b['cols'][:,0])/2
    weights = {}
    for key in A.ARMS:
        op,c,t = [(a if u=='A' else b)[f] for u,f in zip(key,A.FACTORS)]
        m = np.eye(7)[a['h']]-op@np.eye(7)[a['e']]
        w = m.T@np.linalg.inv(c)@m@t
        weights[key] = w
        np.testing.assert_allclose(r['arms'][key]['scores'],np.diag(w.T@(mu[:,None]-.5*t)))
    delta = weights['BBB']-weights['AAA']
    np.testing.assert_allclose(A.H.M.R.unpack(r['delta'],4),delta.T@np.diag(a['shot']/2)@delta)


def test_equal_fits_same_mean_and_mismatched_inputs():
    a,b = example(28),example(30)
    b.update({k:a[k] for k in A.FACTORS})
    r = A.cross(a,b)
    np.testing.assert_array_equal(r['delta'],np.zeros(10))
    assert r['arms']['AAA']==r['arms']['BBB']
    for k in ('grid','e','h','shot','cols'):
        with pytest.raises(AssertionError):
            A.common(a,dict(b,**{k:b[k][::-1]}))


def test_interaction_allocation_and_shared_offset():
    from scripts import s3_arc_anchor_effects_report as R
    v = np.arange(5.)
    scores = {}
    for key in A.ARMS:
        o,c,t = [int(k=='B') for k in key]
        scores[key] = 10*o+(2*o+6*o*c+3*o*c*t-2*t)*v
    np.testing.assert_allclose(R.allocation(scores),[10+6*v,4*v,-v])
    np.testing.assert_allclose(R.rms(v),R.rms(v+17))
    np.testing.assert_allclose(R.contrasts(v),[v[i]-v[j] for i in range(5) for j in range(i+1,5)])


def test_ties_stay_unassigned_and_injected_control_rejected():
    from scripts import s3_arc_anchor_effects_report as R
    import copy
    x = dict(scores=[0.,0.],terms=np.zeros((4,2)).tolist())
    z = dict(arms={k:copy.deepcopy(x) for k in A.ARMS},delta=[0.,0.,0.])
    assert R.summarize(z,np.arange(2),0,.5,False)['gap'] is None
    z['arms']['AAA']['terms'][1][0] = 1.
    z['arms']['AAA']['scores'][0] = 1.
    with pytest.raises(AssertionError):
        R.summarize(z,np.arange(2),0,.5,False)


def test_context_dependent_switch_and_reverse_anchor_effect():
    from scripts import s3_arc_anchor_effects_report as R
    scores = {k:float(k[1]=='B')*(1 if k[0]=='A' else -1) for k in A.ARMS}
    assert R.marginals(scores,1)==[1.,1.,-1.,-1.]
    np.testing.assert_allclose(R.allocation({k:np.array([v]) for k,v in scores.items()})[:,0],[-1.,0.,0.])
