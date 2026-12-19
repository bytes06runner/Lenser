import numpy as np
import pytest
from scipy import sparse
from lenser.arc_retention import diagnose


def test_projected_signal_matches_augmented_rectangular_solution():
    rng = np.random.default_rng(1002)
    s,noise,mismatch = rng.normal(size=(3,40))
    light,lens = rng.normal(size=(40,9)),rng.normal(size=(40,3))
    k = np.diff(np.eye(9),axis=0)
    def calc(x):
        return diagnose(x,noise,mismatch,np.column_stack([s,-s]),
                        *map(sparse.csr_matrix,[light,lens,k.T@k]))
    out = calc(s)
    augmented = np.block([[light,lens],[k,np.zeros((8,3))]])
    rhs = np.r_[s,np.zeros(8)]
    error = rhs-augmented@np.linalg.lstsq(augmented,rhs,rcond=None)[0]
    np.testing.assert_allclose(out['both'],(error@error)/(s@s))
    np.testing.assert_allclose(out['terms']['cosine'],[1,1,-1])
    assert out['both']<=min(out['light'],out['lens'])
    with pytest.raises(ValueError):
        calc(s*0)


def test_fully_absorbed_template_has_no_cosine():
    lens = np.eye(4)[:,:1]
    with pytest.raises(ValueError,match='degenerate'):
        diagnose(np.ones(4),np.zeros(4),np.zeros(4),lens,
                 sparse.csr_matrix(np.eye(4)[:,1:]),sparse.csr_matrix(lens),sparse.eye(3))
