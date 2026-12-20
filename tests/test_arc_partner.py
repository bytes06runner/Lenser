import numpy as np
import pytest
from scipy import sparse
from lenser import arc_partner as P
from test_s3_positive import fixture

SPEC = dict(max_sector_fraction=.25, min_overlap_difference=.01, min_grid_support=.5)


def test_reversing_both_orientations_and_support():
    p = sparse.csr_matrix([[3.,0.], [0.,1.], [3.,0.], [0.,0.]])
    m = sparse.csr_matrix([[0.,1.], [3.,0.], [0.,1.], [0.,0.]])
    a = np.arange(4)==0
    overlap, support, ts = P.overlaps(p,m,a,~a,4.)
    np.testing.assert_allclose(overlap,[1.,0.,0.])
    np.testing.assert_allclose(support,[1.,1.,0.])
    assert ts == 1.


def test_no_donor_fallback_and_matching_balance():
    light = np.arange(8.)
    weights = np.ones(8)
    v = np.array([1.,2.,3.,4.,5.,6.,2.,1.])
    high, low = P.match(light/8.,weights,1.,v,weights,SPEC)
    np.testing.assert_array_equal(high, [7,6])
    np.testing.assert_array_equal(low, [0,1])
    for z, support in [(weights,1.),(light/8.,0.)]:
        assert not P.match(z,weights,support,v,weights,SPEC)[0].size


def test_conditioning_covariance_score_and_absorbed_donor_signal():
    rng = np.random.default_rng(307)
    x,y = rng.normal(size=(2,10))
    d = rng.normal(size=(10,4))
    d[:,0] = 0.
    s,l = rng.normal(size=(2,10,3))
    v = np.eye(10)+s@s.T
    cov = v+l@l.T
    a = np.arange(10)%3==0
    b = np.arange(10)%3==1
    z = P.score(x,cov,v,d,y,a,b)
    op = np.eye(10)[a]-v[np.ix_(a,b)]@np.linalg.inv(v[np.ix_(b,b)])@np.eye(10)[b]
    change = op@d
    r = op@(y-x)
    c = op@cov@op.T
    direct = np.linalg.solve(c,change)
    np.testing.assert_allclose(z['scores'],((r[:,None]-.5*change)*direct).sum(0))
    np.testing.assert_allclose(z['energy'],(change*direct).sum(0))
    assert z['loss'] == pytest.approx((r@np.linalg.solve(c,r)+np.linalg.slogdet(c)[1])/(2*a.sum()))
    y[~(a|b)] = np.nan
    assert P.score(x,cov,v,d,y,a,b) == z


def test_held_counts_excluded_and_selection_frozen(monkeypatch):
    rng, model, x = fixture()
    x[12] = 0.
    e,a,b = next(P.C.folds(model,[.24,.56]))
    image = rng.uniform(1.,20.,(model.f.n,model.f.n))
    seen = []
    def fit(model,external,k,normalize_mask):
        seen.append(external)
        assert normalize_mask and np.all(external[~k]==0)
        return x,20.,dict(failed=False)
    monkeypatch.setattr(P.C.patch_prediction,'fit',fit)
    def calculate(image):
        state = P.prepare(model,image,(e,a,b),model.fields)
        return state[2],P.direction(state,model.f.radius.ravel(),a,b,SPEC)
    before,first = calculate(image)
    image.ravel()[~e] = np.nan
    after,second = calculate(image)
    assert first==second
    for u,v in zip(before,after,strict=True):
        np.testing.assert_array_equal(u,v)
    np.testing.assert_array_equal(*seen)
    with pytest.raises(ValueError):
        P.validate_masks(model.blur, e|b,a,b)


def test_high_ties_use_ascending_index_and_fallback_reuses_context():
    ov = np.array([.6, .6, .6, .6, .1, .1, .1, .1])
    high, low = P.match(ov,np.ones(8),1.,np.ones(8),np.ones(8),SPEC)
    np.testing.assert_array_equal(high,[0,1])
    assert len(set(low)) == 2 and set(low).issubset({4,5,6,7})
    a = np.array([True, True, False, False])
    x = sparse.eye(4,format='csr')
    post = (np.ones(4),np.eye(4),np.eye(4),np.ones((4,2)))
    state = (dict(peak=1.),(x,x*0.,np.ones(4)),post)
    result = P.evaluate(state,np.ones(4),np.ones(4),a,~a,SPEC)
    assert result['selection']['n'] == 0
    assert result['arms']['context'] == result['arms']['high'] == result['arms']['low']


def test_full_blur_footprints_and_guard():
    from types import SimpleNamespace
    from lenser.inference_gate import AngularFit
    from lenser.source_grid import optics
    f = AngularFit(.05,.087,1.,32,3)
    m = SimpleNamespace(f=f, blur=optics(f),cfg=dict(annulus_arcsec=[.65,1.55]))
    e,a,b = P.aperture(m, (.95,.25), 2, 4)
    assert np.any(~(e|a|b))
    for i,j in [(a,b),(e,a),(e,b)]:
        assert set(m.blur[i].indices).isdisjoint(m.blur[j].indices)


def test_average_before_max_and_no_selective_omission():
    def fold(*args):
        return dict(directions=[dict(arms=dict(high=dict(scores=x))) for x in args])
    folds = [fold([5.,4.,0.],[0.,4.,6.]),fold([3.,4.,1.],[1.,4.,2.])]
    z = P.average(folds,'high')
    np.testing.assert_allclose(z,[2.25,4.,2.25])
    assert z.argmax() == 1
    with pytest.raises(ValueError):
        P.average([fold([1.])],'high')


def test_extent_uses_nested_opposite_regions_and_excludes_blur():
    from types import SimpleNamespace
    from lenser.inference_gate import AngularFit
    from lenser.source_grid import optics
    from scripts.s3_arc_partner_extent import regions
    f = AngularFit(.05,.087,1.,32,3)
    model = SimpleNamespace(f=f, blur=optics(f),cfg=dict(annulus_arcsec=[.65,1.55]))
    pos = (.95,.25)
    _,a,b = P.aperture(model, pos, 2, 4)
    masks = regions(model, pos, a, b)
    sector,ring,crop = [set(np.flatnonzero(masks[k])) for k in ('sector','half_ring','half_crop')]
    assert sector < ring < crop
    assert set(model.blur[a].indices).isdisjoint(model.blur[masks['half_crop']].indices)
    with pytest.raises(ValueError):
        regions(model, pos, a, a|b)


def test_fixed_cross_stream_candidates_and_signed_terms():
    from scripts.s3_arc_partner_transfer import candidates, terms
    distance = [.5,.02,.04]
    assert candidates(distance,.3,[2.,8.,9.,3.,4.,8.]) == (4,3)
    assert candidates(distance,.3,[5.,8.,9.,3.,4.,8.]) == (4,0)
    with pytest.raises(ValueError):
        candidates(distance,.5,np.ones(6))
    assert terms([[1.,5.],[4.,6.]],[[4.,2.],[6.,2.]]) == (-4.,-2.,3.,1.,2.,3.,-1.)
    with pytest.raises(ValueError):
        terms([[1.,5.],[4.,6.]],[[4.,2.],[6.,-1.]])


def test_differential_search_removes_shared_template_offset_before_selecting():
    from scripts.s3_arc_partner_contrast import maps
    def views(offset):
        def arm(x):
            return dict(scores=np.add(x, offset))
        def direction(h, l):
            return dict(arms=dict(high=arm(h),low=arm(l)))
        return [dict(directions=[direction([9.,3.,5.],[8.,0.,4.]),
                                 direction([7.,5.,0.],[7.,1.,0.])])]
    base = maps(views(0.))
    assert base['high'].argmax() == 0
    assert base['contrast'].argmax() == 1
    np.testing.assert_allclose(base['contrast'], [.5,3.5,.5])
    np.testing.assert_allclose(maps(views([-3.,2.,12.]))['contrast'],base['contrast'])
    with pytest.raises(ValueError):
        maps([dict(directions=[])])


def test_half_ring_optical_guard_is_rebuilt():
    from types import SimpleNamespace
    from lenser.inference_gate import AngularFit
    from lenser.source_grid import optics
    from scripts.s3_arc_partner_wide import layout
    f = AngularFit(.05,.087,1.,32,3)
    m = SimpleNamespace(f=f, blur=optics(f),cfg=dict(annulus_arcsec=[.65,1.55]))
    narrow, old_a, old_b = P.aperture(m, (.95,.25), 2, 4)
    e,a,b,w = layout(m,(.95,.25),2,4)
    np.testing.assert_array_equal(a, old_a)
    np.testing.assert_array_equal(b, old_b)
    assert (b <= w).all() and (e <= narrow).all() and e.sum() < narrow.sum()
    assert (narrow & w).any()
    assert not set(m.blur[e].indices).intersection(m.blur[w].indices)


@pytest.mark.parametrize('available', [True, False])
def test_half_ring_same_fit_matched_budget_and_unavailable(monkeypatch, available):
    from types import SimpleNamespace
    from scripts import s3_arc_partner_wide as W
    i = np.arange(18)
    a, b, w = i==1, (i>=2)&(i<10), i>=2
    e = i==0
    model = SimpleNamespace(f=SimpleNamespace(radius=i))
    monkeypatch.setattr(W,'layout',lambda *args:(e,a,b,w))
    v = np.zeros(len(i))
    v[2] = .2 if available else 0.
    v[10:13] = [.6,.7,.9]
    plus = sparse.csr_matrix(np.c_[v,1.-v]*(~a)[:,None])
    minus = sparse.csr_matrix(np.c_[a,np.zeros(len(i))])
    cov = np.eye((a|w).sum())+.25
    post = (np.zeros(len(cov)),cov,cov,np.ones((len(cov),2)))
    calls = []
    def prepare(model, image, masks, fields, *, block):
        assert block
        calls.append(masks)
        return dict(peak=1.),(plus,minus,np.ones(len(i))),post
    monkeypatch.setattr(P,'prepare',prepare)
    out = W.evaluate(model, i.astype(float), None, None, dict(widths=2,axes=4,spec=SPEC))
    assert len(calls)==1
    np.testing.assert_array_equal(calls[0][2],w)
    for k in ('wide','narrow'):
        n = out[k]['selection']['n']
        assert n == (1 if available else (2 if k=='wide' else 0))
        if n:
            assert len(out[k]['selection']['low']['ids']) == n
            assert set(out[k]['arms']) == {'high','low'}
        else:
            assert out[k]['arms'] == {}
    chosen = out['wide']['selection']['high']['ids']
    assert chosen == ([12] if available else [12,11])
    ref = P.score(*post,i[~e],a[~e],np.isin(i[~e],chosen))
    assert out['wide']['arms']['high'] == ref


def test_missing_wide_comparison_must_have_empty_selection_and_no_scores():
    from scripts.s3_arc_partner_report import verify_selection
    empty = dict(ids=[],overlap=[],support=[],predicted=[],radius=[])
    d = dict(selection=dict(pool=4,n=0,high=empty,low=empty),arms={})
    verify_selection(d,{0,1,2,3},SPEC,fallback=False)
    with pytest.raises(ValueError):
        verify_selection(dict(d,arms={'high':{}}),{0,1,2,3},SPEC,fallback=False)
    d['selection']['low'] = dict(empty,ids=[1])
    with pytest.raises(ValueError):
        verify_selection(d,{0,1,2,3},SPEC,fallback=False)
