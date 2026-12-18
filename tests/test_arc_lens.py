from types import SimpleNamespace
import numpy as np
from scripts import s3_arc_lens as L


def test_projection_uses_annulus_without_translation():
    rng = np.random.default_rng(39)
    f = SimpleNamespace(x=np.linspace(.1,2.,60),y=np.zeros(60),
                        dx=rng.normal(size=(60,11)),dy=rng.normal(size=(60,11)))
    coef = rng.normal(size=9)
    m = SimpleNamespace(cfg={'annulus_arcsec': [.5,1.4]})
    a,b = f.dx[:,2:]@coef, f.dy[:,2:]@coef
    mx,my,recovered = L.projected(f,a+10.*(f.x<.5),b,m)
    np.testing.assert_allclose(recovered,coef)
    np.testing.assert_allclose(mx,a)
    np.testing.assert_allclose(my,b)


def test_grid_change_preserves_penalty_per_edge():
    for n in (5,9):
        z = np.arange(n*n).reshape(n,n)**2
        actual = L.gradient(n,.5)@z.ravel()
        expected = np.r_[np.diff(z,axis=1).ravel(),np.diff(z,axis=0).ravel()]/.5
        np.testing.assert_allclose(actual,expected)
