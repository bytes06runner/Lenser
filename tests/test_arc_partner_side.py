import numpy as np
import pytest
from types import SimpleNamespace

from scripts import s3_arc_partner_side as S
from lenser.inference_gate import AngularFit
from lenser.source_grid import optics


def test_patch_mixture_direct_density_and_large_losses():
    losses = np.array([.02,.07,.04])
    gains = np.array([[2.,-1.],[-4.,1.],[1.,1.]])
    arms = [dict(loss=z,scores=g) for z,g in zip(losses,gains,strict=True)]
    v = S.mixture(arms,30)
    q = np.exp(-30*losses)
    np.testing.assert_allclose(v['scores'],np.log(q@np.exp(gains)/q.sum()))
    np.testing.assert_allclose(v['null_weights'],q/q.sum())
    assert v['loss']==pytest.approx(-np.log(q.mean())/30.)
    scaled = S.mixture([dict(a,loss=a['loss']+1000) for a in arms],30)
    np.testing.assert_allclose(scaled['scores'],v['scores'])
    assert scaled['loss']==pytest.approx(1000+v['loss'])
    with pytest.raises(ValueError):
        S.mixture([],1)


def test_side_guard_and_fixed_target_for_distinct_offsets():
    f = AngularFit(.05,.087,1.,32,3)
    m = SimpleNamespace(f=f, blur=optics(f),cfg=dict(annulus_arcsec=[.65,1.55]))
    pos = (.95,.25)
    _,a,b = S.P.aperture(m,pos,2,4)
    seen = b.copy()
    for turn in (-1,1):
        e,t,d = S.shifted(m,pos,2,4,turn)
        np.testing.assert_array_equal(t,a)
        assert not (d&seen).any()
        assert not set(m.blur[e].indices).intersection(m.blur[a|d].indices)
        seen |= d
    with pytest.raises(ValueError):
        S.combine({},[])
