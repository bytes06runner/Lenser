"""Disjoint prediction windows covering the search annulus."""
import numpy as np


def sectors(model, annulus, pairs):
    f = model.f
    def pixel(z):
        return z.reshape(f.n, f.sampling, f.n, f.sampling).mean((1,3)).ravel()
    x,y = pixel(f.x),pixel(f.y)
    r = np.hypot(x,y)
    ring = (r>=annulus[0])&(r<=annulus[1])
    width = np.pi/pairs
    sector = np.floor(np.arctan2(y,x)/width+.5).astype(int)%(2*pairs)
    seen = np.zeros(len(r),dtype=int)
    masks = []
    for i in range(pairs):
        a,b = ring&(sector==i),ring&(sector==i+pairs)
        fa,fb = (model.blur[q].sum(0).A1>0 for q in (a,b))
        keep = model.blur@(fa|fb).astype(float)==0
        if not all(q.any() for q in (a,b,keep)) or (fa&fb).any():
            raise ValueError('invalid sector support')
        seen += a|b
        masks.append((keep,a,b))
    np.testing.assert_array_equal(seen, ring.astype(int))
    return masks


def scale_score(scores, mse, n, df):
    """Multivariate t log-density difference with a single scale per window."""
    total = n*mse
    if n<1 or df<=0 or mse<0 or not np.isfinite(scores).all():
        raise ValueError('invalid window')
    alt = total-2*np.asarray(scores)
    if (alt < -1.e-7).any():
        raise ValueError('negative alternate squared norm')
    return -.5*(df+n)*np.log1p(-2*np.asarray(scores)/(df+total))


def combine(records, arm, masks, df=None):
    out = []
    if any(r['fit']['failed'] for r in records):
        raise ValueError('incomplete ring')
    for r,(_,a,b) in zip(records,masks,strict=True):
        for d,t in zip(r['cut'],[a,b],strict=True):
            z = d[arm]
            s = np.asarray(z['scores'])
            out.append(s if df is None else scale_score(s,z['mse'],int(t.sum()),df))
    return np.mean(out,axis=0)
