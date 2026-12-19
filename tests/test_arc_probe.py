import numpy as np
import pytest
from scipy import sparse
from scipy.optimize import nnls

from scripts import s3_arc_probe as D


def test_profile_candidate_matches_dense_nnls_and_order():
    rng = np.random.default_rng(77)
    x,y = rng.uniform(-.25,.25,size=(2,58))
    obs = rng.uniform(.2,1.,size=len(x))
    w = rng.uniform(5,10,size=len(x))
    b = sparse.eye(len(x))
    bank = rng.normal(scale=.02,size=(8,2,len(x)))
    states = [(obs,w,x,y)]*2
    D.setup(states,b,bank,5,.13,.15,500,1.e-7)
    records = [D.chunk((i,ix)) for i in (0,1) for ix in ([7,0],list(range(8)))]
    result = D.order(records[::-1],len(bank))
    rhs = np.r_[obs*w,np.zeros(D.penalty.shape[0])]
    def design(a,b):
        m = D.hats(x-a,y-b,5,.13)
        return np.vstack([m.toarray()*w[:,None],D.penalty.toarray()])
    original,loss = nnls(design(0,0),rhs)
    for field,f in zip(bank,result[0]['candidates'],strict=True):
        shifted = design(*field)
        _,alt = nnls(shifted,rhs)
        np.testing.assert_allclose(f['profiled'],(loss**2-alt**2)/2,atol=2.e-6)
        np.testing.assert_allclose(f['frozen'],(loss**2-np.linalg.norm(shifted@original-rhs)**2)/2,
                                   atol=5.e-5)
    with pytest.raises(ValueError):
        D.order(records[:-1],len(bank))
    with pytest.raises(ValueError):
        D.order(records+[records[-1]],len(bank))
