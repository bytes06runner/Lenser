import numpy as np
import pytest

from scripts import s3_arc_lens_metric as M


def test_prediction_template_and_covariance_ownership():
    fits = dict(A=(np.array([1.,2.]),np.eye(2),np.diag([2.,4.])),
                B=(np.array([3.,1.]),np.array([[1.,0.],[1.,-2.]]),np.diag([1.,2.])))
    cells = M.project(np.array([5.,6.]),fits)
    assert set(cells)==set(M.CODES)
    np.testing.assert_allclose(cells['ABA']['q'],[3.,-2.])
    np.testing.assert_allclose(cells['ABA']['energy'],[.75,1.])
    np.testing.assert_allclose(cells['BAB']['q'],[2.,2.5])
    np.testing.assert_allclose(cells['BAB']['energy'],[1.,.5])
    np.testing.assert_array_equal(cells['ABB']['energy'],cells['BBB']['energy'])
    fits['A'] = (fits['A'][0],np.zeros((2,2)),np.eye(2))
    with pytest.raises(ValueError):
        M.project(np.ones(2),fits)


def test_invalid_metric():
    a = (np.ones(2),np.eye(2),np.eye(2))
    with pytest.raises(np.linalg.LinAlgError):
        M.project(np.ones(2),dict(A=a,B=(*a[:2],-np.eye(2))))
    with pytest.raises(ValueError):
        M.project(np.ones(2),dict(A=a))



def test_normalize_after_averaging_and_check_ownership():
    from scripts import s3_arc_lens_metric_report as B
    draws = [dict(cells={c:dict(q=[a,-a],energy=[e,2*e]) for c in M.CODES})
             for a,e in [(1.,1.),(3.,7.)]]
    np.testing.assert_allclose(B.scores(draws)['AAA'],[1.,-1./np.sqrt(2)])
    for d in draws:
        for c in ('ABB','BBB'):
            d['cells'][c] = dict(q=[1.,1.,1.],energy=[2.,2.,2.])
    with pytest.raises(ValueError,match='normalized grids'):
        B.scores(draws)
    draws[1]['cells']['BAA']['energy'][0] += .5
    with pytest.raises(AssertionError):
        B.scores(draws)


def test_opposite_is_prediction_first():
    from scripts import s3_arc_lens_metric_report as B
    controls = {c:np.array([4.*(c[0]=='B')+2.*(c[1]=='B')+(c[2]=='B')]) for c in M.CODES}
    np.testing.assert_array_equal(B.corners(controls,'A','B')[:,:,0],
                                  [[-4.,-6.,-5.,-7.],[0.,-2.,-1.,-3.]])
    np.testing.assert_array_equal(B.corners(controls,'B','A')[:,:,0],
                                  [[4.,6.,5.,7.],[0.,2.,1.,3.]])


def test_nested_recovers_both_orders_and_rejects_owner_swap():
    from scripts import s3_arc_lens_metric_report as B
    gaps = np.array([[[3.,5.,1.,4.],[2.,6.,5.,0.]],
                     [[4.,1.,7.,7.],[1.,3.,6.,6.]]])
    parent = np.array([[2.,3.,0.,4.],[1.,4.,6.,7.]])
    ref = B.F.nested(parent,B.P.split(1.,2.,7.,4.))
    terms = B.nested(gaps,ref)
    assert terms.shape==(3,3,3,2)
    np.testing.assert_allclose(terms[1,1,0],[2.5,-1.5])
    np.testing.assert_allclose(terms[0,0,0],terms[1:,1:,1:].mean(axis=(0,1,2)))
    with pytest.raises(AssertionError):
        B.nested(gaps[:,::-1],ref)


def test_aggregate_keeps_signed_order_average_before_absolute():
    from scripts import s3_arc_lens_metric_report as B
    v = np.zeros((3,3,3,2))
    v[:,:,1] = [1.,-2.]
    v[:,:,2] = [-1.,2.]
    got = B.aggregate([{'galaxy':1}],[[{'terms':v},{'terms':-v}]])
    np.testing.assert_array_equal(got[0,0,0],np.zeros((2,2)))
    np.testing.assert_array_equal(got[0,0,1],[[0.,0.],[1.,2.]])
