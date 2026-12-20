import numpy as np
import pytest
from scripts.s3_arc_common_mode import location


def example():
    rng = np.random.default_rng(31)
    a = rng.normal(size=(11,11))
    parts = rng.normal(size=(11,3))
    return a@a.T+np.eye(len(a)),np.arange(len(a))%3==1,parts,rng.normal(size=(11,5))


def test_direct_profile_in_original_coordinates_and_replay():
    cov,mask,parts,t = example()
    y = parts.sum(1)
    maps,diagnose = location(cov,mask,y,t)
    before = maps['profile']['scores'].copy()
    diagnose(parts)
    assert before==maps['profile']['scores']
    w = np.linalg.inv(cov)
    # In original coordinates the nuisance equals the mean minus
    # the linear prediction from its target, with zero target entries.
    v = t.mean(1)
    v -= cov[:,mask]@np.linalg.solve(cov[np.ix_(mask,mask)],v[mask])
    def cost(r):
        a = (v@w@r)/(v@w@v)
        return (r-a*v)@w@(r-a*v)
    np.testing.assert_allclose(before,[(cost(y)-cost(y-b))/2 for b in t.T])
    for k,s in [('wide_cubic',np.ones_like(mask)),('cubic',mask)]:
        q = np.linalg.inv(cov[np.ix_(s,s)])
        np.testing.assert_allclose(maps[k]['scores'],[(y[s]-.5*b[s])@q@b[s] for b in t.T])
    shifted,_ = location(cov,mask,y+9*v,t)
    np.testing.assert_allclose(shifted['profile']['scores'],before)
    assert not np.allclose(shifted['wide_cubic']['scores'],maps['wide_cubic']['scores'])


def test_no_conditional_difference_and_invalid_partitions():
    cov,mask,parts,t = example()
    y = parts.sum(1)
    t[~mask] = 1.
    maps,_ = location(np.eye(len(y)),mask,y,t)
    np.testing.assert_allclose(maps['profile']['scores'],maps['cubic']['scores'])
    with pytest.raises(ValueError,match='common mode'):
        location(cov,mask,y,np.zeros_like(t))
    with pytest.raises(ValueError,match='partition'):
        location(cov,~np.zeros_like(mask),y,t)


def test_report_rejects_bad_nested_energy_and_missing_term():
    from scripts.s3_arc_common_mode_report import attach
    cov,mask,parts,t = example()
    maps,diagnose = location(cov,mask,parts.sum(1),t)
    diagnose(parts)
    ref = dict(maps=maps,wide=parts[:,1]@np.linalg.solve(cov,parts[:,1]))
    q = maps['profile']
    assert attach(ref,q,t.shape[1])['maps']['profile']==q
    with pytest.raises(ValueError,match='power'):
        attach(ref,dict(q,energy=np.add(q['energy'],100.),scores=np.subtract(q['scores'],50.)),t.shape[1])
    with pytest.raises(ValueError,match='invalid'):
        attach(ref,dict(q,terms=q['terms'][1:]),t.shape[1])
