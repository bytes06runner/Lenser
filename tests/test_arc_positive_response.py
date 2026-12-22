import numpy as np
import pytest
from scipy import sparse
from scipy.optimize import nnls
from lenser.arc_positive_response import active, Source


def test_solver():
    rng = np.random.default_rng(57)
    for _ in range(15):
        m = rng.normal(size=(20,9))
        y = rng.normal(size=20)
        x,_ = active(sparse.csc_matrix(m.T@m),m.T@y,np.ones(9))
        np.testing.assert_allclose(x,nnls(m,y)[0],atol=1e-10)


def test_scale_and_kink():
    e = np.array([True, True, False])
    design = sparse.csr_matrix([[1.,0.],[0.,1.],[.2,.8]])
    g = sparse.csr_matrix([[-1.,1.]])
    state = dict(peak=2., design=design, gradient=g, prior=g.T@g, data=np.array([2.,-2.,np.nan]),
                 coeff=np.array([1.6,0.]), var=np.ones(3))
    src = Source(state,e,~e)
    step = np.array([0.,3.])
    diff,x,rhs,d = src.perturb(step)
    assert d['changed']==1
    np.testing.assert_allclose(x,nnls(src.matrix.toarray(),rhs)[0])
    assert not np.allclose(diff, -src.perturb(-step)[0])
    with pytest.raises(ValueError):
        Source(state,e,e)


def test_qr_and_reused_factor():
    from lenser.bounded_profile import qr_gap
    from scripts import s3_arc_positive_response as D
    e = np.array([True, True, False])
    design = sparse.csr_matrix([[1.,0.],[0.,1.],[.2,.8]])
    g = sparse.csr_matrix([[-1.,1.]])
    state = dict(peak=2., design=design, gradient=g, prior=g.T@g, data=np.array([2.,-2.,np.nan]),
                 coeff=np.array([1.6,0.]), var=np.ones(3))
    src = Source(state,e,~e)
    step = np.array([0.,3.])
    for h in D.U.STEPS:
        _,x,rhs,d = src.perturb(h*step)
        qr = qr_gap(src.matrix,rhs[:,None],np.zeros(2),np.full(2,np.inf),x[:,None])
        assert abs(qr['gaps'][0]-d['gap']) < 1e-15
        np.testing.assert_allclose(x,nnls(src.matrix.toarray(),rhs)[0],atol=1e-10)
    op = src.H@np.linalg.solve(src.K.toarray(),src.E.T.toarray())
    full = D.physical(src,np.eye(1),np.r_[step,1.],e,~e,op,op)
    assert full['terms']['signed']==full['terms']['joint']
    assert full['terms']['positive']!=full['terms']['signed']


def test_pooled_norm_and_alignment():
    from scripts import s3_arc_positive_response_report as report
    def probe(a, b, c):
        return dict(raw=a,terms={k:[b,c] for k in report.F.METHODS},
                    diagnostics={'steps':[[0,0,0,0,0,1.e-12]]})
    p = [probe(3,4,-2),probe(4,3,1)]
    for order in (p,p[::-1]):
        result = report.physical(order)
        np.testing.assert_allclose(result['positive'],[1.,-2/25])
    with pytest.raises(ValueError):
        report.physical([probe(2,1,2)])


def test_stability_checks_ties_positivity_and_rivals():
    from scripts.s3_arc_positive_response_report import stable
    err = np.array([0.1,0.2])
    assert stable(np.array([-2.,-1.]),err)
    assert not stable(np.array([-2.,-0.1]),err)
    assert not stable(np.array([0.05,-2.]),err)
    assert not stable(np.array([2.,2.]),err)
    assert not stable(np.array([2.,2.29]),err)
    assert stable(np.array([2.,2.31]),err)


def test_score_error_under_template_perturbations():
    from scripts.s3_arc_positive_response_report import score
    rng = np.random.default_rng(411)
    data = rng.normal(size=(2,5))
    t = rng.normal(size=(2,5,3))
    dt = rng.normal(size=t.shape)*.001
    def pair(temps,errors):
        result = []
        for y,x,v in zip(data,temps,errors,strict=True):
            q = y@x
            terms = dict(energy=(x*x).sum(axis=0),observed=q,q=[q,q*0,q*0])
            result.append(dict(terms={'positive':terms},observed_norm=np.linalg.norm(y),
                diagnostics=[{'steps':[[0,0,0,0,0,z]]} for z in np.linalg.norm(v,axis=0)]))
        return result
    z,_,bounds = score(pair(t,dt),'positive')
    alt = score(pair(t+dt,dt),'positive')[0]
    assert (abs(z-alt)<bounds).all()
    with pytest.raises(ValueError,match='denominator|normalization'):
        score(pair(t,t*2),'positive')
