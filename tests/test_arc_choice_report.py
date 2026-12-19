import numpy as np
from scripts.s3_arc_choice_report import evaluate


def test_candidate_location_is_distinct_from_alarm():
    neg = np.array([2.,3.,4.])
    scores = np.array([[3.,4.,8.],[4.,4.,2.],[2.,3.,3.]])
    idx = np.array([[0,1,0],[1,0,1],[0,0,0]])
    near = np.array([[False,True],[True,False],[False,True]])
    groups = np.array([[0,1,2],[0,0,2]])
    cuts,stats = evaluate(neg,scores,idx,near,1,groups,groups)
    np.testing.assert_array_equal(cuts,[3.,2.])
    for key,expected in dict(near=[1,1,0],alarms=[1,1,0],hits=[1,1,0],
                             quiet=[1,0,0],false=[0,1,0],control=[0,0,0],repeat=[0,0,1]).items():
        np.testing.assert_array_equal(stats[0][key][0],expected)
    assert not stats[1]['hits'].any()
    assert stats[1]['repeat'].all()
    assert stats[0]['alarms'][1,2] and not stats[0]['alarms'][0,2]


def test_spatial_margin_and_presence_can_disagree():
    from scripts.s3_arc_choice_diagnosis import spatial
    values = np.array([[[1.,2.],[5.,2.],[3.,1.]],[[2.,1.],[4.,1.],[0.,2.]]])
    alarms = np.array([[False,True,False],[False,True,True]])
    near = np.array([[True,False],[False,True]])
    margin,close,hit,missed = spatial(values,alarms,near)
    np.testing.assert_array_equal(margin,[[-1.,3.,2.],[-1.,-3.,2.]])
    assert hit.sum()==2 and missed.sum()==1
