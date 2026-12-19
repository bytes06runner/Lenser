import numpy as np
from scripts import s3_arc_shape as H
from test_s3_positive import fixture


def test_split_deflections_add_and_recover_host_in_span():
    rng,m,_ = fixture()
    m.cfg = dict(m.cfg,annulus_arcsec=[.2,.6])
    f = m.f
    v = rng.normal(size=9)
    host = np.stack([f.dx[:,2:]@v,f.dy[:,2:]@v])
    angular = rng.normal(size=host.shape)
    coeff,delta = H.split(f,m,host,angular)
    np.testing.assert_allclose(coeff[:,0],v,atol=1.e-12)
    np.testing.assert_allclose(delta[0],0.,atol=1.e-12)
    u,w,b = H.L.projected(f,*(host+angular),m)
    np.testing.assert_allclose(coeff.sum(1),b,atol=1.e-12)
    np.testing.assert_allclose(host+angular-delta.sum(0),[u,w],atol=1.e-12)
