import numpy as np
import pytest
from scripts import s3_arc_refit_angles_report as A


def maps(peak,control):
    return {label: {'control':np.array(control,float), **{k:np.array(peak,float) for k in A.B.KINDS}}
            for label in A.R.LABELS}


@pytest.mark.parametrize('a,tol,want', [(1.,1.,1/3), (0.,1.,1.), (2.,1.,0.), (1.,2.,1.)])
def test_geometry(a,tol,want):
    d = maps([1,0],[0,0])
    values,_ = A.coverage(np.array([[1.,0],[0.,0]]),a,tol,d)
    np.testing.assert_allclose(values, [want,0,want,want,want,want,want], atol=1e-12)


def test_common_reference_and_ties():
    d = maps([1,0],[0,0])
    d['AA']['full'] = np.array([0.,1.])
    x = np.array([[1.,0],[-1.,0]])
    values,_ = A.coverage(x,1.,1.,d)
    np.testing.assert_allclose(values,[0,0,0,1/3,0,1/3,1/3],atol=1e-12)
    assert not A.coverage(x,1.,1.,maps([0,0],[1,1]))[0].any()


def test_control_and_full_same_peak():
    d = maps([2,1],[1,0])
    values,_ = A.coverage(np.array([[1.,0],[0.,0]]),1.,1.,d)
    np.testing.assert_allclose(values,[1/3,1/3,0,0,0,1/3,1/3],atol=1e-12)


def test_disk_center_boundary_is_inclusive_at_every_angle():
    d = maps([1,0],[0,0])
    vals,_ = A.coverage(np.array([[0.,0.],[.1,.1]]),.3,.3,d)
    np.testing.assert_array_equal(vals, [1,0,1,1,1,1,1])
