import numpy as np
import pytest
from scipy import sparse
from scripts import s3_arc_supply as S


def test_coordinate_origins_and_surface_brightness_scale():
    u,v = np.array([.4,-.5]),np.array([.1,1.2])
    blur = sparse.csr_matrix([[.25,.75]])
    for origin in [(.1,.2),(-.3,.6)]:
        y = S.continuous((u-origin[0],v-origin[1]),origin,lambda x,y:x+2*y,blur,3.)
        np.testing.assert_allclose(y,3.*(.25*.6+.75*1.9))


def test_padded_overlap_checked_and_hidden_mean_unused():
    rng = np.random.default_rng(31)
    keep = np.arange(16)<10
    held = np.arange(16)>11
    blur = sparse.eye(16,format='csr')
    S.support(blur,keep,held)
    with pytest.raises(ValueError):
        S.support(sparse.csr_matrix(np.ones((16,16))),keep,held)
    d = rng.normal(size=(16,4))
    y = rng.normal(size=16)
    s = dict(mean=np.where(keep,y,np.nan),keep=keep,held=held,
             prior=sparse.eye(4),var=np.ones(16))
    coeff = np.linalg.lstsq(np.vstack([d[keep],np.eye(4)]),np.r_[y[keep],np.zeros(4)],rcond=None)[0]
    np.testing.assert_allclose(S.solve(sparse.csr_matrix(d),s),d[held]@coeff)


def test_signed_interaction_and_independent_bank_projection():
    rng = np.random.default_rng(77)
    mu = rng.normal(size=8)
    sd = rng.uniform(.2,3.,8)
    values = rng.normal(size=(6,8))
    ref = dict(bias=[(mu-values[0])/sd],banks=[])
    states, expected = [],[]
    for _ in range(2):
        lower = np.eye(8)+.05*np.tril(rng.normal(size=(8,8)))
        t = rng.normal(size=(8,5))
        states.append(dict(lower=lower,templates=t))
        z = np.linalg.solve(lower,(mu-values).T).T @ t
        q = z[:,1:]-z[:,:1]
        ref['banks'].append(dict(bias=[q[0]]))
        expected.append(q)
    out = S.contrasts(values,mu,sd,states,ref,0)
    for v,q in zip(out['banks'],expected,strict=True):
        np.testing.assert_allclose(v[:-1],q)
        np.testing.assert_allclose(v[-1],q[1]-q[2]-q[4]+q[5])


def test_consistency_requires_all_metrics_and_both_frames():
    from scripts.s3_arc_supply_report import summarize
    sites = {(g,k):np.ones((2,3,len(S.ARMS))) for g,k in ((1,3),(1,4),(2,8))}
    for v in sites.values():
        v[...,1] = 2.
    means, route = summarize(sites)
    assert route == 'both'
    sites[2,8][1,2,3] = 2.-np.finfo(float).eps
    assert summarize(sites)[1] == 'light'
    sites[1,3][0,0,4] = 4.
    means, route = summarize(sites)
    assert route == 'neither' and means[1,'all'][0,0,4] == 2.5
    sites[2,8][1,2,3] = 1.
    assert summarize(sites)[1] == 'rays'
    with pytest.raises(ValueError):
        summarize({(1,1):sites[1,3][:1]})
