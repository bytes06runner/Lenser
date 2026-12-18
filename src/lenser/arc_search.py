"""Whole-image local profile of a finite halo with a common source and lens."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

from lenser.arc_prediction import operators, precision
from lenser.positive_refit import _sample
from lenser.refinement import score_pair
from lenser.source_grid import hats, negative_gradient


def profiled(r, t, design, penalty, params):
    """Minimise ||r-t-Du||² + (x+u)'H(x+u) over local adjustments u."""
    h = (design.T@design+penalty).tocsc()
    rhs = np.column_stack([design.T@r-penalty@params, design.T@t])
    delta = splu(h, permc_spec='MMD_AT_PLUS_A').solve(rhs)
    if not np.isfinite(delta).all() or np.linalg.norm(h@delta-rhs)>1.e-7*np.linalg.norm(rhs):
        raise ValueError('unstable local profile')
    adjusted = r-design@delta[:,0]
    left = t-design@delta[:,1:]
    info = (left*t).sum(0)
    if not np.isfinite(info).all() or (info<=0).any():
        raise ValueError('degenerate displacement')
    return adjusted@t, info


def scan(model, image, blur_gpu):
    import torch
    fit = model.joint.measure(image)
    state = fit['source_fit']
    obs, w, x, initial, continued = model.fit_null(image, state['params'])
    if x[12] != 0:
        raise ValueError('invalid null')
    plus, minus, lens = operators(model, x, 1.)
    light = x[13:]
    u,v,_,_ = model.rays(x, np.zeros_like(model.fields[0]))
    def sample(a,b):
        return _sample(a,b,model.n,model.step,light,light,False)
    base = sample(u,v)
    r = w*(obs-model.blur@base)
    weight = sparse.diags(w)
    gx,gy = negative_gradient(u,v,model.n,model.step,light)
    linear = (weight@model.blur)@(gx[:,None]*model.fields[:,0].T+gy[:,None]*model.fields[:,1].T)
    cfg = model.cfg
    source = weight@model.blur@hats(u,v,cfg['grid_nodes'],cfg['step_arcsec'])*cfg['prior_fraction']
    reference = score_pair(r, linear, (weight@lens).toarray(), source)[0]
    finite = np.stack([sample(u-a,v-b)-base for a,b in model.fields])
    side = blur_gpu.shape[1]
    rays = torch.as_tensor(finite.reshape(-1,side,side), device=blur_gpu.device, dtype=blur_gpu.dtype)
    gpu = ((blur_gpu@rays)@blur_gpu.T).flatten(1).cpu().numpy().T
    target = model.blur@finite.T
    err = np.linalg.norm(gpu-target)/np.linalg.norm(target)
    if not err < 1.e-5:
        raise ValueError('optical projection mismatch')
    design = weight@sparse.hstack([plus+minus, lens], format='csr')
    prior = sparse.block_diag([precision(model.n,cfg['smooth_width']),
                              sparse.csr_matrix((lens.shape[1], lens.shape[1]))])
    g, info = profiled(r, w[:,None]*target, design, prior, np.r_[light,x[:12]])
    rms = max(1., float(np.sqrt(np.mean(r*r))))
    maps = dict(weighted=reference, joint=(g-info/2)/rms**2, direction=g/np.sqrt(info)/rms)
    statuses = fit['start_status']+state['status']
    return dict(maps={k:v.tolist() for k,v in maps.items()}, dot=g.tolist(), energy=info.tolist(),
                optical_rel=float(err), device=blur_gpu.device.type, rms=rms, initial=initial,
                continued=continued, statuses=statuses,
                failed=bool(min(statuses)<=0 or initial['status'] or continued['status']))
