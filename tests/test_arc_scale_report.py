import numpy as np

from scripts.s3_arc_scale_report import summarize, contrasts


def test_paired_cut_recalibration_preserves_ties_and_galaxies():
    cal = np.array([[1.,0.], [3.,0.], [8.,0.]])
    ev = np.array([[[0.,3.],[0.,5.],[4.,0.]], [[0.,5.],[5.,0.],[0.,5.]]])
    positions = np.array([[0,1],[1,0]],dtype=bool)
    cal_rows = np.array([[0,1,2],[2,2,1]])
    trial_rows = np.array([[0,1],[0,0]])
    stats = summarize(cal,ev,positions,1,cal_rows,trial_rows)
    assert stats['cut']==3 and stats['flags']==1
    assert stats['hit'][0,:,1].all() and not stats['hit'][1].any()
    np.testing.assert_array_equal(stats['quiet'][0,:,1], [True,False])
    assert stats['repeat'][1,2] and not stats['repeat'][0,1]
    assert np.all(stats['margin'][:,1]>0)
    for diff in contrasts({'a':stats,'b':stats},'a','b',1):
        np.testing.assert_array_equal(diff,0.)
