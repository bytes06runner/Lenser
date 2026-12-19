import numpy as np
from scripts import s3_arc_shape as H
from test_s3_positive import fixture


def test_split_deflections_add_and_recover_host_in_span():
    rng,m,_ = fixture()
    m.cfg = dict(m.cfg,annulus_arcsec=[.2,.6])
    f = m.f
    v = rng.normal(size=9)
    host = np.stack([f.dx[:,2:]@v,f.dy[:,2:]@v])
    angular = rng.normal(size=host.shape)
    coeff,delta = H.split(f,m,host,angular)
    np.testing.assert_allclose(coeff[:,0],v,atol=1.e-12)
    np.testing.assert_allclose(delta[0],0.,atol=1.e-12)
    u,w,b = H.L.projected(f,*(host+angular),m)
    np.testing.assert_allclose(coeff.sum(1),b,atol=1.e-12)
    np.testing.assert_allclose(host+angular-delta.sum(0),[u,w],atol=1.e-12)


def test_angular_response_against_independent_potential_differences():
    from lenser.arc_modes import angular_columns
    from lenser.arc_isolate import fitted_rays
    from lenser.source_grid import hats
    from lenstronomy.LensModel.Profiles.multipole import Multipole
    rng,m,x = fixture()
    f = m.f
    w = rng.uniform(.5,1.,f.n**2)
    z = x[13:]
    modes = [5,6]
    a = angular_columns(f,m.blur,x,z,m.n,m.step,w,modes)
    u,v = fitted_rays(f,x)
    for j,order in enumerate(modes):
        for k,phi in enumerate([0.,np.pi/(2*order)]):
            def psi(dx,dy):
                return Multipole().function(f.x+dx,f.y+dy,order,1.,phi)
            eps = 1.e-7
            dx = (psi(eps,0)-psi(-eps,0))/(2*eps)
            dy = (psi(0,eps)-psi(0,-eps))/(2*eps)
            def render(b):
                return w*(m.blur@hats(u-b*dx,v-b*dy,m.n,m.step)@z)
            np.testing.assert_allclose(a[:,2*j+k],(render(eps)-render(-eps))/(2*eps),atol=1.e-7)


def test_added_span_matches_direct_residual_cost_and_energy():
    from lenser.arc_modes import rank_maps
    import pytest
    rng = np.random.default_rng(67)
    r = rng.normal(size=30)
    t = rng.normal(size=(30,8))
    j = rng.normal(size=(30,9))
    values = rank_maps(r,t,j[:,:5],j[:,5:])
    for k,b in [('original',j[:,:5]),('expanded',j)]:
        def cost(v):
            return np.linalg.norm(v-b@np.linalg.lstsq(b,v,rcond=None)[0])**2/2
        np.testing.assert_allclose(values[k],[cost(r)-cost(r-q) for q in t.T])
    assert max(values['fraction'])<=1
    with pytest.raises(ValueError):
        rank_maps(r,t,j,j[:,0:1])


def test_overlap_rejected_by_stamp_and_id():
    import pytest
    from scripts.s3_arc_modes import check_stamps,distinct
    from lenser.hashing import LeakageError
    with pytest.raises(LeakageError):
        check_stamps(dict(cal=['a'],eval=['a']))
    with pytest.raises(LeakageError):
        distinct(dict(cal=[dict(id=[1],galaxy=2,images=['a'])],
                      eval=[dict(id=[3],galaxy=2,images=['b'])]))


def test_separate_strict_calibrations_and_failure_retention(monkeypatch):
    from scripts import s3_arc_modes as M
    rows = [dict(fits=[dict(original=[-1,i],expanded=[-i,0])]) for i in [1,1,1,3]]
    cuts = M.cuts(rows,dict(cal_groups=4,calibration_flags=1))
    assert cuts==dict(original=1,expanded=0)
    def fail(row):
        raise ValueError('fit error')
    monkeypatch.setattr(M,'measure',fail)
    assert M.guarded(dict(galaxy=2))==dict(galaxy=2,failure='ValueError',reason='fit error')
