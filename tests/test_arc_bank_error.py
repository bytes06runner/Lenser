import numpy as np
import pytest
from lenser.arc_bank_error import predict


def test_constrained_gain_against_kkt_and_hidden_pixels():
    rng = np.random.default_rng(343)
    b = rng.normal(size=(12, 12))
    c = np.eye(len(b)) + b @ b.T
    t = rng.normal(size=(12, 3))
    a = np.arange(len(b)) < 4
    d = ~a
    r = rng.normal(size=len(b))
    pred, gain, rank = predict(c, a, d, t, r)
    system = np.block([[c[np.ix_(d,d)], t[d]], [t[d].T, np.zeros((3,3))]])
    rhs = np.vstack([c[np.ix_(d,a)], np.zeros((3,4))])
    np.testing.assert_allclose(gain, np.linalg.solve(system, rhs)[:d.sum()].T, atol=1e-12)
    assert rank == 3
    r[a] = np.nan
    np.testing.assert_array_equal(predict(c, a, d, t, r)[0], pred)
    delta = t @ rng.normal(size=3)
    np.testing.assert_allclose(predict(c, a, d, t, r+delta)[0], pred, atol=1e-12)
    duplicate = np.column_stack([t, t[:, 0]])
    np.testing.assert_allclose(predict(c, a, d, duplicate, r)[0], pred, atol=1e-12)


def test_no_available_directions_and_overlap():
    t = np.eye(4)
    a = np.arange(4) == 0
    for d in (~a, np.zeros_like(a)):
        pred, _, rank = predict(t, a, d, t, np.ones(4))
        assert rank == d.sum() and not pred.any()
    with pytest.raises(ValueError):
        predict(t, a, a, t, np.ones(4))


def test_operator_mask_and_input_change_close_with_interactions():
    from scripts.s3_arc_bank_split import split
    rng = np.random.default_rng(345)
    coeff = rng.normal(size=(2,2,5,7))
    y, direct, shot = rng.normal(size=(3,7))
    cross = (coeff @ np.stack([y,y+direct+shot]).T).swapaxes(2,3)
    avg = (coeff[0,0]+coeff[1,1])/2
    result = split(cross,avg@direct,avg@shot)
    mid = y+(direct+shot)/2
    np.testing.assert_allclose(result["fit"], (coeff[1]-coeff[0]).mean(0)@mid)
    np.testing.assert_allclose(result["mask"], (coeff[:,1]-coeff[:,0]).mean(0)@mid)
    with pytest.raises(AssertionError):
        split(cross,avg@direct,np.zeros(len(avg)))


def test_average_order_splits_fully_interacting_change():
    from scripts.s3_arc_bank_factors import attribute
    # Each switch is necessary. Each is last in the same number of orders.
    zero = (np.zeros((1,1)),np.zeros((1,1)),np.zeros(1))
    one = (np.ones((1,1)),np.ones((1,1)),np.ones(1))
    np.testing.assert_allclose(attribute([zero,one]), np.full((3,1),1/3))
    np.testing.assert_allclose(attribute([one,zero]), np.full((3,1),-1/3))


def test_gain_split_recovers_permutation_average_and_dummy_inputs():
    from scripts.s3_arc_gain_inputs import decompose, F
    rng = np.random.default_rng(348)
    f = rng.normal(size=(2,3,6))
    g = rng.normal(size=(2,2,6,5))
    r = rng.normal(size=(2,5))
    original = F.attribute([(f[j],g[j,j],r[j]) for j in range(2)])[1]
    np.testing.assert_allclose(decompose(f,g,r).sum(0),original,atol=1e-12)
    g[:,1] = g[:,0]
    np.testing.assert_array_equal(decompose(f,g,r)[1],0.)


def test_partial_protection_expected_signal_loss_and_kkt():
    from lenser.arc_bank_error import mean_gain
    rng = np.random.default_rng(349)
    a = np.arange(13)<4
    d = ~a
    x = rng.normal(size=(13,13))
    cov = x @ x.T + np.eye(len(x))
    bank = rng.normal(size=(len(x),15))
    gain = mean_gain(cov,a,d,bank)
    plain = mean_gain(cov,a,d,bank,scatter=False)
    # With mean exactly constrained, the centered and raw second moments
    # give the same optimum. Check via a direct constrained block solve.
    t = bank[d]
    mean = t.mean(1,keepdims=True)
    v = cov[np.ix_(d,d)] + t@t.T/t.shape[1]
    system = np.block([[v,mean],[mean.T,np.zeros((1,1))]])
    rhs = np.vstack([cov[np.ix_(d,a)], np.zeros((1,a.sum()))])
    np.testing.assert_allclose(gain,np.linalg.solve(system,rhs)[:-1].T,atol=1e-12)
    np.testing.assert_allclose(gain@mean,0.,atol=1e-12)
    assert np.linalg.norm(gain@t) < np.linalg.norm(plain@t)
    np.testing.assert_allclose(mean_gain(cov,a,d,np.tile(bank,(1,2))),gain,atol=1e-12)
    np.testing.assert_allclose(mean_gain(cov,a,d,bank[:,::-1]),gain,atol=1e-12)
    np.testing.assert_allclose(mean_gain(cov,a,d,bank[:,:1]),predict(cov,a,d,bank[:,:1],x[:,0])[1],atol=1e-12)


def test_blend_elimination_propagates_and_handles_possible_compensation():
    from scripts.s3_arc_blend_bound import eliminate
    names = ["a","b","c"]
    rows = [("trade",dict(a=1,b=-1,c=0)), ("loss",dict(a=-1,b=0,c=0))]
    assert eliminate(rows[:1],names)[0] == names
    alive,log = eliminate(rows,names)
    assert alive==["c"]
    assert [z[1] for z in log] == [["a"],["b"]]


def test_position_bounds_distinguish_common_and_independent_weights():
    from scripts.s3_arc_blend_position import bounds
    start,n,dom,img,pos = bounds([[3.,2.],[1.,0.]],[1.,0.])
    assert (start,n,dom,img,pos)==(1.,1,1,1.,-1.)
    assert bounds([[3.,1.],[2.,1.]],[1.,0.])[-1]==1.
    assert bounds([[3.,1.],[1.,1.]],[1.,0.])[2:]==(0,0.,0.)
    assert bounds([[3.,1.]],[0.,1.])[1:]==(0,0,None,None)
    with pytest.raises(ValueError):
        bounds([[1.,np.nan]],[0.,1.])


def test_exact_two_row_witness_cannot_use_zero_or_touching_endpoints():
    from fractions import Fraction
    from scripts.s3_arc_paired_bound import witness
    rows = [("first",dict(a=-1,b=1)),("second",dict(a=1,b=-1))]
    assert witness(rows,["a","b"]) is None
    rows[0][1]["a"] = Fraction(-1)-Fraction(1,10**25)
    a,b,t,values = witness(rows,["a","b"])
    assert a=="first" and b=="second" and 0<t<Fraction(1,2) and max(values)<0
    assert witness(rows+[("third",dict(a=-1,b=1))],["b"]) is not None
    for _,r in rows:
        r["flat"] = 0
    assert witness(rows,["a","b","flat"]) is None


def test_local_position_protection_matches_explicit_neighborhood_constraints():
    from lenser.arc_bank_error import local_weights, protected_gain
    rng = np.random.default_rng(353)
    grid = np.array([[0.,0.],[1.,0.],[0.,1.],[-1.,0.],[0.,-1.]])
    target = np.arange(16)<3
    donor = ~target
    b = rng.normal(size=(16,16))
    cov = b @ b.T + np.eye(len(b))
    t = rng.normal(size=(len(b),len(grid)))
    filters = rng.normal(size=(len(grid), target.sum()))
    op,ranks = local_weights(cov,target,donor,t,filters,grid,1.)
    assert ranks == [3,2,2,2,2]
    for j in range(len(grid)):
        basis = (np.column_stack([t[:,0],t[:,1]-t[:,3],t[:,2]-t[:,4]]) if not j else t[:,[0,j]])
        gain,_ = protected_gain(cov,target,donor,basis)
        np.testing.assert_allclose(op[j],filters[j]@gain,atol=1.e-12)
    raw,_ = local_weights(cov,target,donor,t,filters,grid,1.,slopes=False)
    np.testing.assert_allclose(np.diag(raw@t[donor]),0.,atol=1.e-12)
    perm = rng.permutation(len(grid))
    changed,_ = local_weights(cov,target,donor,t[:,perm],filters[perm],grid[perm],1.)
    np.testing.assert_allclose(changed,op[perm],atol=1.e-12)
