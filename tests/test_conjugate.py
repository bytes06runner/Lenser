from types import SimpleNamespace

import numpy as np
import pytest
import torch
from scipy.spatial.distance import cdist

from lenser.conjugate import contrast, geometry, match, robust_gain
from scripts import s3_sensitivity as s

DEVICES = ['cpu'] + (['mps'] if torch.backends.mps.is_available() else [])


@pytest.mark.parametrize('device',DEVICES)
def test_fold_maps_mirror_pixels_and_preserves_surface_brightness(device):
    n,k = 18,2
    x,y = np.meshgrid((np.arange(n*k)+.5)/k-n/2,(np.arange(n*k)+.5)/k-n/2)
    f = SimpleNamespace(n=n,sampling=k,x=x.ravel(),y=y.ravel())
    xy,uv,j = geometry(f.x,f.y**2/n,f)
    pairs = match(xy,uv,j,4,.5,device)
    a,b = pairs.T
    assert len(a)>0 and len(np.unique(pairs))==pairs.size
    assert np.all((j[a]>0)&(j[b]<0))
    np.testing.assert_allclose(uv[a],uv[b])
    assert np.all(np.linalg.norm(xy[a]-xy[b],axis=1)>=4)
    w = np.linspace(.3,2.,n*n)
    signal = w*np.sin(uv.sum(1))
    np.testing.assert_allclose(contrast(signal[:,None],w,pairs),0,atol=1.e-12)
    signal[a] += 1.
    assert (contrast(signal[:,None],w,pairs)>0).all()


@pytest.mark.parametrize('device',DEVICES)
def test_random_matches_agree_with_double_precision(device):
    rng = np.random.default_rng(88)
    xy,uv = rng.normal(size=(2,120,2))
    sign = rng.choice([-1,1],size=len(xy))
    a,b = np.flatnonzero(sign>0), np.flatnonzero(sign<0)
    d = cdist(uv[a],uv[b])
    d[cdist(xy[a],xy[b])<1.] = np.inf
    expected = [(a[i],b[j]) for i,j in enumerate(d.argmin(1)) if d[i,j]<=.5 and d[:,j].argmin()==i]
    np.testing.assert_array_equal(match(xy,uv,sign,1.,.5,device),expected)


@pytest.mark.parametrize('device',DEVICES)
def test_gain_rejects_lens_direction_and_agrees_with_student_density(device):
    from scipy.stats import t
    rng = np.random.default_rng(123)
    lens = rng.normal(size=(55,3))
    q,_ = np.linalg.qr(lens)
    template = rng.normal(size=(55,4))
    r = template[:,1] + lens@np.ones(3)
    rows = np.column_stack([r,lens,template])
    projected = np.column_stack([r,template])
    projected -= q@(q.T@projected)
    clean = projected[:,:1]
    truth = (t.logpdf(clean-projected[:,1:],df=4)-t.logpdf(clean,df=4)).sum(0)
    result = robust_gain(rows,3,4,device)
    np.testing.assert_allclose(result,truth,rtol=1.e-5,atol=1.e-5)
    assert result.argmax()==1
    assert robust_gain(rows[:2],3,4,device) is None


def test_freshness_and_streams():
    cfg = s.plan(conjugate=True)['config']
    prior = s.previous(cfg)
    assert all(any(previous==s.read_results(path)['results']['rows'] for previous in prior)
               for path in (s.PRIOR,s.SECOND,s.REPEATED))
    with pytest.raises(ValueError):
        s.plan(repeat=True,conjugate=True)


def test_different_footprints_can_generate_residuals_without_halos():
    from scipy.ndimage import gaussian_filter1d
    # Two branches map to identical centres, with different local magnification.
    x = np.arange(-12.,13.)
    profiles = [np.exp(-.5*(x*scale)**2) for scale in (.5,-2.)]
    assert profiles[0][12]==profiles[1][12]
    blurred = [gaussian_filter1d(z,1.)[12] for z in profiles]
    assert blurred[0]>blurred[1]


def test_signal_cancels_shared_component_and_projects_lens_changes():
    from scripts.s3_arc_replay import signal
    pairs = np.arange(8).reshape(-1,2)
    shift = np.column_stack([np.arange(8.),np.array([1,2,2,1,3,4,5,6])])
    w = np.ones(8)
    lens = np.eye(8,1)
    out = signal(shift,np.zeros(8),w,lens,pairs)
    assert np.all(np.array(out['paired'])<=np.array(out['full']))
    np.testing.assert_allclose(out['projected'],np.sqrt([1.5,1.5]))
    np.testing.assert_array_equal(out['bias'],[0.,0.])


def test_rank_excludes_same_scene_and_shares_ties():
    from scripts.s3_arc_report import rate, paired
    a = np.array([1.,3.,1.,4.])
    b = np.array([2.,3.,3.,1.])
    expected = [float(x>y)+.5*(x==y) for i,x in enumerate(b) for j,y in enumerate(a) if i!=j]
    assert rate(a,b)==pytest.approx(np.mean(expected))
    assert paired(a>0,b>0)==(0,0,1.)
    with pytest.raises(ValueError):
        rate(a[:1],b[:1])


def test_cutoff_certificate_includes_calibration_uncertainty():
    from scripts.s3_arc_report import stable_cutoff
    cal = np.array([[1.,.1],[2.,.1],[3.,.1]])
    assert stable_cutoff(cal,np.array([[2.4,.1]]),1)
    assert not stable_cutoff(cal,np.array([[2.15,.1]]),1)
    cal[0,1]=1.
    assert not stable_cutoff(cal,np.array([[3.,.1]]),1)


def test_pair_basis_preserves_signal_norm_and_lens_projection():
    from lenser.conjugate import rotate
    rng = np.random.default_rng(41)
    z = rng.standard_normal((29,8))
    w = rng.lognormal(size=len(z))
    pairs = rng.permutation(len(z))[:20].reshape(-1,2)
    y = rotate(z,w,pairs)
    np.testing.assert_allclose(z.T@z,y.T@y,atol=1.e-12)
    np.testing.assert_allclose(y[pairs[:,0]],contrast(z,w,pairs))
    def remove(mat):
        b,v = mat[:,:3],mat[:,3:]
        return v-b@np.linalg.lstsq(b,v,rcond=None)[0]
    np.testing.assert_allclose(remove(y),rotate(remove(z),w,pairs),atol=1.e-12)
    with pytest.raises(ValueError):
        rotate(z,w,np.vstack([pairs,pairs[0]]))


def test_new_sample_excludes_all_arc_rows():
    cfg = s.plan(basis=True)['config']
    assert s.previous(cfg)[-4]==s.read_results(s.ARC_RESULT)['results']['rows']
    assert set(s.methods(cfg))-set(s.methods(s.plan(conjugate=True)['config']))=={
        'basis','rolled_basis','unrotated'}
