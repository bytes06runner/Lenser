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
