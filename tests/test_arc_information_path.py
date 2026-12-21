import numpy as np
import pytest

from scripts import s3_arc_information_path as H


def test_nested_projection_matches_explicit_dense_operator():
    rng = np.random.default_rng(32)
    e,h = np.arange(10)<4, np.arange(10)>5
    op = rng.normal(size=(4,4))
    r = np.eye(10)[h]-op@np.eye(10)[e]
    v = np.arange(1.,11.)
    u = rng.normal(size=(10,6))
    a = rng.normal(size=(2,4))@r
    pack = H.path(u,v,e,h,op,a@u,(a*v)@a.T)
    for name, b in [('residual',r),('grid',a)]:
        x = b@u
        actual = H.M.R.unpack(pack[name],6)
        np.testing.assert_allclose(actual,x.T@np.linalg.solve((b*v)@b.T,x))


def test_prediction_can_cancel_common_direction_but_preserve_difference():
    u = np.array([[1.,1.],[1.,-1.]])
    e = np.array([True,False])
    pack = H.path(u,np.ones(2),e,~e,np.ones((1,1)),np.array([[0.,-2.]]),np.array([[2.]]))
    np.testing.assert_allclose(pack['residual'], [0.,0.,2.])
    with pytest.raises(ValueError,match='non-nested'):
        H.path(u,np.ones(2),e,~e,np.ones((1,1)),np.array([[1.,-2.]]),np.array([[2.]]))


def test_report_uses_archived_grid_and_excludes_the_injected_center():
    from scripts import s3_arc_information_path_report as T
    v = np.array([[2.,1.],[1.,4.]])
    g = np.array([[1.,.5],[.5,3.]])
    m = dict(gram=H.P.packed(g)+[81.,99.,200.],noise=H.P.packed(v)+[500.,1.,3.],
             terms=[[0.,0.,0.],[2.,4.,17.],[1.,2.,31.]])
    x = np.column_stack([g,[2.,4.],[1.,2.]])
    np.testing.assert_allclose(T.archived_grid(m,2),x.T@np.linalg.solve(v,x))


def test_distance_roundoff_and_invalid_input():
    from scripts import s3_arc_information_path_report as T
    a = np.eye(4)
    a[0,1] = a[1,0] = 1 + 1e-15
    assert T.distances(a,0)[1] == 0
    a[0,1] = a[1,0] = 2
    with pytest.raises(ValueError,match='negative'):
        T.distances(a,0)
