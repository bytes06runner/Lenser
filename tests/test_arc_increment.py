import numpy as np
import pytest
from scripts.s3_arc_increment import compare,increment


def scene(signal):
    target = dict(scores=[0.,0.],energy=[0.,0.],terms=np.zeros((3,2)))
    wide = dict(scores=[signal-.5,signal-.25],energy=[1.,1.],
                terms=[[0.,.25],[signal,signal],[0.,0.]])
    return dict(power=0.,wide=signal**2,maps=dict(cubic=target,wide_cubic=wide))


def test_constant_signal_cannot_pick_a_location():
    pair = {j:(scene(float(j)),np.array([[0.,0.],[0.,1.]]),np.zeros(2)) for j in (0,1)}
    c,x = compare(pair,'cubic',.3)
    assert x[:3]==[1.,1.,0.] and x[8]==-.25 and not x[9]
    np.testing.assert_allclose(c,[-.25,-.375,.125])


def test_rejects_impossible_signed_change():
    z = scene(1.)
    z['wide'] = .1
    with pytest.raises(ValueError):
        increment(z,'cubic')
