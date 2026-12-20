import numpy as np
import pytest
from scripts import s3_arc_sector_split as S


def test_signed_increments_and_closure():
    c = dict(held=[1,3],residual=[[0,2,4],[1,2,3]])
    i = dict(held=[1,3],residual=[[2,3,3],[4,7,8]],direct=[2,-1])
    np.testing.assert_array_equal(S.split(c,i),[5,1,-4,-4,-7])
    assert S.ratio(np.zeros(5)) is None
    with pytest.raises(ValueError):
        S.split(c,dict(i,held=[3,1]))


def test_release_freezes_physical_coordinates_and_weights():
    from test_s3_positive import fixture
    from scripts import s3_arc_sector_release as R
    rng,m,x = fixture()
    x[12] = 0.
    y = rng.uniform(10,20,(m.f.n,m.f.n))
    keep = y>12
    w = R.weights(y,keep,20.,m.f.sky)
    np.testing.assert_array_equal(w,R.weights(np.where(keep,y,np.nan),keep,20.,m.f.sky))
    assert not w[~keep.ravel()].any()
    lo,hi = m.lo.copy(),m.hi.copy()
    for mode,fixed in [('lens',slice(13,None)),('light',slice(0,12))]:
        z,info = R.release(m,x,y.ravel()/20.,w,mode)
        np.testing.assert_allclose(z[fixed],x[fixed])
        assert z[12]==0 and not info['status']
    np.testing.assert_array_equal(lo,m.lo)
    np.testing.assert_array_equal(hi,m.hi)
