import numpy as np
import pytest

from scripts.s3_arc_repeat_peak import compare,peak


def test_companion_removes_persistent_nuisance_peak():
    near = np.eye(4,dtype=bool)[:3]
    neg = np.array([[0,0,0,9],[0,0,0,19],[0,0,0,29]])
    scores = np.stack([neg,neg+near],axis=1)
    r = compare(scores,near,np.array([[0,1,2],[2,2,0]]))
    assert r['raw']==(0,0) and r['paired']==(3,0)
    assert r['repeat']==r['wrong']==3 and r['add']==3 and r['remove']==0
    assert r['different']==.5
    np.testing.assert_array_equal(r['ci'],[1.,1.])


def test_invalid_winners():
    for x in ([1.,1.],[0.,np.nan]):
        with pytest.raises(ValueError):
            peak(np.array(x))
