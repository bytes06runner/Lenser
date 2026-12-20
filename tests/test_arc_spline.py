import numpy as np
import pytest
from scipy import sparse
from lenser.arc_spline import basis, sample, refit


@pytest.mark.parametrize('order',[1,3])
def test_weights_at_edges_and_outside(order):
    data = np.arange(49,dtype=float)
    u = np.linspace(-6,6,101)
    v = np.cos(u)
    design = basis(u,v,7,1.,order)
    assert np.min(design.data)>=0
    np.testing.assert_allclose(design@data,sample(u,v,data,7,1.,order),atol=1e-12)
    inside = abs(u)<2
    np.testing.assert_allclose((design@data)[inside],(24+u+7*v)[inside])
    np.testing.assert_array_equal((design@data)[abs(u)>5],0.)


def test_hidden_pixels_cannot_change_light():
    design = sparse.csr_matrix([[1.,0.],[0.,1.],[1.,1.]])
    g = sparse.csr_matrix([[1.,-1.]])
    keep = np.array([True,True,False])
    y,var = np.array([0.,3.,4.]),np.ones(3)
    def fit():
        return refit(design,g,keep,y,var,1.,100)[0]
    x = fit()
    np.testing.assert_allclose(x,[1.,2.],atol=1e-7)
    y[-1],var[-1] = np.nan,np.nan
    np.testing.assert_array_equal(fit(),x)
    y[0] = -100
    np.testing.assert_allclose(fit(),[0.,1.5],atol=1e-6)


def test_score_direction_and_perfect_response():
    from scripts.s3_arc_spline_report import compare, checks
    grid = np.array([[1.,0.],[2.,0.]])
    xy = np.array([2.,0.])
    pair = {i:({'power':float(i), 'maps':{'a':dict(scores=[0.,i-.5],
                   energy=[1.,1.],terms=[[0.,0.],[0.,float(i)],[0.,0.]])}},grid,xy)
            for i in (0,1)}
    v = np.array([compare(pair,'a')])
    np.testing.assert_array_equal(v,[[0.,0.,0.,1.,1.,1.]])
    assert [bool(a[0]) for a in checks(v,v,np.array([True]))]==[True,False,False,True,True]
