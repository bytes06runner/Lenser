"""D-246. Decompose recorded peaks without using simulation truth to pick peaks."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_search_report as R
from lenser import provenance
from lenser.inference_gate import AngularFit
from lenser.source_grid import hats
from lenser.results_io import write_results
from lenser.hashing import file_sha256

B, S = R.B, R.B.S
PATH = ROOT/'results/p6/s3_arc_origins_v1.json'
KEYS = ('noise','injection','sampling','border','mismatch','regularizer','cost')


def plan():
    return dict(config=B.plan()['config'], parent=file_sha256(B.PATH))


def setup(cfg):
    global fine, padded
    S.setup(cfg)
    f, s = S.model.f, S.sim.s
    radius = int(3*f.sigma+.5)
    def grid(border):
        return AngularFit(s.pix_scale, s.psf_fwhm, f.sky, f.n//2+border, f.limit,
                          sampling=s.supersampling)
    fine, padded = grid(0), grid(radius)


def predict(f, model, x):
    """Re-evaluate the same fitted lens on a different integration grid."""
    radius = np.hypot(f.x,f.y)
    scale = (radius/x[2])**(-x[11])
    factor = 1.-x[2]*(scale-1.)/radius
    u = f.x*factor-f.dx@x[:11]
    v = f.y*factor-f.dy@x[:11]
    flux = hats(u,v,model.n,model.step)@x[13:]
    start = (f.n-model.f.n)//2
    return f.project(flux).reshape(f.n,f.n)[start:start+model.f.n,start:start+model.f.n].ravel()


def components(parts, template, design, prior, params, rms):
    """Split the exact profiled score at a fixed null fit into additive terms."""
    h = (design.T@design+prior).tocsc()
    b = design.T@template
    coef = splu(h,permc_spec='MMD_AT_PLUS_A').solve(b)
    if not np.all(np.linalg.norm(h@coef-b,axis=0) < 1.e-7*np.linalg.norm(b,axis=0)):
        raise ValueError('bad solve')
    filt = template-design@coef
    terms = {k:v@filt for k,v in parts.items()}
    terms['regularizer'] = (prior@params)@coef
    terms['cost'] = -.5*(filt*template).sum(0)
    return {k:v/rms**2 for k,v in terms.items()}


def measure(model, fit, base, expected, image, nearest):
    f = model.f
    start = model.joint.measure(image)['source_fit']['params']
    obs,w,x,record,_ = model.fit_null(image,start)
    if record['vector_sha256'] != fit['initial']['vector_sha256']:
        raise ValueError('different fit')
    def crop(im):
        a,b = (np.asarray(im.shape)-f.n)//2
        return im[a:a+f.n,b:b+f.n].ravel()
    peak = crop(image).max()
    clean = crop(base)/peak
    signal = crop(expected)/peak
    u,v,_,_ = model.rays(x,np.zeros_like(model.fields[0]))
    def flux(a,b):
        return model.blur@(hats(a,b,model.n,model.step)@x[13:])
    pred = flux(u,v)
    detailed = predict(fine,model,x)
    extended = predict(padded,model,x)
    parts = dict(noise=w*(obs-signal), injection=w*(signal-clean),
                 sampling=w*(detailed-pred), border=w*(extended-detailed),
                 mismatch=w*(clean-extended))
    np.testing.assert_allclose(sum(parts.values()),w*(obs-pred),atol=1.e-8)
    plus,minus,lens = B.D.A.operators(model,x,1.)
    design = sparse.diags(w)@sparse.hstack([plus+minus,lens])
    prior = sparse.block_diag([B.D.A.precision(model.n,model.cfg['smooth_width']),
                               sparse.csr_matrix((lens.shape[1],)*2)])
    scores = fit['maps']['joint']
    indices = [int(np.argmax(scores)),nearest]
    t = np.stack([w*(flux(u-a,v-b)-pred) for a,b in model.fields[indices]],axis=1)
    detail = components(parts,t,design,prior,np.r_[x[13:],x[:12]],fit['rms'])
    np.testing.assert_allclose(sum(detail.values()),np.asarray(scores)[indices],rtol=1.e-7,atol=1.e-6)
    return dict(indices=indices, values={k:v.tolist() for k,v in detail.items()})


def check(row):
    data = []
    B.P.V.verify_scene(row,data)
    xy = np.asarray(row['positions'][0])
    j = int(np.linalg.norm(S.model.joint.scan.grid-xy,axis=1).argmin())
    return dict(galaxy=row['galaxy'], outcomes=[
        measure(S.model,row['fits'][i],data[0][0],*data[i],j) for i in (0,1)])


def main():
    meta = plan()
    cfg, archive, _ = R.replay()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'],config=dict(meta,fingerprint=stamp),
        dataset_version='P6 D-242 peak decomposition',packages=provenance.DEFAULT_PACKAGES+
        ('numba','scipy','astropy','scikit-learn'),entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or PATH.exists():
        raise ValueError('requires clean code and fresh output')
    rows = []
    with ProcessPoolExecutor(3, initializer=setup, initargs=(cfg,)) as pool:
        for row in pool.map(check,archive['rows'][cfg['cal_groups']:]):
            rows.append(row)
            if len(rows)%8==0:
                print('verified',len(rows),'/',cfg['groups'],flush=True)
    if stamp!=provenance.code_fingerprint(ROOT) or plan()!=meta:
        raise RuntimeError('changed inputs')
    write_results(PATH,results=dict(rows=rows, sampling=S.S.P.instrument()[0][0].supersampling),
                  provenance=prov)


if __name__ == '__main__':
    main()
