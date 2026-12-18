import numpy as np
from scipy import sparse
import pytest

from lenser.refinement import nested_grid, score_pair
from scripts import s3_refined as R


def test_penalty_matches_direct_minimisation():
    rng = np.random.default_rng(31)
    x,b,t = [rng.normal(size=(57,k)) for k in (4,13,11)]
    r = rng.normal(size=57)*3
    old,new,factors = score_pair(r,t,x,sparse.csr_matrix(b))
    design = np.column_stack([x,b])
    augmented = np.vstack([design,np.column_stack([np.zeros((13,4)),np.eye(13)])])
    def optimum(y):
        rhs = np.r_[y,np.zeros(13)]
        beta = np.linalg.lstsq(augmented,rhs,rcond=None)[0]
        return np.linalg.norm(rhs-augmented@beta)**2/2
    truth = np.array([optimum(r)-optimum(r-col) for col in t.T])/np.mean(r*r)
    np.testing.assert_allclose(new,truth,atol=1.e-11)
    np.testing.assert_allclose(new*factors,old)
    assert np.all(factors>=1)


def test_nested_grid_contains_all_old_points_once():
    cfg = R.plan()['config']
    g = R.grid_for(cfg)
    old = R.S.PRIOR
    previous = R.S.read_results(old)['results']['grid']
    np.testing.assert_allclose(g[:len(previous)],previous,atol=1.e-12)
    assert len(np.unique(g,axis=0))==len(g)>len(previous)
    with pytest.raises(ValueError):
        nested_grid(cfg['scan'],1)


def test_old_can_favor_an_incorrect_noiseless_template():
    # One direction has much larger nuisance variance. A nearby template
    # borrowing that direction can win under the old position-dependent scale.
    r = np.array([1.,1.,0.])
    t = np.column_stack([r,[1.,2.,0.]])
    old,new,_ = score_pair(r,t,np.eye(3)[:,2:],sparse.csr_matrix([[0.],[3.],[0.]]))
    assert new[0]>new[1]
    np.testing.assert_allclose(new,[.55,.5])
    assert old[1]>old[0]


def test_exact_split_exclusion_and_coarse_argmax():
    cfg = R.plan()['config']
    prior = R.S.previous(cfg)
    parent = R.S.read_results(R.ROOT/'results/p6/s3_arc_basis_v1.json')['results']['rows']
    assert parent in prior
    grid = R.grid_for(cfg)
    z = np.arange(len(grid))
    rows = [dict(fits=[dict(old=z,corrected=-z)])]
    assert R.matrices(rows,'old',cfg)[0].item()<z[-1]
    np.testing.assert_equal(R.matrices(rows,'old_fine',cfg)[1][0,0],grid[-1])


def test_signal_only_bound_allows_either_fixed_direction_to_win():
    from scripts.s3_signal_budget import bounds
    row = dict(full=5., norm=3., actual=dict(response=1.), exact=dict(response=-2.))
    values = bounds([row])
    np.testing.assert_allclose(values[:, 0], [12.5, 4.5, .5, 2.])
    for h, bound in zip([5., 3., 1., -2.], values[:, 0], strict=True):
        a = np.linspace(-6., 6., 121)
        assert np.isclose((a*h-a*a/2).max(), bound)
    with pytest.raises(ValueError):
        bounds([{**row, 'norm': 1.}])
