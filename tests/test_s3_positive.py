import numpy as np
import pytest

pytest.importorskip('numba')
pytest.importorskip('scipy')
pytest.importorskip('sklearn')
pytest.importorskip('lenstronomy')
from types import SimpleNamespace
from lenser.positive_refit import PositiveRefit, _sample, smoothness
from lenser.source_grid import hats
from lenser.joint_light import JointLight
from lenser.inference_gate import AngularFit
from scripts import s3_positive as P


def fixture():
    f = AngularFit(.08, .151, 32., 8, 30)
    rng = np.random.default_rng(34)
    scan = SimpleNamespace(fit=f, fields=rng.normal(size=(2, len(f.x), 4))*.003)
    cfg = dict(P.plan()['plan'], nodes=15, spacing=.075)
    model = PositiveRefit(JointLight(scan, cfg), cfg)
    x = np.r_[.024, -.014, .54, .01, -.03, rng.uniform(-.01, .01, 6),
              .12, .35, rng.uniform(.01, .8, model.n**2)]
    return rng, model, x


def test_sampler_and_adjoint():
    rng, m, x = fixture()
    a, b = rng.uniform(-.75, .75, (2, 350))
    v = rng.normal(size=len(a))
    matrix = hats(a, b, m.n, m.step)
    for reverse in (True, False):
        out = _sample(a, b, m.n, m.step, x[13:], v, reverse)
        expected = matrix.T@v if reverse else matrix@x[13:]
        np.testing.assert_allclose(out, expected, atol=1.e-12)


def test_nonlinear_gradient_and_optics():
    rng, m, x = fixture()
    obs = rng.random(m.f.n**2)
    w = rng.uniform(1., 2., len(obs))
    field = m.fields[0]
    value, gradient = m.loss(x, field, obs, w)
    def direct(p):
        u, v, _ = m.joint.rays(np.r_[np.zeros(4), p[:12]])
        h = hats(u-p[12]*field[0], v-p[12]*field[1], m.n, m.step)
        residual = (m.f.project(h@p[13:]).ravel()-obs)*w
        return .5*(residual@residual)+smoothness(p[13:], m.n, m.cfg['smooth_width'])[0]
    assert value == pytest.approx(direct(x), abs=1.e-9)
    for d in [*np.eye(len(x))[:13], *rng.normal(size=(4, len(x)))]:
        eps = 1.e-7
        numerical = (direct(x+eps*d)-direct(x-eps*d))/(2*eps)
        assert gradient@d == pytest.approx(numerical, abs=3.e-5, rel=2.e-6)


def test_no_halo_restricts_amplitude_and_keeps_source_nonnegative():
    rng, m, x = fixture()
    obs = rng.normal(size=m.f.n**2)
    for k in [None, 0]:
        fitted, row = m.solve(x, k, obs, np.ones_like(obs), 8)
        assert (fitted[13:] >= 0).all()
        assert 0 <= row['strength'] <= (0 if k is None else m.cfg['max_strength'])


def test_alarm_lock_and_insufficient_groups():
    cfg = dict(cal_groups=5, calibration_flags=1)
    cal = [{arm:dict(score=i) for arm in P.ARMS} for i in range(5)]
    assert P.lock(cal, cfg) == dict.fromkeys(P.ARMS, 3.)
    with pytest.raises(ValueError, match='incomplete'):
        P.lock(cal[:-1], cfg)
    with pytest.raises(ValueError, match='ambiguous'):
        P.lock([cal[0]]*5, cfg)


def test_joint_and_calibration_failures_are_counted():
    from scripts.s3_positive_report import reliability
    def record(status=0, failed=False, score=1.):
        t = dict(status=status)
        return dict(initial=t, null=t, retry=t, trials=[t], start_failed=failed,
                    refit=dict(position=[0., 0.], score=score))
    def group(neg, pos):
        return {view:dict(scores=[neg,pos], scene=dict(position=[0.,0.])) for view in P.VIEWS}
    cfg = dict(max_failed_fraction=.1, groups=1, cal_groups=1, localization=.3)
    run = dict(cal=[group(record(),record())], rows=[group(record(score=0.),record())],
               cuts=dict(refit=.5))
    assert reliability(run,cfg)[2]
    run['cal'][0]['cosmos']['scores'][0] = record(status=1)
    assert not reliability(run,cfg)[2]
    run['cal'][0]['cosmos']['scores'][0] = record()
    run['rows'] = [group(record(score=0.),record(failed=True))]
    counts, strict, ok = reliability(run,cfg)
    assert not ok and counts['cosmos injected'] == 1 and strict['cosmos']['located'] == 0
    run['rows'] = [group(record(), record(score=0.))]
    assert reliability(run,cfg)[1]['cosmos']['near'] == 0


def test_strength_control_and_failures():
    from scripts import s3_strength as S
    meta = S.plan()
    assert meta['small']['scan']['mass'] < meta['long']['scan']['mass']
    assert meta['small']['max_strength'] < meta['long']['max_strength']
    def record(z,failed):
        t = dict(status=0,cost=2.,upper=False)
        return dict(refit=dict(score=z,position=[.1,.1]),trials=[t],
                    null=t, retry=t, initial=t, start_failed=failed)
    pair = [record(.1,False),record(.9,True)]
    e = S.events(pair,[0.,0.],.3,.3)
    assert e['located'] and not e['complete_hit'] and not e['quiet']
    pair[1]['start_failed'] = False
    assert S.events(pair,[0.,0.],.3,.3)['quiet']
    pair[0]['retry']['status'] = 1
    assert not S.events(pair,[0.,0.],.3,.3)['quiet']


def test_public_search_audits_replay():
    from scripts import s3_positive_report, s3_positive_audit, s3_positive_relative, s3_positive_positions
    for module in (s3_positive_report, s3_positive_audit, s3_positive_relative, s3_positive_positions):
        name = module.__name__.split('.')[-1].replace('s3_', 'P6_').removesuffix('_report')
        assert module.report() == (P.ROOT/'docs/generated'/f'{name}.md').read_text()
    np.testing.assert_allclose(s3_positive_audit.holm([.03,.03,.001]),[.06,.06,.003])
    with pytest.raises(ValueError):
        s3_positive_relative.peak([2.,2.])


def test_shared_null_independent_of_template():
    from copy import deepcopy
    rng, m, x = fixture()
    m.joint.scan.grid = rng.normal(size=(4, 2))
    m.cfg.update(initial_steps=25, refine_steps=8)
    other = deepcopy(m)
    other.fields *= .4
    other.hi[12] = 1.5
    params = np.r_[6., 5., 0., 6., x[:12]]
    image = rng.uniform(1., 440., size=(m.f.n, m.f.n))
    first, second = [model.fit_null(image, params) for model in (m, other)]
    for a,b in zip(first[:3],second[:3]):
        np.testing.assert_array_equal(a,b)
        assert not a.flags.writeable
    assert first[3:] == second[3:]
    a,b = m.search(first), other.search(first)
    assert all(a[k]==b[k] for k in ('rms','initial','null'))
    assert a['ranking'] != b['ranking']
    changed = first[2].copy()
    changed[0] += .01
    with pytest.raises(ValueError, match='changed no-halo'):
        other.search((*first[:2],changed,*first[3:]))


def test_shared_search_order_and_null_retry():
    from copy import deepcopy
    rng, m, x = fixture()
    m.joint.scan.grid = rng.normal(size=(4, 2))
    m.cfg.update(initial_steps=14, refine_steps=10)
    other = deepcopy(m)
    other.fields *= .35
    obs = rng.uniform(10., 390., size=(m.f.n, m.f.n))
    shared = m.fit_null(obs, np.r_[6., 5., 0., 6., x[:12]])
    first, second = m.search(shared), other.search(shared)
    assert other.search(shared) == second and m.search(shared) == first
    for model in (m,other):
        for row in model.search(shared)['trials']:
            assert np.isfinite(row['projected_inf'])
    _, a = m.solve(x,None,shared[0],shared[1],10)
    _, b = other.solve(x,None,shared[0],shared[1],10)
    assert a == b


def test_verify_search_requires_reference_only_for_original():
    from scripts.s3_positive_report import verify_score
    cfg = dict(shortlist=1, max_strength=4.)
    grid = np.array([[0.,1.],[1.,0.]])
    null = dict(cost=5.,strength=0.)
    s = dict(initial=null,null=null,retry=null,ranking=[1.,2.],rms=1.,
             trials=[dict(cost=3.,strength=.2,index=1)],
             screen=dict(score=2.,position=[1.,0.]),refit=dict(score=2.,position=[1.,0.]))
    verify_score(s,grid,cfg,require_source=False)
    with pytest.raises(KeyError):
        verify_score(s,grid,cfg)
    s['null'] = dict(cost=4.,strength=.1)
    with pytest.raises(ValueError,match='nonzero null'):
        verify_score(s,grid,cfg,require_source=False)


def test_position_contrast_matches_explicit_pairing():
    from scripts.s3_position_contrast import contrast
    grid = np.eye(2)
    z = np.array([[[7.,0.],[8.,4.]],[[0.,0.],[0.,0.]],[[1.,2.],[3.,2.]]])
    target = grid[[1,1,0]]
    draws = np.array([[0,1,2],[2,1,0]])
    result = contrast(grid,target,z,.1,draws)
    assert (result['blind'],result['matched'],result['gain'],result['loss']) == (1,2,1,0)
    hits = []
    for i in range(3):
        for j in range(3):
            if i!=j:
                change = z[i,1]-z[j,0]
                hits.append(change.max()>0 and np.array_equal(grid[change.argmax()],target[i]))
    assert result['other'] == pytest.approx(np.mean(hits))
    assert result['lower'] == pytest.approx(1/3)
    with pytest.raises(ValueError,match='invalid'):
        contrast(grid,target,z[:2],.1,draws)


def test_strength_and_position_contrast_replay():
    from scripts import s3_strength_report as strength, s3_position_contrast as contrast
    assert strength.report() == (P.ROOT/'docs/generated/P6_strength.md').read_text()
    assert contrast.report() == (P.ROOT/'docs/generated/P6_position_contrast.md').read_text()


def test_crossed_noise_pairs_and_galaxy_weights():
    from scripts.s3_contrast_noise import compare
    z = np.array([[[[0.,6.],[2.,6.]],[[6.,0.],[8.,0.]]],
                  [[[1.,1.],[1.,2.]],[[1.,1.],[1.,2.]]]])
    xy = np.eye(2)
    d = compare(z,xy,xy,.1,np.array([[0,0],[0,1],[1,1]]))
    assert d['counts']==dict(blind=[1,2],matched=[2,2],independent=[1,2],null=[0,1])
    assert d['contrasts']['matched-independent']['change']==.25
    with pytest.raises(ValueError):
        compare(z[:1],xy,xy,.1,np.array([[0]]))


def test_noise_archive_replay_and_duplicate_rejection():
    from scripts import s3_contrast_noise_report as report
    assert report.report() == (P.ROOT/'docs/generated/P6_contrast_noise.md').read_text()
    run, meta, _ = report.load('contrast_noise')
    pair = run['rows'][0]['pairs']
    pair[1][0]['image'] = pair[0][0]['image']
    with pytest.raises(ValueError, match='duplicate observation'):
        report.N.summary(run['rows'],meta['config'],run['grid'])
