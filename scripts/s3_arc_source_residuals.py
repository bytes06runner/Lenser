"""D-399. Signed projections and nonlinear margins at frozen D-398 fits."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_source_cubic_report as R

W, profile = R.W, R.X.A.profile
line,fmt,count = W.line,W.fmt,W.count
MODES = ('Isolated','Smooth','Noise','Both')


def separate(pair,j):
    if len(pair)!=2:
        raise ValueError('missing exposure fit')
    smooth,signal,noise,cost = np.mean([v['terms'] for v in pair],axis=0)
    e = -2*cost
    if not np.isfinite(e).all() or np.any(e<=0):
        raise ValueError('invalid energy')
    q = np.array([signal,signal+smooth,signal+noise,signal+smooth+noise])
    total = np.mean([v['scores'] for v in pair],axis=0)-cost
    independently = total-np.array([noise+smooth,noise,smooth,np.zeros_like(noise)])
    np.testing.assert_allclose(q,independently,atol=1e-8,rtol=1e-8)
    normed = np.array([signal,smooth,noise])/np.sqrt(e)
    maps = profile(q,np.broadcast_to(e,q.shape))
    np.testing.assert_allclose(maps[-1],R.F.measured(pair),rtol=1e-8,atol=1e-8)
    np.testing.assert_allclose(maps[-1],.5*normed.sum(axis=0).clip(min=0)**2,atol=1e-8,rtol=1e-8)
    rivals = [k for k in range(len(e)) if j!=k]
    margin = maps[:,j]-maps[:,rivals].max(axis=1)
    return dict(q=q[:,j],normed=normed,margin=margin,rivals=W.peaks(maps[-1],rivals),
                winners=[W.peaks(v,range(len(e))) for v in maps],maps=maps)


def contrasts(m):
    base,smooth,noise,both = m
    s0,s1 = smooth-base,both-noise
    n0,n1 = noise-base,both-smooth
    np.testing.assert_allclose(s1-s0,n1-n0,atol=1e-12,rtol=1e-12)
    return s0,s1,n0,n1,s1-s0


def records():
    previous = {r['label']:r for r in R.records()}
    for row in R.D.read_results(R.C.PATH)['results']['rows']:
        if not row['scene']:
            continue
        z, = row['records']
        label = f"{row['galaxy']}/{z['site']}"
        ref = previous.pop(label)
        j = ref['j']
        for arm,pair in z['scores'].items():
            v = separate(pair,j)
            old = ref[arm]['Profile']
            if v['winners'][-1]!=old['winners'] or v['rivals']!=old['rivals']:
                raise ValueError('different winners')
            np.testing.assert_array_equal(np.argsort(v['maps'][-1]),np.argsort(R.F.measured(pair)))
            np.testing.assert_allclose(v['margin'][-1],old['margin'],rtol=1e-8,atol=1e-8)
            yield dict(site=label,near=ref['near'],arm=arm,j=j,**v)
    if previous:
        raise ValueError('incomplete site list')


def report(rows):
    print('# D-399 · Which errors remain in the halo score?\n')
    print('[Plan](../research/P6_arc_source_residuals.md) · [Archive](../../results/p6/s3_arc_source_cubic_v1.json) · '
          '[Reconstruction](P6_arc_source_cubic.md)\n')
    print('All rows retain the injected signal. The labels specify which error terms remain. '
          'Both is the measured score. Every replay retains the noisy fit. Margins compare '
          'the nearest trial with the strongest other trial after profiling. Ties include any '
          'shared first place. A nonpositive nearest projection produces a zero score.\n')
    line('Basis','Errors kept','Nearby wins','Ties','Nonpositive nearest')
    line('---','---','---:','---:','---:')
    for a in R.C.ARMS:
        g = [r for r in rows if r['near'] and r['arm']==a]
        for i,name in enumerate(MODES):
            line(a,name,count([r['winners'][i]==[r['j']] for r in g]),
                 count([len(r['winners'][i])>1 for r in g]),count([r['q'][i]<=0 for r in g]))
    W.title('All injected sites')
    print('The first group gives margins. The second gives changes on adding smooth error (S) '
          'or direct noise (N), with the other absent or present. Interaction is the difference '
          'between those conditional changes. It includes changes of competing trial.\n')
    line('Site','Nearby','Basis',*MODES,'S alone','S after N','N alone','N after S','Interaction')
    line('---','---','---',*(['---:']*9))
    for r in rows:
        m = r['margin']
        line(r['site'],r['near'],r['arm'],*map(fmt,m),*map(fmt,contrasts(m)))
    W.title('Nearby signed projections')
    print('Each term is divided by the square root of the averaged template energy. '
          'The measured score is half the square of the positive part of the total. '
          'Rivals are the strongest alternatives on the measured map. The units are '
          'model-dependent and have no calibrated significance.\n')
    line('Site','Basis','Role','Trial','Signal','Smooth','Noise','Total')
    line('---','---','---',*(['---:']*5))
    for r in rows:
        if r['near']:
            for j in [r['j'],*r['rivals']]:
                x = r['normed'][:,j]
                line(r['site'],r['arm'],'Nearest' if j==r['j'] else 'Rival',j,*map(fmt,x),fmt(sum(x)))


if __name__=='__main__':
    report(list(records()))
