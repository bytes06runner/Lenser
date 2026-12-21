import numpy as np
import pytest
from scripts import s3_arc_source_cubic as C


def test_cubic_gradient_has_correct_sign_scale_and_padding():
    n,step = 7,.23
    coeff = np.random.default_rng(187).normal(size=n*n)
    u = step*np.linspace(-6,6,241)
    v = step*np.cos(u)*2.3
    for x,y in ((u,v),(v,u)):
        for k,d in enumerate(C.negative_gradient(x,y,n,step,coeff)):
            def value(h):
                coords = [x,y]
                coords[k] = coords[k]+h
                return C.arc_spline.sample(*coords,coeff,n,step,3)
            h = step*1.e-5
            np.testing.assert_allclose(d,(value(-h)-value(h))/(2*h),rtol=2e-8,atol=5e-9)
    with pytest.raises(ValueError):
        C.negative_gradient(u,v,n,0,coeff)

def test_cubic_lens_derivative_each_axis_in_detector_counts():
    from types import SimpleNamespace
    from scipy import sparse
    from lenser.positive_refit import PositiveRefit
    rng = np.random.default_rng(398)
    u = rng.uniform(-1.,1.,100)
    v = rng.uniform(-1.,1.,100)
    r = np.hypot(u,v)
    dx,dy = rng.normal(size=(2,len(u),11))*.04
    dx[:,2],dy[:,2] = u/r,v/r
    m = SimpleNamespace(n=7,step=.24,dx=dx,dy=dy,log_r=np.log(r),
                        f=SimpleNamespace(x=u,y=v),joint=SimpleNamespace(r=r),
                        fields=np.zeros((1,2,len(r))),
                        blur=sparse.kron(sparse.eye(25),np.ones((1,4))/4,format='csr'))
    m.rays = lambda x,field: PositiveRefit.rays(m,x,field)
    x = np.zeros(13)
    x[2],x[11] = .55,.11
    coeff = rng.uniform(0.,370.,m.n**2)
    jac,_ = C.derivative(m,x,coeff)
    def render(p):
        a,b = m.rays(p,m.fields[0])[:2]
        return m.blur@C.arc_spline.sample(a,b,coeff,m.n,m.step,3)
    for i,d in enumerate(np.eye(len(x))[:12]):
        h = 1e-6
        fd = (render(x+h*d)-render(x-h*d))/(2*h)
        np.testing.assert_allclose(jac.toarray()[:,i],fd,rtol=1e-6,atol=3e-7)


def test_cancellation_precedes_profiling_with_moving_rival():
    from scripts.s3_arc_source_residuals import separate,contrasts
    m = dict(scores=[-3.,0.,1.],terms=[[-4.,1.,0.],[3.,0.,0.],[-1.,0.,2.],[-1.,-1.,-1.]])
    v = separate([m,m],0)
    assert v['winners']==[[0],[1],[0,2],[2]]
    np.testing.assert_allclose(v['margin'],[2.25,-.25,0.,-1.],atol=1e-12)
    np.testing.assert_allclose(contrasts(v['margin']),[-2.5,-1.,-2.25,-.75,1.5])
    with pytest.raises(ValueError):
        separate([m],0)


def test_joint_feasibility_and_boundary():
    from scripts.s3_arc_source_feasibility import bounds,limit
    gaps = np.array([[.5,.75],[-1.,0.],[0.,-1.]])
    assert limit(gaps)==pytest.approx(.5)
    assert bounds(gaps,'Both')[0]==pytest.approx(.5)
    assert bounds(gaps,'Smooth')[0]==pytest.approx(-.25)
    assert bounds(gaps,'Noise')[0]==pytest.approx(-.5)
    # Each corner loses, yet both terms at half strength win.
    square = np.array([[-.4,.6,-.4,.6],[1.,-1.,0.,0.],[0.,0.,1.,-1.]])
    assert limit(square) is None
    assert bounds(square,'Both')[0]==pytest.approx(.1)
    assert bounds(square,'Smooth')[0]<0
    blocked = np.column_stack((square,[-1.,.2,.3]))
    assert bounds(blocked,'Both')[1].tolist()==[4]


def test_robust_region_and_diagonal():
    from scripts.s3_arc_source_region import inspect
    # Feasible rectangle .1 < u < .4 and .6 < v < .8 excludes the diagonal.
    g = np.array([[-.1,.4,-.6,.8],[1.,-1.,0.,0.],[0.,0.,1.,-1.]])
    value,diag,(poly,size,center) = inspect(g)
    assert value>0 and diag<0
    assert size==pytest.approx(.06) and center[-1]==pytest.approx(.1)
    assert inspect(np.column_stack([g,[-1.,0.,0.]]))[-1] is None
    with pytest.raises(ValueError,match='unresolved'):
        inspect(np.column_stack([g,[0.,0.,0.]]))


def test_two_line_certificate_checks_both_noise_endpoints():
    from scripts.s3_arc_source_region import obstruction
    g = np.array([[-.6,.5],[1.,-1.],[.4,0.]])
    assert obstruction(g) is None
    g[2,0] = -.4
    (i,a),(j,b) = obstruction(g)
    assert i==0 and j==1
    np.testing.assert_allclose(a,[.6,.4])
    np.testing.assert_allclose(b,[.5,0.])
