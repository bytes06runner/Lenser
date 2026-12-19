import numpy as np
import pytest

from scripts.s3_arc_local_contrast import contrast,evaluate


def test_neighbourhood_excludes_radius_and_does_not_mix_images():
    grid = np.column_stack([np.arange(5),np.zeros(5)])
    x = np.array([0.,1.,7.,3.,2.])
    expected = x-np.array([7.,3.,1.,1.,7.])
    np.testing.assert_allclose(contrast(np.array([x,3+x]),grid,1.),[expected,expected])
    with pytest.raises(ValueError):
        contrast(x,grid,.1)


def test_winning_raw_score_and_strict_cutoff_are_required():
    a = np.array([[5.,1.],[3.,2.],[0.,-2.]])
    x = np.array([[[3.,1.],[1.,4.]],[[5.,1.],[6.,3.]]])
    y = x.copy()
    y[1,1,0]=-1.
    close = np.array([[False,True],[True,False]])
    cut,r = evaluate(a,x,y,close,1,np.array([[0,1,2]]),np.array([[0,1]]))
    assert cut[0]==3
    np.testing.assert_array_equal(r['false'],[[False,True]])
    np.testing.assert_array_equal(r['hits'],[[True,False]])
    np.testing.assert_array_equal(r['quiet'],r['hits'])


def test_veto_does_not_substitute_second_choice():
    from scripts.s3_arc_local_contrast import veto_calibration
    rank = np.array([[8.,9.],[3.,2.]])
    original = np.array([[4.,-1.],[3.,-2.]])
    np.testing.assert_array_equal(veto_calibration(rank,original),[[0.,0.],[3.,2.]])


def test_neighbourhood_edges_are_stable_to_roundoff():
    grid = np.column_stack([np.arange(5,dtype=float),np.zeros(5)])
    x = np.array([0.,1.,7.,3.,2.])
    perturbed = np.nextafter(grid,np.inf)
    perturbed[::2] = np.nextafter(grid[::2],-np.inf)
    np.testing.assert_array_equal(contrast(x,grid,1.),contrast(x,perturbed,1.,snap=True))
