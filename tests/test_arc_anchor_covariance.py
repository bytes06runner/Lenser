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
