"""Context-only, edge-dependent light regularization for masked prediction."""
import numpy as np
from scipy import sparse

from lenser import arc_context as C


def adaptive_precision(n,width,light,relax):
    """Vary edge variance continuously between the original and relaxed values."""
    if (not np.isfinite([width,relax]).all() or n<2 or width<=0 or relax<1 or light.shape!=(n*n,) or
            not np.isfinite(light).all() or np.min(light)<0):
        raise ValueError('invalid pilot light')
    nodes = np.arange(n*n).reshape(n,n)
    i = np.r_[nodes[:-1].ravel(),nodes[:,:-1].ravel()]
    j = np.r_[nodes[1:].ravel(),nodes[:,1:].ravel()]
    intensity = np.maximum(light[i],light[j])
    scale = np.max(intensity)
    frac = intensity/scale if scale>0 else np.zeros_like(intensity)
    w = 1/(width**2*(1+(relax**2-1)*frac))
    return sparse.csc_matrix((np.r_[w,w,-w,-w],(np.r_[i,j,i,j],np.r_[i,j,j,i])),shape=(n*n,n*n))


def score(model,image,masks,fields,relax,*,isothermal=False):
    e,a,b = masks
    x,peak,record = C.patch_prediction.fit(model,image,e.reshape(image.shape),normalize_mask=True)
    if record['failed']:
        raise ValueError('exterior fit failed')
    if isothermal:
        from lenser.arc_slope import refit
        (x,record),_ = refit(model,image,e,x,peak)
        if record['status'] or x[11]!=0:
            raise ValueError('restricted fit failed')
    p,m,j = C.operators(model,x,peak)
    if isothermal:
        j = j[:,:-1]
    source = p+m
    y = image.ravel()
    var = model.f.sky**2+abs(source@x[13:])
    joint = sparse.hstack([source,j],format='csr')
    patterns = C.templates(model,x,peak,fields)
    width = model.cfg['smooth_width']
    base = C.precision(model.n,width)
    result = dict(fit=record)
    for name,prior in [('original',base), ('relaxed',base/relax**2),
                       ('adaptive',adaptive_precision(model.n,width,x[13:],relax))]:
        penalty = sparse.block_diag([prior,sparse.csc_matrix((j.shape[1],)*2)])
        within = C.predict(source,prior,e,a|b,y,var)[1]
        post = C.predict(joint,penalty,e,a|b,y,var)
        arms = C.experiment(post,y,masks,patterns,within=within)
        result[name] = [d['matched'] for d in arms]
    return result
