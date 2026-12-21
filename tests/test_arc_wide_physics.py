import numpy as np
import pytest

from scripts import s3_arc_wide_physics as P


def test_constant_and_linear_light_deflection():
    u = np.array([1., -4., 2.])
    v = np.array([-2., 1., 3.])
    blur = np.array([[.7, .3, 0.], [0., .5, .5]])
    fields = [(v, u), (u, v)]
    zero = P.render((u, v), fields, lambda a, b: np.ones_like(a), blur)
    np.testing.assert_array_equal(zero, np.zeros((2, 2)))
    linear = P.render((u, v), fields, lambda a, b: 3*a-2*b, blur)
    np.testing.assert_allclose(linear, blur @ np.column_stack([2*u-3*v, 2*v-3*u]))


def test_propagated_variance_and_packed_moments():
    rng = np.random.default_rng(43)
    x = rng.normal(size=(4, 4))
    cov = x@x.T + np.eye(4)
    op = rng.normal(size=(4, 3))
    e = np.arange(9)<3
    h = np.arange(9)>4
    t = rng.normal(size=(4, 6))
    var = rng.uniform(.5, 3, size=9)
    chol = np.linalg.cholesky(cov)
    n = P.noise_matrix(chol, t, op, e, h, var)
    w = np.linalg.solve(cov, chol@t)
    full = np.eye(9)[h]-op@np.eye(9)[e]
    np.testing.assert_allclose(n, w.T@full@np.diag(var)@full.T@w)
    z = P.statistics(t[:, :3], t, n)
    np.testing.assert_allclose(z['gram'], (t.T@t)[np.tril_indices(6)])
    np.testing.assert_allclose(z['noise'], n[np.tril_indices(6)])
    assert len(P.grid_only(z)['scores']) == 5
    np.testing.assert_allclose(P.grid_only(z)['terms'], t[:, :3].T@t[:, :-1])


def test_reject_bad_matrix_and_data():
    with pytest.raises(AssertionError):
        P.packed(np.array([[0., 1.], [0., 0.]]))
    with pytest.raises(ValueError):
        P.packed(np.array([[np.inf]]))
    with pytest.raises(ValueError):
        P.statistics(np.ones((1, 2)), np.ones((1, 3)))


def test_complete_factorial_and_profile_order():
    assert set(P.CUBE) == {'padded', 'S', 'G', 'P', 'SG', 'SP', 'GP', 'SGP'}
    assert len(set(P.ARMS)) == len(P.ARMS) == 10


def test_factored_gaps_and_marginal_sign_changes():
    from scripts import s3_arc_wide_physics_report as R
    gaps = {k: 5 + 2*('S' in k) - 4*('S' in k and 'P' in k) + 8*(k=='SGP') for k in P.CUBE}
    assert R.effects(gaps) == dict(S=2,G=0,P=0,SG=0,SP=-4,GP=0,SGP=8)
    assert dict(R.marginals(gaps, 'S')) == dict(padded=2, P=-2, G=2, GP=6)
    with pytest.raises(ValueError):
        R.unpack([1.,2.,1.], 2)


def test_center_cannot_enter_peak_or_null_decision():
    from scripts import s3_arc_wide_physics_report as R
    data = np.eye(3)
    t = np.array([[0.,1.,0.],[.5,.25,1.],[0.,0.,0.]])
    m = P.statistics(data,t)
    out = R.summarize(m,0,1,np.array([.2,.4]),.3,1.)
    assert out['observed']['winners']==[1]
    assert out['isolated']['winners']==[0]
    assert out['center'] > 0
    assert out['gap'] > 0


def test_ambiguous_rival_keeps_grid_ranking():
    from scripts import s3_arc_wide_physics_report as R
    data = np.eye(3)
    t = np.array([[0.,0.,0.,0.],[1.,-.2,-.3,1.],[0.,0.,0.,0.]])
    v = R.summarize(P.statistics(data,t),0,None,np.arange(3.),.3,1.)
    assert np.isnan(v['gap'])
    assert v['profiled']['rivals']==[1,2]
    assert v['profiled']['winners']==[0]
