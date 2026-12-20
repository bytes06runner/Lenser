import numpy as np
import pytest
from scipy import sparse
from lenser import arc_neighborhood as N


def test_bank_and_log_mean():
    grid = np.array([[-.1,.3],[.2,.3],[.2,1.]])
    np.testing.assert_array_equal(N.centers(grid,1,.3),[1,0])
    with pytest.raises(ValueError):
        N.centers(grid,0,-.1)
    z = np.array([[1.,-1.],[2.,3.],[4.,-2.]])
    np.testing.assert_allclose(N.combine(z+1000),1000+np.log(np.exp(z).mean(axis=0)))


@pytest.mark.parametrize('partner',[False,True])
def test_joint_singletons_and_permutation(partner):
    rng = np.random.default_rng(322)
    i = np.arange(29)
    e,a,d = i<17,(i>=17)&(i<23),(i>=23)&partner
    src,j = [sparse.csr_matrix(rng.normal(size=(29,k))) for k in (4,2)]
    u,y = rng.normal(size=(2,29))
    args = src,j,sparse.eye(4),u,(e,a,d),y,np.exp(rng.normal(size=29))
    patterns = rng.normal(size=(29,6))
    full = N.evaluate(*args,patterns)
    rev = N.evaluate(*args,patterns[:,[4,5,2,3,0,1]])
    for name,v in full['scores'].items():
        np.testing.assert_allclose(v,rev['scores'][name])
    for k in range(3):
        single = N.evaluate(*args,patterns[:,2*k:2*k+2])
        for name,v in full['per_center'].items():
            np.testing.assert_allclose(v[k],single['scores'][name])


def test_direct_image_density_and_duplicate_center():
    with pytest.raises(ValueError):
        N.centers(np.zeros((2,2)),0,.3)
    rng = np.random.default_rng(322)
    i = np.arange(29)
    e,a,d = i<17,(i>=17)&(i<23),i>=23
    src = sparse.csr_matrix(rng.normal(size=(29,3)))
    j = sparse.csr_matrix(rng.normal(size=(29,1)))
    u,y = rng.normal(size=(2,29))
    v = np.exp(rng.normal(size=29))
    probes = rng.normal(size=(29,6))
    out = N.evaluate(src,j,sparse.eye(3),u,(e,a,d),y,v,probes)
    s = src.toarray()
    gain = s[a]@np.linalg.inv(np.eye(3)+s[e].T/v[e]@s[e]+s[d].T/v[d]@s[d])@s[d].T/v[d]
    obs = np.eye(len(i))
    mat = np.vstack([obs[e],obs[a]-gain@obs[d]])
    costs = []
    for lens in (False,True):
        # Direct constrained GLS in the stacked exterior and donor-adjusted target.
        x = np.column_stack([s,j.toarray(),u]) if lens else np.column_stack([s,j.toarray()])
        p = np.eye(x.shape[1])
        p[3,3] = 0.
        design = mat@x
        weight = np.linalg.inv((mat*v)@mat.T)
        q = weight-weight@design@np.linalg.inv(design.T@weight@design+p)@design.T@weight
        r = mat@(y[:,None]-np.column_stack([np.zeros(len(i)),probes]))
        costs.append(np.sum(r*(q@r),axis=0)*.5+np.linalg.slogdet(design.T@weight@design+p)[1]*.5)
    for k,logp in [('joint_base',-costs[0]),('joint',np.logaddexp(-costs[0],-costs[1]))]:
        np.testing.assert_allclose(out['per_center'][k],(logp[1:]-logp[0]).reshape(-1,2),atol=1.e-9)


def test_no_gain_from_just_decreasing_the_control():
    from scripts.s3_arc_neighborhood_report import review
    def row(k,j,score):
        arm = dict(scores=dict(base=[0.,0.],avg_joint_base=[score,score]),loss=dict(base=0.))
        return dict(group='near' if k else 'repeat',key=[1,k,j,0],arms=dict(base=arm))
    rows = [row(0,0,-1.),row(0,1,0.),row(1,0,-2.),row(1,1,-1.)]
    assert not review(rows,'joint_base')[0]
    rows[-1] = row(1,1,1.)
    assert review(rows,'joint_base')[0]
