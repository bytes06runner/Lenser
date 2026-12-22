import numpy as np
import pytest

from scripts import s3_arc_refit_radius_report as R


@pytest.mark.parametrize('x,win,nearest,offset,gap',[
    ([1, 2, 0], True, False, .3, 2),
    ([1, 1, 0], False, False, None, 1),
    ([0, -1, -2], False, False, None, 0),
    ([1, 0, 2], False, False, .4, -1),
    ([3, 0, 2], True, True, .1, 1),
])
def test_radius(x, win, nearest, offset, gap):
    d = np.array([.1,.3,.4])
    v = R.evaluate(np.array(x, float), d, d<=.3)
    assert (v['win'], v['nearest'], v['offset'], v['gap']) == (win, nearest, offset, gap)


def test_unreachable_and_all_inside():
    x,d = np.array([1.,2.]), np.array([.4,.5])
    assert R.evaluate(x,d,d<=.3)['gap'] is None
    assert R.evaluate(x,d,d<=.5)['gap'] == 2.


@pytest.mark.parametrize('control,above,distinct', [
    ([1, 0, 0], True, False), ([0, 1, 1], True, False),
    ([0, 0, 1], True, True), ([0, 0, 0], True, True), ([0, 2, 1], False, False)])
def test_control_safeguard(control, above, distinct):
    d = np.array([.2,.4,.5])
    result = R.trial(dict(full=np.array([2.,1.,1.]),control=np.array(control,float)), d, d<=.3)
    assert (result['above'],result['distinct']) == (above,distinct)
