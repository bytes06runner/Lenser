import numpy as np
import pytest

from scripts import s3_arc_lens_interaction_report as T


def test_reopen_against_zero_and_exact_ties():
    x = np.array([[2.,1.,1.],[0.,0.,0.]])
    y = np.array([[3.,2.,0.],[0.,-3.,-3.]])
    # Old rivals tie, then zero wins. The gap moves from 1 to 3.
    np.testing.assert_allclose(T.movement(x,y,0),[1.,3.,2.,2.])
    np.testing.assert_allclose(T.movement(y,x,0),[-1.,0.,1.,-2.])
    with pytest.raises(ValueError):
        T.movement(x,y,3)


def test_rival_selection_can_create_nonadditive_gaps_with_additive_scores():
    base = np.array([3.,2.,1.])
    source = np.array([3.,0.,1.])
    lens = np.array([3.,2.,4.])
    v = T.cross(dict(B=base,S=source,L=lens,J=source+lens-base))
    np.testing.assert_array_equal(v['J'],v['A'])
    gap = {k:z[0]-max(0.,*z[1:]) for k,z in v.items()}
    assert gap['J']-gap['S']-gap['L']+gap['B']==-1.
    with pytest.raises(ValueError):
        T.cross(dict(B=base,S=base,L=lens,J=np.full(3,np.nan)))


def test_component_replacement_at_both_measurement_choices():
    rng = np.random.default_rng(427)
    pred,grid = {},{}
    for c in T.W.G.CODES:
        h = grid['HI'+c] = rng.normal(size=5)
        m = pred['II'+c] = rng.normal(size=5)
        grid['II'+c] = h+m
    for measurement in 'IC':
        p = 'II'+measurement
        maps = T.assemble(grid,pred,p)
        for name,code in [('B','II'),('S','CI'),('L','IC'),('J','CC')]:
            np.testing.assert_allclose(maps[name].sum(axis=0),grid[p+code])
        a = grid[p+'CI']+grid[p+'IC']-grid[p+'II']
        np.testing.assert_allclose(maps['A'].sum(axis=0),a)
        np.testing.assert_array_equal(maps['H'][0],maps['J'][0])
        np.testing.assert_array_equal(maps['H'][1],maps['A'][1])
        np.testing.assert_array_equal(maps['M'][0],maps['A'][0])
        np.testing.assert_array_equal(maps['M'][1],maps['J'][1])


def test_better_full_gap_can_hide_weaker_halo():
    x = np.array([[4.,1.],[-4.,2.]])
    y = np.array([[2.,1.],[0.,0.]])
    np.testing.assert_allclose(T.movement(x,y,0),[-2.,6.,0.,4.])
    assert T.change_label(x[0,0],y[0,0])=='-'
    assert T.change_label(2.,2.+1e-9)=='='


def test_exact_rivals_distinguish_near_tie_and_include_zero():
    assert T.exact_label(np.array([1.,0.,-1e-12]),0)=='1, zero'
    assert T.exact_label(np.array([1.,-1e-12,-2.]),0)=='zero'
