import numpy as np
from scripts.s3_arc_partial_report import events


def test_quiet_control_and_strict_cut():
    grid = np.array([[0,1],[1,0]])
    pos = np.tile(grid[1],(4,1))
    scores = np.array([[[-5,-3],[-3,1]],[[0,-2],[1,0]],[[-3,-2],[-4,-1]],[[-3,-2],[-3,3]]])
    failures = np.zeros((4,2),dtype=bool)
    failures[-1,0] = True
    a = events(scores,grid,pos,-1.,.3,failures)
    np.testing.assert_equal(a['hits'],[True,False,False,True])
    np.testing.assert_equal(a['quiet'],[True,False,False,False])
    np.testing.assert_equal(a['control'],[True,False,False,True])
    np.testing.assert_equal(a['false'],[False,True,False,False])
