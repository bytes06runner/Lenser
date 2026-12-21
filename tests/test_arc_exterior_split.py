import numpy as np
import pytest

from scripts import s3_arc_exterior_split as X


def test_cross_independent_response_and_draw():
    e = np.array([True,False])
    # trial, signal, archived noise
    u = np.array([[1.,2.,3.],[3.,5.,8.]])
    mats = X.cross(u,np.array([2.,1.]),e,~e,np.array([[2.]]))
    for k,x,v in [('held',[3.,5.,8.],1.),('noise',[3.,5.,2.],9.),
                  ('response',[1.,1.,8.],1.),('residual',[1.,1.,2.],9.)]:
        np.testing.assert_allclose(X.M.R.unpack(mats[k],3), np.outer(x,x)/v)


def test_response_can_help_and_interaction_is_shared():
    a,b,i = X.split(dict(held=4., response=9., noise=2., residual=4.5))
    assert (a,b,i)==(-3.75,3.25,-2.5)
    assert a+b == -.5


def test_noise_order_applies_only_to_signal_block():
    v = {k:np.eye(3) for k in X.ARMS}
    v['noise'][-1,-1] = 12.
    X.validate(v)
    v['noise'][1,1] = 2.
    with pytest.raises(ValueError,match='increased'):
        X.validate(v)


def test_report_allocates_interaction_and_preserves_separate_exterior_cost():
    from scripts import s3_arc_exterior_split_report as T
    old = dict(exterior=3.,union=7.)
    mats = dict(held=4., response=9., noise=2., residual=4.5)
    assert T.costs(mats,old,float) == [4.,9.,2.,4.5,3.,-3.75,3.25,-2.5]
    with pytest.raises(AssertionError):
        T.costs(mats,dict(old,union=5.),float)
