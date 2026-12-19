"""Isothermal constraint and a second start for the original free-slope model."""
from copy import copy
import numpy as np
from scipy import sparse

from lenser import arc_context as C


def restricted(model):
    alt = copy(model)
    alt.lo, alt.hi = model.lo.copy(), model.hi.copy()
    # x[11] is the deviation of the radial exponent from isothermal.
    alt.lo[11] = alt.hi[11] = 0.
    return alt


def refit(model, image, outside, initial, peak):
    """Keep the exterior counts, scale, weights and all other bounds unchanged."""
    mask = outside.reshape(image.shape)
    obs = np.where(mask,image,0.)
    from scipy.ndimage import gaussian_filter
    norm = gaussian_filter(mask.astype(float),1.)
    mu = np.divide(gaussian_filter(obs,1.),norm,out=np.zeros_like(obs),where=norm>0)
    weight = outside*peak/np.sqrt(model.f.sky**2+np.maximum(mu.ravel(),0.))
    data = obs.ravel()/peak
    alt = restricted(model)
    start = initial.copy()
    start[11] = 0.
    args = (None,data,weight,model.cfg['initial_steps'])
    iso,rec = alt.solve(start,*args)
    if iso[11]!=0 or iso[12]!=0:
        raise ValueError('constraint violated')
    rec['lens_bound'] = bool(np.any((iso[:11]<=model.lo[:11]+1.e-9)|(iso[:11]>=model.hi[:11]-1.e-9)))
    free,other = model.solve(iso,*args)
    if free[12]!=0:
        raise ValueError('nonzero halo')
    return (iso,rec),(free,other)


def score(model, image, masks, fields, x, peak, *, constrained):
    e,a,b = masks
    y = image.ravel()
    plus,minus,j = C.operators(model,x,peak)
    if constrained:
        if x[11]!=0:
            raise ValueError('wrong reference')
        j = j[:,:-1]
    src = plus+minus
    prior = C.precision(model.n,model.cfg['smooth_width'])
    design = sparse.hstack([src,j],format='csr')
    penalty = sparse.block_diag([prior,sparse.csc_matrix((j.shape[1],)*2)])
    var = model.f.sky**2+abs(src@x[13:])
    within = C.predict(src,prior,e,a|b,y,var)[1]
    post = C.predict(design,penalty,e,a|b,y,var)
    t = C.templates(model,x,peak,fields)
    arms = C.experiment(post,y,masks,t,within=within)
    return [d['matched'] for d in arms]


def evaluate(model, image, masks, fields):
    """No true lens, halo, companion, source ID or paired information."""
    e = masks[0]
    x,peak,orig = C.patch_prediction.fit(model,image,e.reshape(image.shape),normalize_mask=True)
    if orig['failed']:
        raise ValueError('original fit failed')
    (iso,rec),(free,other) = refit(model,image,e,x,peak)
    out = dict(initial=orig, isothermal=rec, restart=other, initial_slope=float(x[11]),
               restart_slope=float(free[11]))
    out['selected'] = 'restart' if (not rec['status'] and not other['status'] and
                                   other['cost']<orig['final']['cost']) else 'original'
    out['original'] = score(model,image,masks,fields,x,peak,constrained=False)
    if not rec['status']:
        out['restricted'] = score(model,image,masks,fields,iso,peak,constrained=True)
    out['best'] = (score(model,image,masks,fields,free,peak,constrained=False)
                   if out['selected']=='restart' else out['original'])
    return out
