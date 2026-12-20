import numpy as np
import pytest

from scripts.s3_arc_response import metrics


def test_direct_full_quadratic_check():
    rng = np.random.default_rng(354)
    a = rng.normal(size=(8,8))
    c = a@a.T+np.eye(8)
    h = rng.normal(size=(8,5))
    e = rng.normal(size=(11,5))
    op = rng.normal(size=(8,11))
    out = metrics(c,h,e,dict(joint=op))
    for name,v in [('raw',h),('joint',h-op@e)]:
        ref = v.T@np.linalg.solve(c,v)
        q = out[name]
        np.testing.assert_allclose(q['power'],ref[0,0])
        np.testing.assert_allclose(q['energy'],ref.diagonal()[1:])
        np.testing.assert_allclose(q['signal'],ref[0,1:])
        np.testing.assert_allclose(q['error'],1+(ref.diagonal()[1:]-2*ref[0,1:])/ref[0,0])
    j,r = out['joint'],out['raw']
    np.testing.assert_allclose(np.multiply(j['error'],j['power']),
        np.multiply(r['error'],r['power'])+j['exterior']+np.array(j['cross']))


def test_exact_direction_wrong_amplitude_and_sign():
    a = np.array([[1.,2.,-1.],[0.,0.,0.]])
    q = metrics(np.eye(2),a,a,dict(source=.5*np.eye(2)))['source']
    np.testing.assert_allclose(q['amplitude'],[2,1])
    np.testing.assert_allclose(q['cosine'],[1,-1])
    np.testing.assert_allclose(q['error'],[1,4])
    assert q['relative_power']==.25
    with pytest.raises(ValueError,match='degenerate'):
        metrics(np.eye(2),a,a,dict(source=np.eye(2)))
