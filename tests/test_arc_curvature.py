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
        kcov = k@cov@k.T
        loss = .5*(res@np.linalg.solve(kcov,res)+np.linalg.slogdet(kcov)[1])/len(res)
        np.testing.assert_allclose(out[key]['loss'], loss)
        np.testing.assert_allclose(out[key]['variance'], np.trace(kcov)/len(res))


def test_blurred_ellipse_column_against_finite_difference():
    from types import SimpleNamespace
    from lenser.source_grid import hats, optics
    f = AngularFit(.1, .15, 2., 12, 10)
    x = np.zeros(13+81)
    x[2] = 1.
    x[5:7] = [.17, .08]
    x[13:] = np.random.default_rng(318).random(81)
    u, v = f.x-f.dx@x[:11], f.y-f.dy@x[:11]
    band = (.7, 1.1)
    model = SimpleNamespace(f=f, n=9, step=.31, fields=[np.zeros_like(u)],
                            cfg={'annulus_arcsec':band}, blur=optics(f),
                            rays=lambda params, field: (u, v, None, None))
    dx, dy = C.residual_field(f, x, band)
    def intensity(h):
        z = hats(u-h*dx, v-h*dy, model.n, model.step)@x[13:]
        return 4.*(model.blur@z)
    h = 1.e-6
    np.testing.assert_allclose(C.column(model, x, 4.), (intensity(h)-intensity(-h))/(2*h),
                               atol=1.e-8, rtol=1.e-6)


def test_gate_rejects_a_single_lost_response_or_worse_control():
    from scripts.s3_arc_curvature_report import summarize
    def obs(score):
        return dict(arms={k:dict(scores=[s,s], loss=0.) for k,s in [('base',1.),('both',score)]})
    rows = {(1,0,0): ('repeat',obs(0.),obs(0.)), (2,0,0):('near',obs(0.),obs(0.))}
    assert summarize(rows, 'both')[-1]
    rows[2,0,0][2]['arms']['both']['scores'][1] = -.1
    assert not summarize(rows, 'both')[-1]
    rows[2,0,0][2]['arms']['both']['scores'][1] = .1
    rows[1,0,0][1]['arms']['both']['loss'] = .1
    assert not summarize(rows, 'both')[-1]
    rows[1,0,0][1]['arms']['both']['loss'] = -.1
    rows[1,0,0][1]['arms']['both']['scores'][0] = 1.
    assert not summarize(rows, 'both')[-1]


def test_production_exterior_excludes_both_regions(monkeypatch):
    from test_s3_positive import fixture
    from scripts import s3_arc_fixed as D
    rng, m, x = fixture()
    x[12] = 0.
    e, a, b = next(C.P.C.folds(m, [.24,.56]))
    image = rng.uniform(1.,20.,(m.f.n,m.f.n))
    spec = dict(max_sector_fraction=.25, min_overlap_difference=.01, min_grid_support=.5)
    settings = dict(widths=[], axes=1, spec=spec)
    monkeypatch.setattr(D.B.S, 'model', m, raising=False)
    for k,v in dict(settings=settings, grid=[0,1], bank=m.fields).items():
        monkeypatch.setattr(D.B, k, v, raising=False)
    monkeypatch.setattr(C.P, 'aperture', lambda *args:(e,a,b))
    def fit(model, outside, keep, normalize_mask):
        assert normalize_mask and not outside[~keep].any()
        np.testing.assert_array_equal(outside.ravel()[e], image.ravel()[e])
        return x, 3., dict(failed=False)
    monkeypatch.setattr(C.P.C.patch_prediction, 'fit', fit)
    p, q, _ = C.P.operators(m, x, 3.)
    state = (dict(peak=3.), (p, q, (p+q)@x[13:]), None)
    sel = C.P.direction(state, m.f.radius.ravel(), a, b, spec)
    ref = dict(fit=dict(failed=False), peak=3., directions=[dict(selection=sel)],
               masks=[np.flatnonzero(z).tolist() for z in (e,a,b)])
    before = D.fit(image, 0, ref)
    altered = image.copy()
    altered.ravel()[~e] = np.nan
    after = D.fit(altered, 0, ref)
    np.testing.assert_array_equal(before[4], after[4])
    np.testing.assert_array_equal(before[5][2], after[5][2])
