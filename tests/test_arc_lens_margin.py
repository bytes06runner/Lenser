import numpy as np
import pytest
from scripts import s3_arc_lens_margin_report as M


@pytest.mark.parametrize('base,new,first,last,move', [
    ([1,2,2],[2,1,4],'1, 2','2',-1),
    ([1,0,-1],[2,-2,-1],'1, zero','zero',1),
    ([1,-1,-2],[1,3,2],'zero','1',-3),
    ([-1,-2,-3],[1,2,2],'zero','1, 2',0),
    ([1,2,1],[2,3,2],'1','1',0)])
def test_rivals(base,new,first,last,move):
    base,new = np.array(base),np.array(new)
    parts = np.outer([.5,-1,1,.5],new-base)
    z = M.account(base,new,parts,0)
    assert (z['before'],z['after'])==(first,last)
    assert z['move']==move
    assert z['penalty']>=0
    assert z['effect'].sum()-z['penalty']==move


def test_control_prediction_at_injected_filter_keeps_direct():
    d = np.array([[1.,2.],[3.,9.],[8.,4.]])[:,:,None]
    parts,change,fixed = M.construct(np.stack([d,2*d,d]))
    np.testing.assert_allclose(parts[:,0],[1,4.5,3.5,4])
    assert change[0]==13 and fixed[0]==6
    assert (change-fixed)[0]!=parts[1,0]


def test_reject_bad_parts_and_unresolved_gain():
    with pytest.raises(AssertionError):
        M.account(np.ones(3),np.zeros(3),np.zeros((4,3)),0)
    assert not M.rises(1+1e-9,1)


def test_repeat_gain_excludes_preexisting_wins():
    def outcome(parent,fixed):
        return {k:dict(nearest=v,win=v,distinct=v) for k,v in [('M',parent),('F',fixed)]}
    gain = outcome(False,True)
    disks = [[gain,gain],[gain,outcome(True,True)],[gain,outcome(True,False)]]
    assert M.transitions(disks,'F','M') == ['4/6','1/6']*3+['1/3']
