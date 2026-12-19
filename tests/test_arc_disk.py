import numpy as np
from lenser.arc_disk import decisions,weights
from scripts.s3_arc_chance import chance


def test_all_cell_intersections_sum_to_independent_disk_area():
    scan = dict(angles=8,radii=[.7,1.,1.3,1.6])
    actions = np.array([[1.,0.],[0.,1.],[1.4,.3],[.7,.12]])
    ring = (.65,1.55)
    w,a = weights(scan,actions,ring,.3,1.e-8)
    expected = [chance(np.linalg.norm(p),ring,.3) for p in actions]
    np.testing.assert_allclose(w@a/a.sum(),expected,atol=1.e-7)
    np.testing.assert_allclose(np.roll(w[0].reshape(4,8),2,axis=1).ravel(),w[1],atol=1.e-7)


def test_cluster_beats_largest_guess_and_zero_support_is_ignored():
    logits = np.log([[.4,.3,.3]])+1000.
    overlap = np.array([[1.,0.,0.],[0.,1.,.8]])
    total,local,index = decisions(logits,overlap)
    np.testing.assert_allclose(total,1000.)
    np.testing.assert_allclose(local,1000.+np.log(.54))
    assert index[0]==1
