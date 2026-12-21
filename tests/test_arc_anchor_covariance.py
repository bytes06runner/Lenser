import numpy as np
import pytest

from scripts import s3_arc_anchor_covariance as X


def example(seed):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(6,3))
    q = rng.normal(size=(3,3))
    covs = (np.diag(rng.uniform(1,2,3)),q@q.T,np.outer(q[0],q[0]))
    return dict(O=rng.normal(size=(3,3)),T=rng.normal(size=(6,4)),
                e=np.arange(6)<3,h=np.arange(6)>=3),covs,x


def test_swaps_use_same_residual_and_full_quadratic_penalty():
    a,aa,z = example(11)
    b,bb,_ = example(21)
    mean = z.sum(axis=1)
    x = X.fixed(a,b,mean,z)
    maps,cond,err = X.exchange(x,(aa,bb))
    assert err<1e-10 and min(cond.values())>=1
    for (o,t),cells in maps.items():
        op = (a if o=='A' else b)['O']
        templates = (a if t=='A' else b)['T']
        r = np.column_stack((-op,np.eye(3)))
        for k,v in cells.items():
            cov = sum((aa if u=='A' else bb)[j] for j,u in enumerate(k))
            w = r.T@np.linalg.inv(cov)@r@templates
            np.testing.assert_allclose(v['scores'],np.diag(w.T@(mean[:,None]-.5*templates)))
            np.testing.assert_allclose(v['terms'][:3],z.T@w)


def test_no_weight_change_and_invalid_matrix():
    a,aa,z = example(10)
    x = X.fixed(a,a,z.sum(axis=1),z)
    maps,_,err = X.exchange(x,(aa,aa))
    assert err==0 and all(c==maps['AA'] for c in maps.values())
    with pytest.raises(np.linalg.LinAlgError):
        X.evaluate(x,-np.eye(3))


def test_nested_allocation_reconciles_outer_interactions():
    from scripts import s3_arc_anchor_covariance_report as R
    v = np.arange(4.)
    # M interacts with O and T, S with T, and L with S.
    maps = {}
    for o,t in X.CONTEXTS:
        a,b = int(o=='B'),int(t=='B')
        maps[o+t] = {k:v*(3*a*b*(k[0]=='B')+2*b*(k[1]=='B')+6*(k[1:]== 'BB'))+a-b
                     for k in X.A.ARMS}
    parent = {o+c+t:maps[o+t][c*3] for o,c,t in X.A.ARMS}
    nested,local = R.decompose(maps,parent)
    np.testing.assert_allclose(nested,[v,4*v,3*v])
    np.testing.assert_allclose(local['BB'],[3*v,5*v,3*v])
    parent['BBB'] = parent['BBB']+1
    with pytest.raises(AssertionError):
        R.decompose(maps,parent)


def test_regional_winners_change_and_empty_regions_are_undefined():
    from scripts import s3_arc_anchor_covariance_report as R
    def arm(v):
        x = np.array(v,dtype=float)
        return dict(scores=x,terms=np.stack([x+.5,np.zeros(4),np.zeros(4),np.full(4,-.5)]))
    cells = {k:arm([4,1,2,0] if k[1]=='A' else [0,5,1,6]) for k in X.A.ARMS}
    row = dict(maps={ot:cells for ot in X.CONTEXTS},conditions={'AAA':1.},inverse_error=0.)
    parent = dict(arms=cells)
    result = R.analyze(row,parent,np.arange(4),0,1.,True)
    # Both regional maxima move. Best-inside minus best-outside goes from 2 to -1.
    np.testing.assert_allclose(result['region'],[0.,-3.,0.])
    assert result['gap'][:2]==(0,3)
    assert R.analyze(row,parent,np.arange(4),0,4.,True)['region'] is None
    assert R.analyze(row,parent,np.arange(4)+3,0,1.,True)['region'] is None
    np.testing.assert_allclose(R.analyze(row,parent,np.arange(4),0,1.,False)['peak'],[0.,2.,0.])
