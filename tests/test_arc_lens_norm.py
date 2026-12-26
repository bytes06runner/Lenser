import numpy as np
import pytest

from scripts import s3_arc_lens_norm as N


def test_known_metric_and_bad_overlap():
    cov = np.array([[2.,1.],[1.,2.]])
    h = np.array([1.,-1.])
    bank = np.array([[1.,1.,-1.],[-1.,1.,1.]])
    cell = dict(q=[None,None,[2.,0.,-2.]],energy=[2.,2/3,2.])
    assert N.power(cov,h,{'I':bank},{'I':cell})==pytest.approx(2.)
    cell['q'][2][0] = 3.
    with pytest.raises(ValueError):
        N.power(cov,h,{'I':bank},{'I':cell})
    with pytest.raises(ValueError):
        N.power(cov,h*0,{'I':bank},{'I':cell})
