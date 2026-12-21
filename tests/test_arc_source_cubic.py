import numpy as np
import pytest
from scripts import s3_arc_source_cubic as C


def test_cubic_gradient_has_correct_sign_scale_and_padding():
    n,step = 7,.23
    coeff = np.random.default_rng(187).normal(size=n*n)
    u = step*np.linspace(-6,6,241)
    v = step*np.cos(u)*2.3
    for x,y in ((u,v),(v,u)):
        for k,d in enumerate(C.negative_gradient(x,y,n,step,coeff)):
            def value(h):
                coords = [x,y]
                coords[k] = coords[k]+h
                return C.arc_spline.sample(*coords,coeff,n,step,3)
            h = step*1.e-5
            np.testing.assert_allclose(d,(value(-h)-value(h))/(2*h),rtol=2e-8,atol=5e-9)
    with pytest.raises(ValueError):
        C.negative_gradient(u,v,n,0,coeff)
