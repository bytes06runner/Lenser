import numpy as np
import pytest
from scripts import s3_arc_lens_rivals_report as R


@pytest.mark.parametrize('x,old,new,p,r,move', [
    ([[1,3,0],[2,0,4]],'1','2',4,3,0),
    ([[1,-1,-3],[2,3,0]],'zero','1',3,1,-2),
    ([[1,2,2],[1,2,4]],'1, 2','2',1,0,-2),
    ([[1,0,-2],[2,-2,-3]],'1, zero','zero',1,0,1),
    ([[-1,2,3],[-2,2,3]],'2','2',0,0,-1),
])
def test_both_orders(x,old,new,p,r,move):
    m = np.asarray(x,float)
    v = R.switch(m, m*.25, m-1, 0)
    assert (v['old'],v['new'])==(old,new)
    np.testing.assert_allclose([v['penalty'],v['reverse'],v['move']],[p,r,move])
    assert R.switch(m[::-1],m[::-1]*.25,m[::-1]-1,0)['move']==-move


def test_bad_grid_and_pooled_weights():
    bad = np.array([[np.nan,0.],[0.,0.]])
    with pytest.raises(ValueError):
        R.switch(bad,bad,bad,0)
    def item(g,t):
        x = np.array([[0,0],[t,0]],float)
        z = R.switch(x,x,x,0)
        return dict(galaxy=g),[z,z]
    assert R.pooled([item('a',1),item('a',3),item('b',8)])[0]==5
