import numpy as np
import pytest
from scripts import s3_arc_sector_trace as T


def test_reversed_image_is_not_necessarily_opposite():
    a = np.eye(2)*.5
    b = a[::-1]
    z = np.zeros_like(a)
    rows = T.choices([a,b,a,z])
    assert T.best(rows[0],'reverse')==(0.,1.,1)
    assert T.best(rows[0],'same')==(1.,1.,2)
    assert T.best(rows[0],'any_parity')==(1.,1.,None)
    assert T.best(rows[3],'reverse')==(0.,0.,None)
    with pytest.raises(ValueError):
        T.choices([a,b,z])


def test_mass_preserves_off_grid_loss():
    from scipy.sparse import csr_matrix
    p = csr_matrix([[2.,0.],[0.,0.],[1.,0.]])
    q = csr_matrix([[0.,0.],[0.,1.],[0.,1.]])
    w = np.array([True,True,False])
    np.testing.assert_allclose(T.mass([p,q],w,2.),[[.5,0.],[0.,.25]])
