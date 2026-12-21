import numpy as np
import pytest
from scipy import sparse
from scripts import s3_arc_source_design as Y


def test_peak_and_variance_are_distinct():
    design = sparse.csr_matrix([[1., 0], [0, 1], [.3, .7], [1, 0]])
    prior = sparse.csc_matrix([[1., -1], [-1, 1.]])
    e = np.arange(4)<2
    v = np.array([3., .5])
    for p in (1., 4.):
        s, err = Y.conditional(p*design, prior, e, ~e, v, p)
        h = design[~e].toarray()
        expected = h@np.linalg.inv(prior.toarray()/p**2 + np.diag(1/v))@h.T
        np.testing.assert_allclose(s, expected)
        assert err < 1e-9
    with pytest.raises(ValueError):
        Y.conditional(design, prior, e, e, v, 1)
    with pytest.raises(ValueError):
        Y.conditional(design, prior, e, ~e, -v, 1)
    with pytest.raises(AssertionError):
        Y.check_matrix(design, design[[1,0,2,3]])


def test_outer_probabilities_interactions_and_null_factors():
    from scripts import s3_arc_source_design_report as R
    def table(fn):
        return {ot:{c: np.array([fn(*[int(k=='B') for k in ot+c]), 0.])
                    for c in Y.CODES} for ot in Y.X.CONTEXTS}
    # Endpoints in both nested contexts receive mass 1/3. The product term
    # is shared between design and W, then between geometry and peak.
    v = table(lambda o,t,m,g,p,w,l:o*t*m*l*g*p*w)
    expected = np.array([1/9,0.])
    for follow, value in [(False,1/18),(True,1/36)]:
        result, _, orders = R.verify(v, expected, follow)
        np.testing.assert_allclose(result[:,0], [value,value])
        np.testing.assert_allclose(orders[0][0],0)
        np.testing.assert_allclose(orders[1][1],0)
    for v,expected in [(table(lambda o,t,m,g,p,w,l:g), [1,0]),
                       (table(lambda o,t,m,g,p,w,l:p), [0,1]),
                       (table(lambda o,t,m,g,p,w,l:w), [0,0])]:
        effects = R.verify(v,np.array([1.,0]),True)[0]
        np.testing.assert_allclose(effects[:,0],expected)


def test_common_precision_scale():
    x = sparse.csr_matrix([[1.,0.],[0.,1.],[.2,.8]])
    e = np.array([True,True,False])
    p = sparse.eye(2)
    v = np.array([7.,3.])
    base, _ = Y.conditional(x,p,e,~e,v,2.)
    new, _ = Y.conditional(x,p*3,e,~e,v/3,2.)
    np.testing.assert_allclose(new,base/3)


def test_split_requires_design_lead_without_ties():
    from scripts import s3_arc_source_design_report as R
    def row(x,y):
        return ('site',True,'Injected',dict(effect=np.array([[0,x],[0,y]],dtype=float)))
    assert not R.eligible([])
    assert R.eligible([row(2,1)])
    assert not R.eligible([row(2,1),row(1,1)])
    assert not R.eligible([row(2,1),row(1,2)])


def test_scalar_maximum_closure():
    from scripts import s3_arc_source_design_report as R
    cells = {ot:{c:np.float64(c[1]=='B') for c in Y.CODES} for ot in Y.X.CONTEXTS}
    for follow in (False,True):
        np.testing.assert_allclose(R.verify(cells,1.,follow)[0], [1.,0.])


def test_peak_precision_interactions_and_reversals():
    from scripts import s3_arc_source_interactions as I
    v = np.array([1.,-1.,3.,5.])
    mean, effects = I.factorial(v)
    assert mean == 2
    np.testing.assert_array_equal(effects,[2.,6.,-2.,2.,4.])
    inner_only = np.broadcast_to(v,(4,4,4))
    assert I.summary(inner_only)[:3] == ['reversal','+','16/16']
    assert I.summary(inner_only.T)[:3] == ['+','reversal','0/16']
    assert I.direction(np.array([0.,1.])) == 'tie'
    assert I.summary(None) == ['N/A']*5


def test_reversal_edges_and_conditional_interaction():
    from scripts import s3_arc_source_outer as U
    for i in range(4):
        z = np.array([2*x[i]-1 for x in U.CELLS],dtype=float).reshape(4,4)
        rms,flips,ties = U.inspect(z)
        np.testing.assert_allclose(rms,np.eye(4)[i]*2)
        assert flips[i]=='8/8' and flips.count('0/8')==3
        assert ties==['0/8']*4
        assert U.inspect(z+1)[2][i]=='8/8'
    both = np.array([(2*x[2]-1)*(2*x[3]-1) for x in U.CELLS]).reshape(4,4)
    np.testing.assert_allclose(U.inspect(both)[0],[0,0,2,2])
    np.testing.assert_allclose(U.inspect(np.stack([both,-both],axis=-1))[0],[0,0,2,2])
