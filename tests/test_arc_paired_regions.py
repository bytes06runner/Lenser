import numpy as np
import pytest

from scripts import s3_arc_paired_regions as R


def test_paired_regional_scores_and_blinding():
    rng = np.random.default_rng(274)
    y,z = rng.normal(size=(2,18))
    x = rng.normal(size=(18,3))
    op = rng.normal(size=(6,10))
    c = op@op.T+np.eye(6)
    e,h = np.arange(18)<10,np.arange(18)>11
    def scores(first,other):
        return R.region_scores(first,other,e,h,op,c,x)
    result = scores(y,z)
    t = x[h]-op@x[e]
    w = np.linalg.solve(c,t)
    for name in R.ARMS:
        left = (y+z)/2 if name in ('held','full') else y
        right = (y+z)/2 if name in ('exterior','full') else y
        expected = w.T@(left[h]-op@right[e])-.5*(t*w).sum(axis=0)
        np.testing.assert_allclose(result[name],expected)
        np.testing.assert_allclose(scores(y+x[:,0],z+x[:,0])[name]-result[name],w.T@t[:,0])
        np.testing.assert_allclose(scores(y,y)[name],result['base'])
    np.testing.assert_array_equal(scores(y,z+h)['exterior'],result['exterior'])
    np.testing.assert_array_equal(scores(y,z+e)['held'],result['held'])
    np.testing.assert_array_equal(scores(y,z+(~(e|h)))['full'],result['full'])
    with pytest.raises(ValueError):
        R.region_scores(y,z,e,e,op,c,x)


def test_gate_requires_both_nearest_improvements_and_all_control_safeguards():
    from scripts import s3_arc_paired_regions_report as R
    old = dict(inside=True,control=1.,winners=[1])
    new = dict(old,winners=[0])
    row = dict(near=True,j=0,base=old,exterior=new,full=new)
    assert not R.gate([row])
    row['exterior'] = old
    assert R.gate([row])
    row['full'] = dict(new,control=1.1)
    assert not R.gate([row])
