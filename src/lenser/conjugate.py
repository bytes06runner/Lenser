"""Opposite-parity arc contrasts inside one observation."""
import numpy as np
import torch


def centres(values, fit):
    return values.reshape(fit.n,fit.sampling,fit.n,fit.sampling).mean((1,3))


def geometry(u, v, fit):
    """Detector and fitted source coordinates in native pixel units."""
    x, y = centres(fit.x,fit), centres(fit.y,fit)
    step = x[0,1]-x[0,0]
    a,b = centres(u,fit)/step, centres(v,fit)/step
    ay,ax = np.gradient(a)
    by,bx = np.gradient(b)
    jac = ax*by-ay*bx
    return (np.column_stack([x.ravel(),y.ravel()])/step,
            np.column_stack([a.ravel(),b.ravel()]),jac.ravel())


def match(xy, uv, jac, separation, tolerance, device):
    """Mutual nearest neighbours across parity, with disjoint pixel indices."""
    if (len(jac)!=len(xy) or xy.shape!=uv.shape or xy.shape!=(len(jac),2)
            or not np.isfinite(np.column_stack([xy,uv,jac])).all()
            or min(separation,tolerance)<=0):
        raise ValueError('invalid geometry')
    a,b = np.flatnonzero(jac>0), np.flatnonzero(jac<0)
    if not len(a) or not len(b):
        return np.empty((0,2),dtype=int)
    def distance(z):
        left,right = [torch.as_tensor(z[idx],device=device,dtype=torch.float32) for idx in (a,b)]
        return ((left[:,None,:]-right[None,:,:])**2).sum(-1)
    ds = distance(uv)
    ds.masked_fill_(distance(xy)<separation**2,torch.inf)
    v, ab = ds.min(1)
    ba = ds.argmin(0)
    i = np.flatnonzero((v.cpu().numpy()<=tolerance**2) &
                       (ba.cpu().numpy()[ab.cpu().numpy()]==np.arange(len(a))))
    return np.column_stack([a[i],b[ab.cpu().numpy()[i]]])


def contrast(values, weight, pairs):
    """Convert whitened rows back to common flux units before differencing."""
    i,j = pairs.T
    sigma = 1./weight
    scale = np.hypot(sigma[i],sigma[j])
    return (values[i]*sigma[i,None]-values[j]*sigma[j,None])/scale[:,None]


def robust_gain(rows, n_lens, df, device):
    """Remove shared lens directions, then score unit-strength deflections."""
    if df<=0 or not np.isfinite(rows).all():
        raise ValueError('invalid contrast')
    lens = rows[:,1:1+n_lens]
    z = rows[:,[0,*range(1+n_lens,rows.shape[1])]]
    # Small rank-revealing least squares uses double precision.
    coef,_,rank,_ = np.linalg.lstsq(lens,z,rcond=None)
    if len(rows)<=rank:
        return None
    proj = torch.as_tensor(z-lens@coef,dtype=torch.float32,device=device)
    residual, temp = proj[:,:1],proj[:,1:]
    def cost(x):
        return (df+1)/2 * torch.log1p(x.square()/df)
    return (cost(residual)-cost(residual-temp)).sum(0).cpu().numpy().astype(float)


def rotate(values, weight, pairs):
    """Complete each pair difference to an orthogonal basis, retaining all rows."""
    i,j = pairs.T
    if len(np.unique(pairs))!=pairs.size or np.any(weight<=0):
        raise ValueError('non-disjoint pairs or invalid noise')
    sigma = 1./weight
    norm = np.hypot(sigma[i],sigma[j])
    out = values.copy()
    out[i] = contrast(values,weight,pairs)
    out[j] = (sigma[j,None]*values[i]+sigma[i,None]*values[j])/norm[:,None]
    return out


def scan(fit, u, v, w, residual, lens, templates, cfg, *, keep_common=False):
    xy,uv,jac = geometry(u,v,fit)
    separation = cfg['min_separation_fwhm']*fit.sigma*np.sqrt(8*np.log(2))
    pairs = match(xy,uv,jac,separation,cfg['max_source_pixels'],cfg['device'])
    values = np.column_stack([residual,lens,templates])
    maps = {}
    for name, order in [('arc',pairs),('scrambled',np.column_stack(
            [pairs[:,0],np.roll(pairs[:,1],len(pairs)//2)]))]:
        z = contrast(values,w,order)
        result = robust_gain(z,lens.shape[1],cfg['student_df'],cfg['device'])
        if result is None:
            raise ValueError('insufficient independent pairs for lens projection')
        maps[name] = result
        if keep_common:
            key = 'basis' if name=='arc' else 'rolled_basis'
            maps[key] = robust_gain(rotate(values,w,order),lens.shape[1],cfg['student_df'],cfg['device'])
    if keep_common:
        maps['unrotated'] = robust_gain(values,lens.shape[1],cfg['student_df'],cfg['device'])
    return maps, dict(pairs=pairs.tolist(), count=len(pairs), device=cfg['device'],
                      median_offset=float(np.median(np.linalg.norm(uv[pairs[:,0]]-uv[pairs[:,1]],axis=1))))
