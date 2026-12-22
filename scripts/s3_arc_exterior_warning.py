"""D-402. Predict signed contamination from optically separated exterior counts."""
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_source_cubic as C, s3_arc_source_cubic_report as R
from lenser import arc_block, arc_context, arc_scale, arc_sector_error, arc_spline

A, D = C.A, C.D
PATH = ROOT/'results/p6/s3_arc_exterior_warning_v1.json'


def inputs():
    cfg,jobs,seed = C.inputs()
    doc = D.read_results(C.PATH)
    sha = D.file_sha256(C.PATH)
    if (sha!=D.B.D.committed_sha(R.PIN,str(C.PATH.relative_to(ROOT)))
            or not doc['results']['complete'] or D.B.D.archive(doc,C.__file__,seed)!=cfg):
        raise ValueError('changed D-398 archive')
    cfg.update(cubic_parent=sha,warning='positive cubic held prediction less signed exterior transfer',
               normalization='mean projection divided by root mean energy',selection='unique positive maximum')
    return cfg,list(zip(jobs,doc['results']['rows'],strict=True)),seed


def visible(image,e):
    if e.dtype!=bool or e.shape!=(image.size,) or not e.any() or e.all():
        raise ValueError('invalid exterior')
    counts = image.ravel()[e].copy()
    if not np.isfinite(counts).all():
        raise ValueError('nonfinite exterior')
    return counts


def trial_grid(m,center,radius):
    axis = m.f.x.reshape(m.f.n,m.f.sampling,m.f.n,m.f.sampling).mean((1,3))[0]
    step = float(np.mean(np.diff(axis)))
    np.testing.assert_allclose(np.diff(axis),step)
    return center+A.H.E.F.offsets(step,radius)


def reconstruct(m,counts,e,h,fields, *, source_state=None):
    """Only a compact visible vector crosses the fitting boundary."""
    if (counts.shape!=(int(e.sum()),) or h.dtype!=bool or e.dtype!=bool or
            np.any(e & h) or not h.any() or not np.isfinite(counts).all()):
        raise ValueError('invalid fit inputs')
    data = np.zeros(e.size)
    data[e] = counts
    shape = (m.f.n,m.f.n)
    x,peak,info = arc_context.patch_prediction.fit(m,data.reshape(shape),e.reshape(shape),
                                                  normalize_mask=True)
    if info['failed'] or peak!=counts.max() or x[12]!=0:
        raise ValueError('invalid masked fit')
    plus,minus,jac = arc_context.operators(m,x,peak)
    hats = (plus+minus).tocsr()
    var = m.f.sky**2+abs(hats@x[13:])
    prior = arc_context.precision(m.n,m.cfg['smooth_width'])
    u,v = m.rays(x,np.zeros_like(m.fields[0]))[:2]
    design = m.blur@arc_spline.basis(u,v,m.n,m.step,3)
    gradient = A.H.L.gradient(m.n,m.cfg['smooth_width'])
    coeff,fit = arc_spline.refit(design,gradient,e,data,var,peak,m.cfg['initial_steps'])
    if source_state is not None:
        source_state.update(design=design, gradient=gradient, var=var, peak=peak,
                            coeff=coeff, prior=prior, data=data, limit=m.cfg["initial_steps"])
    mu = design[h]@coeff
    lens,_ = C.derivative(m,x,coeff)
    def sample(a,b):
        return arc_spline.sample(a,b,coeff,m.n,m.step,3)
    base = sample(u,v)
    np.testing.assert_allclose((m.blur@base)[h],mu,rtol=1e-8,atol=1e-7)
    bank = np.column_stack([m.blur@(sample(u-a,v-b)-base) for a,b in fields])
    models, within = {}, {}
    for name,g,j in (('Native',hats,jac),('Cubic',design*peak,lens)):
        _,cov,op,within[name] = arc_block.predict(g,j,prior,e,h,data,var)
        models[name] = op,cov
    return dict(mu=mu,bank=bank,models=models,within=within,variance=var[h],
                digest=info['final']['vector_sha256'],fit=fit)


def project(t,cov,residual):
    lower = np.linalg.cholesky(cov)
    z = solve_triangular(lower,t,lower=True)
    q = z.T@solve_triangular(lower,residual,lower=True)
    energy = (z*z).sum(axis=0)
    weight = np.linalg.solve(cov,t)
    np.testing.assert_allclose(weight.T@residual,q,rtol=1e-7,atol=1e-7)
    np.testing.assert_allclose((t*weight).sum(axis=0),energy,rtol=1e-7,atol=1e-7)
    if not np.isfinite([q,energy]).all() or np.any(energy<=0):
        raise ValueError('invalid projection')
    return q,energy


def standardize(q,energy):
    if (q.ndim!=2 or q.shape[0]!=2 or energy.shape!=q.shape or
            not np.isfinite([q,energy]).all() or np.any(energy<=0)):
        raise ValueError('invalid paired projections')
    return q.mean(axis=0)/np.sqrt(energy.mean(axis=0))


def predict(m,counts,e,h,fields):
    if counts.shape!=(2,int(e.sum())):
        raise ValueError('expected two exterior vectors')
    fits = [reconstruct(m,y,e,h,fields) for y in counts]
    result = {}
    for arm in C.ARMS:
        parts = []
        for f in fits:
            op,cov = f['models'][arm]
            t = f['bank'][h]-op@f['bank'][e]
            parts.append(project(t,cov,f['mu']-op@counts.mean(axis=0)))
        q,energy = np.stack(parts,axis=1)
        b = standardize(q,energy)
        np.testing.assert_array_equal(b,standardize(q[::-1],energy[::-1]))
        result[arm] = dict(warning=b.tolist(),projection=q.tolist(),energy=energy.tolist())
    return result,fits


def measure(item):
    ((pair,_),parent) = item
    m = D.B.S.model
    cfg = D.B.settings
    meta = cfg['meta']['base']
    site = pair[0][0][0][0][1]
    center = D.B.grid[site]
    grid = trial_grid(m,center,meta['config']['localization'])
    e,_,_ = arc_sector_error.layout(m,center,cfg['widths'],cfg['axes'])
    h = A.H.E.eligible(m.blur,e)
    A.H.U.support(A.H.L.blur,e,h)
    spec = meta['config']['scan']
    kw = arc_scale.halo(D.B.S.S.cosmo,spec['mass']*meta['fraction'],spec['concentration'],spec['truncation'])
    lens = arc_scale.TNFW()
    fields = [lens.derivatives(m.f.x,m.f.y,center_x=u,center_y=v,**kw) for u,v in grid]
    # Scene generation is confined to this replay adapter.
    images = [D.scene(job[0][0][0]) for job,_ in pair]
    counts = np.stack([visible(im,e) for im,_,_ in images])
    for vec,(im,_,_) in zip(counts,images,strict=True):
        poisoned = np.where(e.reshape(im.shape),im,np.nan)
        np.testing.assert_array_equal(visible(poisoned,e),vec)
    frozen,fits = predict(m,counts,e,h,fields)

    # From here on, verify against measurements and simulator terms without changing warnings.
    z, = parent['records']
    identity = {k:A.digest(v) for k,v in [('grid',grid),('e',e),('h',h)]}
    mean = (images[0][1]+images[1][1])/2
    if site!=z['site'] or identity!=z['identity'] or A.digest(mean[:,0])!=z['mean']:
        raise ValueError('changed support, trials or measurement')
    for i,((job,row),f) in enumerate(zip(pair,fits,strict=True)):
        if (A.B.A.key(job)!=(parent['galaxy'],site,parent['scene'],i) or
                row['digest']!=parent['digests'][i] or
                f['digest']!=job[0][0][2][2]['digest']):
            raise ValueError('changed anchor')
        D.B.D.check(f['fit'],job[0][1]['records'][0]['fit'])
        for arm,(op,cov) in f['models'].items():
            actual,w = A.project(op,cov,f['bank'],e,h,mean[:,0],mean[:,1:])
            prior = z['scores'][arm][i]
            for k in ('scores','terms'):
                np.testing.assert_allclose(actual[k],prior[k],rtol=1e-7,atol=1e-7)
            np.testing.assert_array_equal(np.argsort(actual['scores']),np.argsort(prior['scores']))
            check = w[h].T@f['mu']+w[e].T@counts.mean(axis=0)
            np.testing.assert_allclose(check,frozen[arm]['projection'][i],rtol=1e-7,atol=1e-7)
            np.testing.assert_allclose(frozen[arm]['energy'][i],-2*np.asarray(prior['terms'][-1]),
                                       rtol=1e-7,atol=1e-7)
    result = dict(site=site,identity=identity,mean=z['mean'],arms=frozen,exterior=A.digest(counts))
    return dict(galaxy=parent['galaxy'],scene=parent['scene'],digests=parent['digests'],records=[result])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,A.H.E.R.setup)
