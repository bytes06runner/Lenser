import numpy as np
import pytest
from scipy import sparse
from lenser import arc_curvature as C
from lenser.inference_gate import AngularFit


def test_spectrum_and_constant_null():
    p = C.P.precision(5, .4)
    q = C.curvature(p)
    eig = np.linalg.eigvalsh(p.toarray())**2
    np.testing.assert_allclose(np.linalg.eigvalsh(q.toarray()),
                               eig*p.diagonal().sum()/eig.sum(), atol=1.e-12)
    np.testing.assert_allclose(q@np.ones(25), 0., atol=1.e-12)
    with pytest.raises(ValueError):
        C.curvature(p*0.)


def test_elliptic_component_on_ring():
    f = AngularFit(.1, .15, 2., 12, 10)
    x = np.zeros(13)
    x[2] = 1.
    band = (.7, 1.1)
    assert not np.any(C.residual_field(f, x, band))
    x[5:7] = [.13, -.09]
    ax, ay = C.residual_field(f, x, band)
    assert np.linalg.norm(ax) > 0
    r = np.hypot(f.x, f.y)
    m = (r >= band[0]) & (r <= band[1])
    np.testing.assert_allclose(f.dx[m, 2:].T@ax[m] + f.dy[m, 2:].T@ay[m], 0., atol=1.e-10)
    x[5] = x[2]
    with pytest.raises(ValueError):
        C.residual_field(f, x, band)


@pytest.mark.parametrize('partner', [False, True])
def test_joint_lens_prediction_against_dense_normal_equations(partner):
    rng = np.random.default_rng(318)
    i = np.arange(32)
    e, a, d = i<18, (i>=18)&(i<24), (i>=26)&partner
    s, j = rng.normal(size=(32, 9)), rng.normal(size=(32, 2))
    x, y = rng.normal(size=(2, 32))
    v = 1.+rng.random(32)
    t = rng.normal(size=(32, 2))
    p = C.P.precision(3, .5)
    args = sparse.csr_matrix(s), sparse.csr_matrix(j), p, x, (e, a, d)
    out = C.compare(*args, y, v, t)
    h = a|d
    Y = y.copy()
    Y[~(e|h)] = np.nan
    assert C.compare(*args, Y, v, t) == out
    for key in out:
        b = np.column_stack([s, j, x] if key in ('lens','both') else [s, j])
        pen = np.zeros((b.shape[1],)*2)
        pen[:9, :9] = (C.curvature(p) if key in ('light','both') else p).toarray()
        pen[-1,-1] = float(b.shape[1]==12)
        def dense(u, q):
            w = u[e].T/v[e]
            z = u[h]@np.linalg.inv(q + w@u[e])
            return z@w, z@u[h].T + np.diag(v[h])
        op, cov = dense(b, pen)
        within = dense(s, pen[:9,:9])[1]
        gain = within[:6, 6:]@np.linalg.inv(within[6:, 6:])
        k = np.column_stack([np.eye(6), -gain])
        res = k@(y[h]-op@y[e])
        delta = k@(t[h]-op@t[e])
        weight = np.linalg.solve(k@cov@k.T, delta)
        np.testing.assert_allclose(out[key]['scores'], ((res[:,None]-.5*delta)*weight).sum(0))
        np.testing.assert_allclose(out[key]['energy'], (delta*weight).sum(0))
