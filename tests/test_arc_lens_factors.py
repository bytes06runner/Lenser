import numpy as np
import pytest

from scripts import s3_arc_lens_factors as M


def test_template_and_covariance_have_independent_owners():
    base,h = np.array([5.,7.]),np.array([2.,-1.])
    fits = [(np.array([1.,0.]),np.eye(2),np.diag([1.,2.])),
            (np.array([0.,2.]),np.array([[1.,2.],[3.,0.]]),np.array([[4.,1.],[1.,1.]]))]
    out = M.project(fits,base,h)
    assert set(out)=={'II','CI','IC','CC'}
    for (t,w),v in out.items():
        template = fits['CI'.index(t)][1]
        inv = np.linalg.inv(fits['CI'.index(w)][2])
        parts = np.array([[4.,7.],[5.,5.],[2.,-1.]])
        np.testing.assert_allclose(v['q'],parts@inv@template,atol=1e-12)
        np.testing.assert_allclose(v['energy'],np.diag(template.T@inv@template))


def test_reject_bad_filters():
    for cov in (np.array([[1.,1.],[0.,2.]]),np.diag([1.,-1.])):
        with pytest.raises((ValueError,np.linalg.LinAlgError)):
            M.project([(np.zeros(2),np.eye(2),cov)]*2,np.zeros(2),np.ones(2))
    with pytest.raises(ValueError):
        M.path(-1)
