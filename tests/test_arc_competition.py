import numpy as np
import pytest
from scripts.s3_arc_competition import statistics,recut


def test_galaxy_masks_and_peak_changes_are_shared():
    near = np.array([[True,False,False],[False,True,True]])
    z = np.arange(24.).reshape(2,2,2,3)
    local, remote, margin = statistics(z,near)
    np.testing.assert_equal(local[:,:,0],[[0,8],[12,20]])
    np.testing.assert_equal(remote[:,:,1],[[5,9],[17,21]])
    np.testing.assert_equal(margin,local-remote)
    with pytest.raises(ValueError):
        statistics(z,np.zeros_like(near))


def test_bootstrap_tied_top_cannot_create_extra_flags():
    maxima = np.array([[0.,3.,1.],[4.,1.,2.]])
    draws = np.array([[0,1,2],[1,1,2]])
    cuts = recut(maxima,draws,1)
    np.testing.assert_equal(cuts,[[1.,3.],[2.,1.]])
    np.testing.assert_equal((maxima[:,draws]>cuts[:,:,None]).sum(-1),[[1,0],[1,1]])


def test_asymmetric_draw_and_galaxy_axes():
    z = np.arange(60.).reshape(2,3,2,5)
    near = np.eye(3,5,dtype=bool)
    local,remote,_ = statistics(z,near)
    draws = np.array([[0,1,2],[1,1,0],[0,2,0],[2,1,0]])
    cuts = recut(z[:,:,0].max(2),draws,1)
    assert cuts.shape==(2,4)
    chosen = local[:,draws,1]
    assert chosen.shape==(2,4,3)
    for m in range(2):
        for b,sample in enumerate(draws):
            assert cuts[m,b]==sorted(max(z[m,i,0]) for i in sample)[1]
            assert chosen[m,b].tolist()==[z[m,i,1,i] for i in sample]
            assert remote[m,:,1].tolist()==z[m,:,1,-1].tolist()
