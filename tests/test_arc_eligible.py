import numpy as np
from scipy import sparse
from scripts.s3_arc_eligible import eligible


def test_support_against_dense_pairwise_overlap():
    from scipy.ndimage import gaussian_filter1d
    b = gaussian_filter1d(np.eye(35),1.,axis=0,mode='constant',truncate=3.)
    keep = np.arange(35)%21==0
    expected = ~np.any(b@b[keep].T>0,axis=1)
    np.testing.assert_array_equal(eligible(sparse.csr_matrix(b),keep),expected)
    assert expected.sum()>0


def test_paired_screen_uses_all_controls_and_nearby_transfers():
    from scripts.s3_arc_eligible_report import checks
    y = np.ones((2,5))
    x = np.array([[0.,.5,1.,0.,0.],[2.,1.,0.,1.,1.]])
    f = checks(x,y,np.array([True,False]))
    assert [v.tolist() for v in f]==[[True,False],[True],[True],[False]]
