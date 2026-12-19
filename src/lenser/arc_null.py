"""Predict the smooth-scene contribution to a local linear lensing scan."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

from lenser.arc_prediction import operators, precision
from lenser.positive_refit import _sample


def _factor(design, prior):
    h = (design.T@design+prior).tocsc()
    return h, splu(h,permc_spec='MMD_AT_PLUS_A')


def project(residual, templates, design, prior, params, *, factor=None):
    """Profile nuisance increments once per template, retaining pixel weights."""
    r,t = residual,templates
    if (r.shape!=(design.shape[0],) or t.ndim!=2 or len(t)!=len(r)
            or params.shape!=(design.shape[1],) or prior.shape!=(len(params),)*2
            or not np.isfinite(r).all() or not np.isfinite(t).all()):
        raise ValueError('invalid projection inputs')
    h,solver = _factor(design,prior) if factor is None else factor
    b = design.T@t
    coef = solver.solve(b)
    if not np.all(np.linalg.norm(h@coef-b,axis=0)<=1.e-7*np.maximum(1.,np.linalg.norm(b,axis=0))):
        raise ValueError('unstable nuisance fit')
    q = t-design@coef
    info = (q*t).sum(0)
    bias = (prior@params)@coef
    center = r@q
    variance = (q*q).sum(0)
    robust = np.maximum(1.,r*r)@(q*q)
    if not np.isfinite([center,info,bias,variance,robust]).all() or not (
            (info>0).all() and (variance>0).all()):
        raise ValueError('degenerate template')
    return dict(center=center,energy=info,bias=bias,variance=variance,robust=robust)


def scores(terms,rms):
    c,h,b,v,u = [np.asarray(terms[k]) for k in ('center','energy','bias','variance','robust')]
    if not (np.isfinite([c,h,b,v,u]).all() and np.all(h>0) and np.all(v>0)
            and np.all(u>=v*(1.-1.e-10)) and np.isfinite(rms) and rms>=1):
        raise ValueError('invalid moments')
    return dict(joint=(c+b-h/2)/rms**2,direction=(c+b)/np.sqrt(h)/rms,
                centered=c/np.sqrt(v)/rms,guarded=c/np.sqrt(u))


def measure(model,image,*,fields=None):
    """Accept one noisy exposure. No simulation truth or companion."""
    fit = model.joint.measure(image)
    obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
    if (min(fit['start_status']+fit['source_fit']['status'])<=0 or initial['status']
            or continued['status'] or x[12]!=0):
        raise ValueError('incomplete foreground fit')
    plus,minus,lens = operators(model,x,1.)
    design = sparse.diags(w)@sparse.hstack([plus+minus,lens],format='csr')
    prior = sparse.block_diag([precision(model.n,model.cfg['smooth_width']),
                              sparse.csr_matrix((lens.shape[1],)*2)])
    u,v,_,_ = model.rays(x,np.zeros_like(model.fields[0]))
    def sample(a,b):
        return _sample(a,b,model.n,model.step,x[13:],x[13:],False)
    base = sample(u,v)
    r = w*(obs-model.blur@base)
    if fields is None:
        fields = model.fields
    if not len(fields) or fields.shape[1:] != model.fields.shape[1:]:
        raise ValueError('invalid deflection fields')
    # Bound peak memory by processing one original grid at a time.
    factor = _factor(design,prior)
    pieces = []
    for i in range(0,len(fields),len(model.fields)):
        block = fields[i:i+len(model.fields)]
        finite = np.stack([sample(u-a,v-b)-base for a,b in block])
        t = w[:,None]*(model.blur@finite.T)
        pieces.append(project(r,t,design,prior,np.r_[x[13:],x[:12]],factor=factor))
    moments = {k:np.concatenate([part[k] for part in pieces]) for k in pieces[0]}
    rms = max(1.,float(np.sqrt(np.mean(r*r))))
    scores(moments,rms)
    return dict(terms={k:v.tolist() for k,v in moments.items()},rms=rms,
                digest=initial['vector_sha256'],continued=continued['vector_sha256'])
