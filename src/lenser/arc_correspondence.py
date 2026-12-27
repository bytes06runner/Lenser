"""Development-only checks on fixed views. Supplied rays never enter prediction."""
import numpy as np
from scipy.spatial.distance import cdist

from lenser import arc_detail, arc_prediction, source_grid

MAPS = ('Fit', 'Extended', 'Smooth')


def footprint(op, coords, side, nodes, step):
    """Return unrenormalized source histograms and optical parity mixing."""
    u,v = coords
    if (u.shape!=v.shape or u.shape!=(side*side,) or nodes%2!=1 or step<=0
            or not np.isfinite([u,v]).all() or (op.data<0).any()):
        raise ValueError('bad ray geometry')
    used = np.unique(op.indices)
    b = op[:,used]
    mass = b.sum(axis=1).A1
    if (mass<=0).any():
        raise ValueError('empty optical support')
    parity = arc_prediction.parity(u,v,side)[used]
    mixed = ((b@parity.astype(float))>0)&((b@(~parity).astype(float))>0)
    hist = (b@source_grid.hats(u[used],v[used],nodes,step)).toarray()/mass[:,None]
    return hist,mixed


def overlaps(hist,split):
    if not 0<split<len(hist):
        raise ValueError('bad split')
    mass = hist.sum(axis=1)
    dist = cdist(hist[:split],hist[split:],'cityblock')
    return .5*(mass[:split,None]+mass[None,split:]-dist)


def maps(model,ids,split,fit,smooth,old):
    op = model.blur[ids]
    largest = max(abs(axis[op.indices]).max() for coords in (fit,smooth) for axis in coords)
    extended = max(model.n,2*int(np.ceil(largest/model.step))+3)
    side = model.f.n*model.f.sampling
    out = {}
    for name,coords,size in zip(MAPS,(fit,fit,smooth),(model.n,extended,extended),strict=True):
        h,mixed = footprint(op,coords,side,size,model.step)
        hits = overlaps(h,split)
        mass = h.sum(axis=1)
        if name=='Fit':
            np.testing.assert_allclose(hits,old,rtol=1e-9,atol=1e-10)
        else:
            np.testing.assert_allclose(mass,1.,rtol=0,atol=1e-10)
        out[name] = hits,np.maximum(1.-mass,0.),mixed
    if (out['Extended'][0]<old-1e-10).any():
        raise ValueError('padding reduced support')
    return out


def partners(hits,cfg):
    best = hits.max(axis=1)
    near = abs(hits-best[:,None])<=cfg['change_tolerance']
    covered = best>=cfg['overlap_minimum']
    valid = covered & (near.sum(axis=1)==1)
    return covered,np.where(valid,hits.argmax(axis=1),-1)


def match(mapping,reverse,ids,n,side,cfg):
    """Donor columns, validation rows. Keep unavailable assignments explicit."""
    t,v = (slice(n,None),slice(n)) if reverse else (slice(n),slice(n,None))
    record,indices = {},{}
    for name,(hits,lost,mixed) in mapping.items():
        view = hits if reverse else hits.T
        ok,idx = partners(view,cfg)
        record[name] = dict(covered=int(ok.sum()),lost=float(lost[v].mean()),
                            mixed=int(mixed[v].sum()),unique=int((idx>=0).sum()),
                            overlap=float(view.max(axis=1).mean()))
        indices[name] = idx
    a,b = indices['Extended'],indices['Smooth']
    both = (a>=0)&(b>=0)
    eq = (a==b)&both
    grid = np.column_stack(np.unravel_index(ids[t],(side,side)))
    dist = np.linalg.norm(grid[a[both]]-grid[b[both]],axis=1)
    return dict(maps=record,size=len(a),both=int(both.sum()),same=int(eq.sum()),
                fit_only=int(((a>=0)&(b<0)).sum()),smooth_only=int(((a<0)&(b>=0)).sum()),
                distance_sum=float(dist.sum()),extended=a.tolist(),smooth=b.tolist())


def density(k,r):
    """Total quadratic form and log determinant from independent solves."""
    spectrum = np.linalg.eigvalsh(k)
    if not np.isfinite(spectrum).all() or spectrum.min()<=0:
        raise ValueError('invalid covariance')
    return np.array([r@np.linalg.solve(k,r),np.log(spectrum).sum()])


def prediction(k,r,n):
    """Uses only donor observations for the conditional mean."""
    mean,c = arc_detail.conditional(k,r[:n])
    prec = np.linalg.inv(k)
    alt = -np.linalg.solve(prec[n:,n:],prec[n:,:n]@r[:n])
    np.testing.assert_allclose(mean,alt,rtol=1e-7,atol=1e-6)
    return mean,c


def check_score(k,r,n,noise,ref):
    if not 0<n<len(r) or noise.shape!=r[n:].shape:
        raise ValueError('wrong validation size')
    mu,c = prediction(k,r,n)
    err = r[n:]-mu
    L = np.linalg.cholesky(c)
    z = np.linalg.solve(L,err)
    q,logdet = z@z,2*np.log(np.diag(L)).sum()
    delta = density(k,r)-density(k[:n,:n],r[:n])
    np.testing.assert_allclose([q,logdet],delta,rtol=1e-7,atol=1e-6)
    size = len(err)
    out = dict(mse=float(err@err/size),Q=float(q/size),L=float(logdet/size),
               nll=float(.5*((q+logdet)/size+np.log(2*np.pi))))
    np.testing.assert_allclose([out['mse'],out['nll']],ref,rtol=1e-7,atol=1e-8)
    for label,res,eps in [('mse',err,noise),('Q',z,np.linalg.solve(L,noise))]:
        clean = res-eps
        terms = np.array([clean@clean,eps@eps,2*clean@eps])/size
        np.testing.assert_allclose(terms.sum(),out[label],rtol=1e-9,atol=1e-8)
        out[label+'_parts'] = terms.tolist()
    return out
