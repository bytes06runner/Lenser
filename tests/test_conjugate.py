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
